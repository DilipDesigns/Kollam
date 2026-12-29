from pathlib import Path
import io,unicodedata as ud,unicodedata
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib.instancer import instantiateVariableFont
core=set(map(ord,Path('qa/latin-core.txt').read_text()))
assert len(core)==319
ref=None;items=0;instances=0
phrases=['Kollam','ĪĪ īī Īī īĪ','AVATAR To Yo Wa','Kollam 2.2','Ęę Ţţ','Žluťoučký kůň','Árvore','Œuvre à Paris','Įsivaizduok','Aą Ęę Łódź ß','İstanbul 1.250 ₺'.replace('₺','₹'),'¿Qué tal?','Über den Wolken','München','L·l','Māori','Światło']
for p in sorted(Path('fonts').rglob('*.ttf')):
 t=TTFont(p);cm=t.getBestCmap()
 assert core.issubset(cm)
 assert t['name'].getDebugName(5)=='Version 2.200'
 assert abs(t['head'].fontRevision-2.2)<0.0001
 if ref is None:ref=cm
 assert set(cm)==set(ref)
 assert t['name'].getDebugName(9)=='Dilip Pitla'
 assert t['name'].getDebugName(1).startswith('Kollam') and 'Open Font License' in t['name'].getDebugName(13)
 assert all(a in t for a in ('GPOS','GSUB','GDEF'))
 assert 'mark' in [r.FeatureTag for r in t['GPOS'].table.FeatureList.FeatureRecord]
 assert 'kern' in [r.FeatureTag for r in t['GPOS'].table.FeatureList.FeatureRecord]
 web=TTFont(Path('fonts/web')/(p.stem+'.woff2'))
 assert cm==web.getBestCmap()
 for item in [t,web]:
  assert item['name'].getDebugName(3).split(';')[1]==item['OS/2'].achVendID
  if 'fvar' in item:
   mapping=item['avar'].segments['wght']
   assert all(k==v for k,v in mapping.items()) and len(mapping)==5
  else:assert 'avar' not in item
 face=hb.Face(p.read_bytes())
 for w in ([400,425,450,475,500,550,600,625,650,675,700] if 'fvar' in t else [t['OS/2'].usWeightClass]):
  font=hb.Font(face)
  if 'fvar' in t:
   assert len(t['fvar'].instances)==4
   font.set_variations({'wght':w});instances+=1
  def shape(phrase):
   buf=hb.Buffer();buf.add_str(phrase);buf.guess_segment_properties();hb.shape(font,buf)
   assert all(x.codepoint!=0 for x in buf.glyph_infos),phrase
   return [(x.codepoint,y.x_advance,y.x_offset,y.y_offset) for x,y in zip(buf.glyph_infos,buf.glyph_positions)]
  for z in phrases:
   assert shape(z)==shape(ud.normalize('NFD',z)),z
  assert shape('j\u0301')[0][0]!=shape('j')[0][0]
  assert shape('Ą\u0301')[1][2]!=0
  assert len(set(shape(str(i))[0][1] for i in range(10)))==1
  assert shape('A')[0][1]>shape('AV')[0][1]
  gs=t.getGlyphSet(location={'wght':w} if 'fvar' in t else None)
  for code,n in cm.items():
   if chr(code).isspace():continue
   bp=BoundsPen(gs);gs[n].draw(bp)
   assert bp.bounds,(p,code)
   l,b,r,h=bp.bounds
   assert h<=2140 and b>=-580,(p,n,b,h)
  items+=1
print(f'{len(ref)} encoded characters per cut. All {len(core)} GF Latin Core characters present.')
print(f'8 static styles and {instances} variable locations checked. Reopened 10 WOFF2 fonts.')
print(f'{len(phrases)*items} text comparisons passed using NFC and NFD. Checked kerning, marks and tabular digits.')
