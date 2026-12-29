"""Rebuild editable UFO masters and designs from the drawing recipes."""
from letters import G,spacing,json,Path
from outline import outline
from fontTools import agl
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.misc.transform import Transform
from fontTools.designspaceLib import DesignSpaceDocument
import ufoLib2 as u
import math,unicodedata as ud
from ufoLib2.objects import Component
def name(c):
    if c=='\ufffd':return '.notdef'
    if len(c)>1:return c
    return agl.UV2AGL.get(ord(c),f'uni{ord(c):04X}')
core=Path('qa/latin-core.txt').read_text()+'ŢţĔĕĨĩĬĭŌōŎŏŖŗŜŝŦŧŨũŬŭǍǎǓǔǦǧǨǩǮǯǾǿȞȟẼẽ'
kern=json.loads(Path('sources/kerning.json').read_text())
kern.update({'AV':-36,'VA':-34,'WA':-31,'AW':-30,'To':-30,'Ta':-24,'Te':-26,'Ty':-17,'Wo':-18,'We':-17,'Va':-23,'Vo':-24,'Ve':-23,'Yo':-30,'Ye':-26,'Ya':-25,'AT':-32,'TA':-31,'AY':-33,'YA':-32,'PA':-21,'FA':-16,'LT':-27,'LA':-3,'LY':-32,'LV':-31,'LW':-19,'FO':-9,'Tr':-20,'Ti':-9,'Tu':-21,'Tw':-20,'Ry':-7,'Ro':-8,'Fe':-12,'Fo':-15,'Ca':-4,'Co':-7,'lo':-5,'om':-4,'oe':-4,'fi':-4,'ff':-5,'fr':-6,'rt':-4,'ra':-6,'rs':-6,'st':-4,'ot':-6,'ct':-5,'xt':-6,'av':-3,'we':-6,'vi':-4,'ru':-4,'Te':-25,'T.':-37,'T,':-37,'V.':-36,'V,':-36,'W.':-30,'W,':-30,'Y.':-37,'Y,':-37,'P.':-28,'P,':-28})
# Tighten open pairs and give opposing diamond terminals clear space.
kern.update({'Ko':-14,'Ka':-12,'ll':4,'mm':2,'nn':-2,'oo':-7,'Ho':-6,'ba':2,
             'AV':-39,'VA':-38,'WA':-34,'To':-32,'Ta':-26,'Yo':-31,'Ve':-24,
             'Ty':-21,'Te':-27,'Tu':-23,'Vy':-18,'Ke':-13,'Va':-25,'Fo':-16})
