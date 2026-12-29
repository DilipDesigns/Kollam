"""Geometric cleanup for static fonts. Topology of variable masters stays intact."""
from fontTools.ttLib.removeOverlaps import componentsOverlap
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple,OVERLAP_COMPOUND
from fontTools import subset
import pathops

def overlap_flags(font):
    gs=font.getGlyphSet()
    table=font['glyf']
    for n in table.keys():
        g=table[n]
        if g.isComposite():
            mask=OVERLAP_COMPOUND
            g.components[0].flags&=~mask
            if componentsOverlap(g,gs):g.components[0].flags|=mask
        elif g.numberOfContours>0:
            g.flags[0]&=~flagOverlapSimple
            if 'fvar' not in font or g.numberOfContours<2:continue
            path=pathops.Path()
            gs[n].draw(path.getPen())
            # Positive ink intersections between contours with the same winding.
            shapes=list(path.contours)
            for i,a in enumerate(shapes):
                if any(b.clockwise==a.clockwise and abs(pathops.op(a,b,pathops.PathOp.INTERSECTION).area)>.05
                       for b in shapes[:i]):
                    g.flags[0]|=flagOverlapSimple
                    break

def finish(t):
    # Remove only construction helpers no longer referenced after decomposition.
    referenced={comp.glyphName for n in t.getGlyphOrder() for comp in getattr(t['glyf'][n],'components',[])}
    unused={'caron.alt','commaabove.alt'}-referenced
    if unused:
        op=subset.Options()
        op.layout_features=['*'];op.name_IDs=['*'];op.name_languages=['*']
        op.glyph_names=True;op.notdef_outline=True;op.drop_tables=[]
        op.passthrough_tables=True;op.hinting=True
        cleaner=subset.Subsetter(options=op)
        cleaner.populate(glyphs=set(t.getGlyphOrder())-unused)
        cleaner.subset(t)
    cleanup(t)
    overlap_flags(t)

from fontTools.pens.basePen import BasePen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from math import cos,radians

class Smooth(BasePen):
    def __init__(self,out,zones):
        super().__init__(None)
        self.out=out;self.zones=zones
    def pos(self,p):
        x,y=p
        return complex(round(x),next((a for a in self.zones if abs(round(y)-a)<=2),round(y)))
    def _moveTo(self,p):
        self.nodes=[[self.pos(p),None]]
    def _lineTo(self,p):
        self.nodes.append([self.pos(p),None])
    def _qCurveToOne(self,c,p):
        self.nodes.append([self.pos(p),self.pos(c)])
    def _closePath(self):
        # Each node stores the preceding control. Join tiny boolean remnants.
        a=self.nodes
        if len(a)>1 and a[0][0]==a[-1][0]:
            a[0][1]=a.pop()[1]
        for j in range(4):
            for i in reversed(range(len(a))):
                if len(a)<3:return
                b=a[i-1][0];p,c=a[i]
                if abs(b-p)<=3.7 and (c is None or abs(c-p)<=5):
                    a[i-1][0]=self.pos(((p+b).real/2,(p+b).imag/2))
                    a.pop(i)
                elif c in (b,p):a[i][1]=None
            for i in reversed(range(len(a))):
                if len(a)<3:return
                b=a[i-1][0];p,c=a[i];n,d=a[(i+1)%len(a)]
                u=(b if c is None else c)-p;v=(n if d is None else d)-p
                if not u or not v:continue
                if c is None and d is None and (u/v).real<0 and abs((u.conjugate()*v).imag)<self.tolerance*abs(n-b):
                    a.pop(i)
                elif (u.conjugate()*v).real>cos(radians(17))*abs(u*v) and c is not None and d is not None:
                    # Ease an acute cusp by opening the tangent a few units.
                    s=1 if (v/u).imag>0 else -1
                    for node,t,factor in ((a[i],u,-s),(a[(i+1)%len(a)],v,s)):
                        z=p+t+1j*factor*t/abs(t)*min(4,abs(t)*.16)
                        node[1]=complex(round(z.real),round(z.imag))
            for i,(p,c) in enumerate(a):
                if c is not None:continue
                b=a[i-1][0];delta=p-b
                if abs(delta.real)<=abs(delta.imag)*.012 and abs(delta.real)<=2:
                    a[i][0]=complex(b.real,p.imag)
                elif abs(delta.imag)<=abs(delta.real)*.012 and abs(delta.imag)<=2:
                    a[i][0]=complex(p.real,b.imag)
        if len(a)<3:return
        xy=lambda z:(z.real,z.imag)
        self.out.moveTo(xy(a[0][0]))
        for p,c in a[1:]+a[:1]:
            if c is None:self.out.lineTo(xy(p))
            else:self.out.qCurveTo(xy(c),xy(p))
        self.out.closePath()

def cleanup(t):
    table=t['glyf']
    for n in table.keys():
        g=table[n]
        if g.numberOfContours<=0:continue
        out=TTGlyphPen(None)
        pen=Smooth(out,[0,t['OS/2'].sCapHeight,t['OS/2'].sxHeight])
        pen.tolerance=3.5 if n=='X' else 2.45
        g.draw(pen,table)
        table[n]=out.glyph()
        table[n].recalcBounds(table)
        t['hmtx'][n]=(t['hmtx'][n][0],table[n].xMin)

    # Fine alignment of anchors on precomposed lowercase accents.
    for n in table.keys():
        g=table[n]
        if not g.isComposite():continue
        for comp in g.components[1:]:
            if comp.y<800:continue
            pts,ends,flags=table[comp.glyphName].getCoordinates(table)
            cap=t['OS/2'].sCapHeight
            vals=[cap-y-comp.y for (x,y),flag in zip(pts,flags) if flag&1]
            off=min(vals,key=abs,default=0)
            if abs(off)<=2:
                comp.y+=off
                residual=[v-off for v in vals if abs(v-off)<=2]
                if any(residual):
                    comp.y+=max(residual)+3
