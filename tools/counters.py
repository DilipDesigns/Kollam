"""Measure the openings drawn by the diamond recipe in compiled fonts."""
from pathlib import Path
import math
from letters import G
from outline import outline
from fontTools.ttLib import TTFont
from fontTools.pens.pointInsidePen import PointInsidePen
def centers(c,j,it):
 desc=G[c]
 _,(l,_,r,_)=outline(desc,j)
 sb=12+2.25*j
 if c in '+−=<>×÷':sb=(172-r+l)/2
 if c.isdigit():sb=(202-r+l)/2
 elif c in '.,:;':sb+=5
 for x,y in desc[1]:
  v=219+10.65*j-y
  yield ((x+sb-l+math.tan(math.radians(6))*it*v)*6.4,v*6.4)
for file in sorted(Path('fonts').rglob('*.ttf')):
 t=TTFont(file);cm=t.getBestCmap()
 it=int('Italic' in file.stem)
 for w in ([400,450,500,550,600,650,700] if 'fvar' in t else [t['OS/2'].usWeightClass]):
  a=(w-400)/300;gs=t.getGlyphSet(location={'wght':w} if 'fvar' in t else None)
  bad=[];count=0
  for c in G:
   if len(c)!=1 or ord(c) not in cm or not G[c][1]:continue
   for (x0,y0),(x1,y1) in zip(centers(c,0,it),centers(c,1,it)):
    count+=1
    for dx,dy in [(0,0),(18,0),(-18,0),(0,18),(0,-18)]:
     pen=PointInsidePen(gs,((1-a)*x0+a*x1+dx,(1-a)*y0+a*y1+dy))
     gs[cm[ord(c)]].draw(pen)
     if pen.getResult():bad.append((c,dx,dy))
  print(file.stem,w,count,'diamonds',len(bad),'blocked points',bad[:10],flush=True)
  assert not bad