S=6.4
def build(j,it):
    font=u.Font()
    info=font.info
    info.familyName='Kollam'
    info.styleName=['Regular','Bold','Italic','Bold Italic'][j+2*it]
    info.styleMapFamilyName='Kollam'
    info.styleMapStyleName=info.styleName.lower()
    info.unitsPerEm=2048;info.ascender=2100;info.descender=-580
    info.capHeight=1434+65*j;info.xHeight=947+65*j
    info.italicAngle=-6*it;info.versionMajor=2;info.versionMinor=200
    info.openTypeOS2VendorID=json.loads(Path('credits.json').read_text()).get('openTypeOS2VendorID','NONE');info.openTypeOS2WeightClass=400+300*j
    info.openTypeOS2Selection=[7,8];info.openTypeOS2Type=[]
    info.openTypeHheaCaretSlopeRise=1000;info.openTypeHheaCaretSlopeRun=105*it
    info.openTypeOS2TypoAscender=info.openTypeHheaAscender=2100
    info.openTypeOS2TypoDescender=info.openTypeHheaDescender=-580
    info.openTypeHheaLineGap=info.openTypeOS2TypoLineGap=0
    info.openTypeOS2WinAscent=2140;info.openTypeOS2WinDescent=580
    info.postscriptUnderlineThickness=75;info.postscriptUnderlinePosition=-520
    if Path('credits.json').exists():
        for k,v in json.loads(Path('credits.json').read_text()).items():setattr(info,k,v)
    slant=it*math.tan(math.radians(6))
    base=219+10.65*j
    def pt(x,y):return (round(S*(x+slant*y)),round(S*y))
    def anchor(g,n,p):
        g.appendAnchor(dict(x=p[0],y=p[1],name=n))
    def new(c):
        g=font.newGlyph(name(c))
        if len(c)==1 and c!='\ufffd':g.unicode=ord(c)
        return g
    def ref(g,c,p=(0,0)):
        g.components.append(Component(name(c),Transform(1,0,0,1,*p)))
    for c in [' ','\u00a0']:
        g=new(c);g.width=round(S*(63+12*j))
    for n in [0x2028,0x2029]:new(chr(n)).width=0
    pos={};groups={}
    for c,desc in G.items():
        g=new(c);record,(l,t,r,b)=outline(desc,j)
        if c=='\ufffd':
            g.width=1080
            pen=g.getPen()
            for poly in [[(104,0),(976,0),(976,1434),(104,1434)],[(191,88),(191,1346),(889,1346),(889,88)]]:
                pen.moveTo(poly[0])
                for q in poly[1:]:pen.lineTo(q)
                pen.closePath()
            continue
        sb=12+2.25*j
        if c in '+−=<>×÷':sb=(172-r+l)/2
        if c.isdigit():sb=(202-r+l)/2
        elif c in '.,:;':sb+=5
        mark=len(c)>1 or ud.combining(c)
        dx,dy=(0,0) if mark else (sb-l,base)
        g.width=0 if mark else round((r-l+2*sb)*S)
        record.replay(TransformPen(RoundingPen(ReverseContourPen(g.getPen())),(S,0,-slant*S,-S,S*(dx+slant*dy),S*dy)))
        if mark:
            bottom=c in '\u0326\u0327\u0328'
            key='bottom' if bottom else 'top'
            anchor(g,'_'+key,(0,0))
            anchor(g,key,pt(0,-b-17 if bottom else -t+17))
        elif c.isalpha() or c=='◌':
            x=dx+{'a':51,'e':51,'o':49,'t':34,'u':44,'d':51,'L':8,'l':0,'k':30,'r':27,'j':51,'ȷ':51,'K':51,'R':55,'F':51,'f':67,'g':49,'y':49,'v':45,'b':48,'E':54}.get(c,(l+r)/2)
            y=base-t+23+6*j
            pos[c]=(x,y,dx,r)
            anchor(g,'top',pt(x,y));anchor(g,'bottom',pt(x,base-b-20))
            groups[c]=[c]
    for c,num in spacing.items():
        g=new(c);g.width=round(114*S)
        ref(g,chr(num),pt(57,0 if c in '¸˛' else 171))
    for c in core:
        if name(c) in font:continue
        a,m=ud.normalize('NFD',c)
        z={'i':'ı','j':'ȷ'}.get(a,a) if ord(m)<0x326 else a
        g=new(c);ref(g,z);g.width=font[name(z)].width
        x,y,dx,r=pos[z]
        if m=='\u0327':
            y=15 if z in 'Cc' else 9
            if z=='t':x=dx+64
        if m=='\u0328':
            x=dx+{'A':124,'a':131,'E':105,'e':69,'I':0,'i':0,'U':100,'u':70}.get(z,40);y=9 if z=='e' else 10
        if m=='\u0326':y=-20
        if c=='ģ':m='commaabove.alt';y+=1
        if c in 'ďľťĽ':
            m='caron.alt';x=dx+{'d':149,'l':56,'t':99,'L':73}[z];y=189
            g.width=max(g.width,round((x+38)*S))
        if c=='İ':x=dx
        if c in 'ĨĩĭĬÏïÎîǏǐĪī':
            bump=round((18 if c not in "Īī" else 23)*S)
            g.width+=2*bump
            g.components[0].transformation=Transform(1,0,0,1,bump,0)
            x+=bump/S
        ref(g,m,pt(x,y))
        groups[a].append(c)
        top=dict((an.name,(an.x,an.y)) for an in font[name(z)].anchors)
        if m in ('\u0326','\u0327','\u0328') or c in 'ďťľĽ':
            anchor(g,'top',top['top'])
        else:
            anchor(g,'top',pt(x,y+50))
            anchor(g,'bottom',top['bottom'])
    gi=font.newGlyph('iogonek.dotless')
    ref(gi,'ı');ref(gi,'\u0328',pt(pos['ı'][2],13))
    gi.width=font[name('ı')].width
    anchor(gi,'top',pt(pos['ı'][0],pos['ı'][1]))
    # Extend base pairs to precomposed forms. Leave room beside high marks.
    for (a,b),v in kern.items():
        for l in groups.get(a,[a]):
            for r in groups.get(b,[b]):
                val=v
                if r!=b and a in 'TVWFY' and b.islower():val=max(v,-5)
                if l in 'ďťľĽ':val=0
                if val:font.kerning[name(l),name(r)]=round(val*S)
    above=' '.join(name(chr(z)) for z in (0x300,0x301,0x302,0x303,0x304,0x306,0x307,0x308,0x30a,0x30b,0x30c))
    font.glyphOrder=['.notdef']+sorted(k for k in font.keys() if k!='.notdef')
    font.features.text='languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n'
    font.features.text+=f"""
@UpperMarks = [{above}];
feature ccmp {{
  sub i' @UpperMarks by {name('ı')};
  sub j' @UpperMarks by {name('ȷ')};
  sub {name('į')}' @UpperMarks by iogonek.dotless;
}} ccmp;
"""
    path=Path('sources')/('Kollam-'+info.styleName.replace(' ','')+'.ufo')
    font.save(path,overwrite=True)
    return path
for it in [0,1]:
    doc=DesignSpaceDocument()
    doc.addAxisDescriptor(name='Weight',tag='wght',minimum=400,default=400,maximum=700)
    for j in [0,1]:
        path=build(j,it)
        doc.addSourceDescriptor(path=str(path.resolve()),name=path.stem,familyName='Kollam',styleName=['Regular','Bold','Italic','Bold Italic'][j+2*it],location={'Weight':400+300*j},copyInfo=not j,copyLib=not j,copyFeatures=not j)
    for i,s in enumerate(['Regular','Medium','SemiBold','Bold']):
        style=('Italic' if i==0 else s+' Italic') if it else s
        doc.addInstanceDescriptor(name='Kollam '+style,familyName='Kollam',styleName=style,postScriptFontName='Kollam-'+style.replace(' ',''),location={'Weight':400+100*i})
    doc.write('sources/Kollam'+('-Italic' if it else '')+'.designspace')
