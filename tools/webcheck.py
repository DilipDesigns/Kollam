"""Test all ten web exports as full, unsubdivided files."""
from fontTools.ttLib import TTFont
from pathlib import Path
import io
from PIL import ImageFont
css=Path('fonts/web/Kollam.css').read_text()
extras=[0x2d8,0x2d9,0x2db,0x302,0x306,0x307,0x30a,0x30b,0x30c,0x326,0x327,0x1ebc,0x1ebd,0x25c7,0x25ca,0x25cc,0x2665]
assert 'unicode-range' not in css
for p in sorted(Path('fonts/web').glob('*.woff2')):
 t=TTFont(p)
 if 'fvar' in t:assert p.name in css
 assert set(extras)<=t.getBestCmap().keys()
 t.flavor=None;b=io.BytesIO();t.save(b)
 for size in [16,24,32,48,96]:
  font=ImageFont.truetype(io.BytesIO(b.getvalue()),size)
  for text in ['Kollam','Æ   Ẽẽ   0123','Īī   Ęę   agpq','AV  Ta  Yo  To','◇ ◊ ◌ ♥']:
   mask=font.getmask(text)
   assert mask.getbbox()
 print(p.name,'all 17 flagged characters present, rendered 5 samples at 16, 24, 32, 48 and 96 px')
