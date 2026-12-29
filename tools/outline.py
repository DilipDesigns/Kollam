"""Draw compatible quadratic ribbons with round stroke caps at both masters."""
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from math import pi,tan,cos,sin,atan2

def xy(z):return z.real,z.imag
def arc(pen,origin,delta,count):
    # Split circular arcs into octants for a radial error under 0.004 radii.
    for _ in range(count):
        ctrl=origin+delta*(1+1j*tan(pi/8))
        delta*=complex(cos(pi/4),sin(pi/4))
        pen.qCurveTo(xy(ctrl),xy(origin+delta))
def disk(pen,x,y,r):
    pen.moveTo((x+r,y))
    arc(pen,complex(x,y),r,8)
    pen.closePath()
class Stroke(BasePen):
    def __init__(self,out,r,diamonds):
        super().__init__(None)
        self.flats={};self.capped=set();self.out=out;self.r=r;self.centers=[complex(x,y) for x,y in diamonds]
    def _moveTo(self,point):
        self.start=self.here=complex(*point);self.first=True
    def _closePath(self):
        if abs(self.start-self.here)>1e-5:self._lineTo(xy(self.start))
    def _lineTo(self,b):self.ribbon([self.here,complex(*b)])
    def _qCurveToOne(self,b,c):self.ribbon([self.here,complex(*b),complex(*c)])
    def _curveToOne(self,b,c,d):self.ribbon([self.here,complex(*b),complex(*c),complex(*d)])
    def ribbon(self,P):
        self.here=P[-1]
        if all(abs(P[0]-p)<1e-6 for p in P):return
        def sample(t):
            B=P
            while len(B)>2:B=[a*(1-t)+b*t for a,b in zip(B,B[1:])]
            z=B[1]-B[0]
            if abs(z)<1e-8:z=P[-1]-P[0]
            return B[0]*(1-t)+B[1]*t,-1j*self.r*z/abs(z)
        n={2:1,3:4,4:8}[len(P)]
        data=[sample(k/(2*n)) for k in range(2*n+1)]
        a=[p+q for p,q in data];b=[p-q for p,q in data[::-1]]
        pen=self.out
        pen.moveTo(xy(a[0]))
        for side,t in [(a,1),(b,0)]:
            if n==1:pen.lineTo(xy(side[-1]))
            else:
                for k in range(0,n*2,2):
                    v,m,w=side[k:k+3]
                    pen.qCurveTo(xy(2*m-.5*(v+w)),xy(w))
            center=P[-1 if t else 0]
            delta=side[-1]-center
            # The previous cap already covers interior joins.
            # End a stroke flat inside the ink of a diamond terminal.
            near=any(abs(pt-center)<=17 and ((pt-center)/delta).imag*self.r>1.5
                     for pt in self.centers)
            key=(round(center.real,3),round(center.imag,3))
            if not near and key not in self.capped and (t or self.first):
                self.capped.add(key)
                arc(pen,center,delta,4)
            else:
                tangent=delta/self.r
                flat=(key,round(abs(tangent.real),3),round(abs(tangent.imag),3))
                i=self.flats.get(flat,0)
                self.flats[flat]=i+1
                if i:
                    # Tuck a repeated seam into the cap to prevent coincident edges.
                    pen.lineTo(xy(center+1j*tangent*.65*i))
                    pen.lineTo(xy(center-delta))
                else:pen.lineTo(xy(center-delta))
        self.first=False
        pen.closePath()
def diamond(p,x,y,j,r):
    # One continuous outside contour, with a counter of consistent optical size.
    rx=13+6.15*j;ry=16+5.55*j
    verts=[complex(x,y-ry),complex(x+rx,y),complex(x,y+ry),complex(x-rx,y)]
    for i,v in enumerate(verts):
        before=v-verts[i-1];after=verts[(i+1)%4]-v
        n=-1j*r*before/abs(before)
        theta=atan2((after/before).imag,(after/before).real)
        if i==0:p.moveTo(xy(v+n))
        else:p.lineTo(xy(v+n))
        for _ in range(2):
            c=v+n*(1+1j*tan(theta/4))
            n*=complex(cos(theta/2),sin(theta/2))
            p.qCurveTo(xy(c),xy(v+n))
    p.closePath()
    a=7.2+0.8*j;b=8.8+0.8*j
    p.moveTo((x,y-b));p.lineTo((x-a,y));p.lineTo((x,y+b));p.lineTo((x+a,y));p.closePath()

def outline(desc,j):
    d,diamonds,dots=desc
    p=RecordingPen()
    r=5+5.1*j
    if d:parse_path(d,Stroke(p,r,diamonds))
    for x,y in diamonds:diamond(p,x,y,j,r)
    for x,y,*radius in dots:disk(p,x,y,(radius or [8])[0]+3.3*j)
    bounds=BoundsPen(None);p.replay(bounds)
    return p,bounds.bounds
