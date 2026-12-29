from PIL import ImageFont,Image
from pathlib import Path
import string, numpy as np
from fontTools.ttLib import TTFont
for f in sorted(Path('fonts').rglob('*.ttf')):
 for w in ([400,450,500,550,600,650,700] if 'variable' in f.parts else [0]):
  t=TTFont(f)
  kern={}
  for lk in t['GPOS'].table.LookupList.Lookup:
   if lk.LookupType!=2: continue
   for tab in lk.SubTable:
    if tab.Format==1:
     for l,s in zip(tab.Coverage.glyphs,tab.PairSet):
      for p in s.PairValueRecord:kern[l,p.SecondGlyph]=p.Value1.XAdvance
    else: print('fmt',tab.Format);break
  cm=t.getBestCmap()
  font=ImageFont.truetype(str(f),250)
  if w:font.set_variation_by_axes([w])
  pairs=[]
  chars=''.join(chr(k) for k in cm if chr(k).isalpha() or chr(k).isdecimal())
  masks={}
  for c in chars:
   m,(dx,dy)=font.getmask2(c,mode='L',anchor='ls')
   grid=np.array(m).reshape(m.size[::-1])>128
   yy,xx=np.nonzero(grid)
   left=np.full(410,1024);right=np.full(410,-1024)
   np.minimum.at(left,yy+dy+310,xx+dx)
   np.maximum.at(right,yy+dy+310,xx+dx)
   masks[c]=(left,right)

  lefts=np.stack([masks[r][0] for r in chars])
  for l in chars:
   advance=font.getlength(l)
   offsets=np.rint([advance+kern.get((cm[ord(l)],cm[ord(r)]),0)*250/2048 for r in chars]).astype(int)
   gaps=(lefts-masks[l][1]).min(axis=1)+offsets
   for idx in np.flatnonzero(gaps<=0):
    r=chars[idx];x=int(offsets[idx])
    mask1,(x1,y1)=font.getmask2(l,mode='L',anchor='ls')
    mask2,(x2,y2)=font.getmask2(r,mode='L',anchor='ls')
    a=np.zeros((435,650),bool);b=a.copy()
    for m,z,X,Y in [(mask1,a,x1+50,y1+310),(mask2,b,x+x2+50,y2+310)]:z[Y:Y+m.size[1],X:X+m.size[0]]=np.array(m).reshape(m.size[::-1])>128
    if np.sum(a&b)>1:pairs.append((int(np.sum(a&b)),l+r))
  assert not pairs,(f,w,pairs)
  print(f.stem,w or "static",len(chars),len(kern),len(pairs),sorted(pairs,reverse=True)[:35])
