"""Build Kollam variable fonts, static cuts and compressed web fonts from UFOs."""
from pathlib import Path
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import newTable,TTFont
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib.instancer import instantiateVariableFont,OverlapMode,setMacOverlapFlags
from ufoLib2 import Font
from ufo2ft import compileVariableTTF
import json

def save(font,folder,stem):
    path=Path('fonts')/folder;path.mkdir(parents=True,exist_ok=True)
    path=path/(stem+'.ttf');font.save(path)
    web=Path('fonts/web');web.mkdir(parents=True,exist_ok=True)
    tt=TTFont(path);tt.flavor='woff2';tt.save(web/(stem+'.woff2'))
    print(path, len(font.getBestCmap()),'characters',flush=True)

def names(t,it,w):
    n=t['name'];bold=w==700
    tag={400:'Regular',500:'Medium',600:'SemiBold',700:'Bold'}[w]
    sub=('Italic' if w==400 else tag+' Italic') if it else tag
    family='Kollam'+(' '+tag if w in (500,600) else '')
    legacy=('Bold Italic' if it else 'Bold') if bold else 'Italic' if it else 'Regular'
    ps='Kollam-'+sub.replace(' ','')
    for id,val in {1:family,2:legacy,3:'2.200;'+t['OS/2'].achVendID+';'+ps,4:'Kollam '+sub,5:'Version 2.200',6:ps,16:'Kollam',17:sub}.items():
        n.removeNames(nameID=id)
        if id>=16 and w in (400,700):continue
        n.setName(val,id,3,1,0x409)
    t['OS/2'].usWeightClass=w
    t['OS/2'].fsSelection=384+((it+32*bold) or 64)
    t['head'].macStyle=bold+2*it
    return ps

weights=[dict(value=400,name='Regular',flags=2,linkedValue=700),dict(value=500,name='Medium'),dict(value=600,name='SemiBold'),dict(value=700,name='Bold')]
for it in (0,1):
    stem='Kollam'+('-Italic' if it else '')
    doc=DesignSpaceDocument.fromfile('sources/'+stem+'.designspace')
    doc.loadSourceFonts(Font.open)
    t=compileVariableTTF(doc,useProductionNames=False)
    n=t['name'];names(t,it,400)
    for inst in t['fvar'].instances:
        sub=n.getDebugName(inst.subfamilyNameID)
        inst.postscriptNameID=n.addName('Kollam-'+sub.replace(' ',''),platforms=((3,1,0x409),))
    slant=dict(value=1,name='Italic') if it else dict(value=0,name='Roman',flags=2,linkedValue=1)
    buildStatTable(t,[dict(tag='wght',name='Weight',values=weights),dict(tag='ital',name='Italic',values=[slant])],macNames=False)
    t['gasp']=newTable('gasp');t['gasp'].gaspRange={65535:15}
    t['meta']=newTable('meta');t['meta'].data={'dlng':'Latn','slng':'Latn'}
    # Record the normalized stops for all four named weights explicitly.
    # The published 2.1 progression is linear, so each stop maps to itself.
    t['avar']=newTable('avar')
    t['avar'].segments={'wght':{p:p for p in (-1.,0.,1/3,2/3,1.)}}
    from refine import overlap_flags,finish
    overlap_flags(t)
    save(t,'variable',stem+'[wght]')
    for w in (400,500,600,700):
        static=instantiateVariableFont(t,{'wght':w},overlap=OverlapMode.REMOVE)
        stem2=names(static,it,w)
        if 'STAT' in static:del static['STAT']
        buildStatTable(static,[dict(tag='wght',name='Weight',values=[weights[(w-400)//100]]),dict(tag='ital',name='Italic',values=[slant])],macNames=False)
        finish(static)
        save(static,'ttf/kollam',stem2)
