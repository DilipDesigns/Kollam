"""Additional Kollam letterforms in the same 214-unit drawing grid as the wordmark."""
import math
import json
from pathlib import Path
G=json.loads(Path("sources/skeleton.json").read_text())
# Hold the small terminal clear of the adjoining shoulder at heavy weights.
for ch in 'agpq':
    path,dias,dots=G[ch]
    G[ch]=[path.replace(' 108V',' 101V'),[[x,85 if y==92 else y] for x,y in dias],dots]
def add(ch,d,diam=(),dots=()):
    G[ch]=(d,diam,dots)
def extend(c,base,extra):
    d,a,b=G[base]
    add(c,d+extra,a,b)
def oval(x,y,w,h):
    return f'M{x} {y-h}a{w} {h} 0 1 1 0 {2*h}a{w} {h} 0 1 1 0 {-2*h}Z'
add('ı',G['i'][0],[(0,198)])
add('ȷ',G['j'][0],[(0,266)])
extend('Ł','L','M-32 130L53 79')
extend('ł','l','M-31 124L36 81')
extend('Đ','D','M-33 106H56')
add('Ð',G['D'][0]+'M-28 106H58',G['D'][1])
extend('đ','d','M52 50H134')
extend('Ħ','H','M-26 58H132')
extend('ħ','h','M-28 57H36')
add('Ø',G['O'][0]+'M0 224L153 -10')
add('ø',G['o'][0]+'M-2 221L102 69')
add('ð',G['o'][0]+'M8 0Q97 34 99 137M12 63L76 2',[],[(50,145)])
add('Þ','M0 32V182M0 54C74 35 123 46 123 100C123 156 58 172 0 155',[(0,16),(0,198)],[(56,104)])
add('þ','M0 32V250'+G['p'][0].split('V250')[1],[(0,16),(0,266)],[(48,145)])
add('ß','M0 250V75C0 -10 102 -25 102 40C102 75 53 81 53 105C53 131 114 121 114 167C114 205 80 224 40 206',[(0,266)])
add('ẞ','M0 182V76C0 18 33 0 75 0H131L73 86C159 98 176 223 49 214',[(0,198)])
add('Æ','M0 182L106 0V214H220M53 97H179M106 0H218',[(0,198),(220,198),(218,16),(192,97)])
add('Œ','M132 17C51 -23 0 18 0 111C0 206 71 234 132 197V17Q177 0 239 0M132 197Q182 214 239 214M132 105H212',[(239,16),(239,198),(225,105)],[(65,107)])
for c in 'æœ':
    add(c,'M97 143C97 52 0 52 0 147C0 240 97 235 97 143M97 143C97 92 122 76 150 76C196 76 204 145 147 145H97C97 216 159 239 193 188',[(193,172)]+([(97,84)] if c=='æ' else []),[(49,145)])
add('¡','M0 279V131',[(0,81)])
add('¿','M0 238C14 297 110 283 110 230C110 181 51 187 51 132',[(51,77)])
extend('¢','c','M51 46V244')
add('¥','M0 0L69 117L138 0M69 117V214M12 113H126M12 158H126')
add('§','M97 18C29 -27 -25 31 44 70C108 104 126 121 75 155M15 204C85 249 139 191 70 152C6 118 -12 101 39 67')
add('¶','M116 0H50C-16 0 -16 102 50 102H66V0M66 102V217M110 0V217')
add('ª',oval(33,51,33,48)+'M66 4V97M-1 136H76')
add('º',oval(35,51,35,48)+'M-1 136H71')
add('™','M0 0H66M33 0V92M95 92L98 0L136 70L174 0L177 92')
for c in '«»‹›':
    def tip(x):
        a,b=((x+43,x) if c in '«‹' else (x,x+43))
        return f'M{a} 89L{b} 136L{a} 183'
    add(c,tip(0)+(tip(58) if c in '«»' else ''))
add('‚','M0 235Q17 218 17 189')
add('„',G['‚'][0]+'M43 235Q60 218 60 189')
# Accent paths are drawn relative to their attachment point.
marks={
0x300:'M-23 -36L14 0',0x301:'M-14 0L23 -36',0x302:'M-39 0L0 -33L39 0',
0x303:'M-47 -7C-19 -54 15 20 47 -29',0x304:'M-37 -13H37',
0x306:'M-36 -30Q0 17 36 -30',0x307:'',0x308:'',0x30a:oval(0,-20,20,20),
0x30b:'M-41 0L-14 -37M4 0L31 -37',0x30c:'M-39 -33L0 0L39 -33',
0x326:'M9 0Q10 18 -9 36',0x327:'M0 0L-12 22C33 15 33 64 -20 53',
0x328:'M0 0C-49 29 -21 69 12 47'}
for n,d in marks.items():
    add(chr(n),d,[],[(0,-13,9)] if n==0x307 else [(-26,-13,8),(26,-13,8)] if n==0x308 else [])
spacing=dict(zip('¨¯´¸ˆˇ˘˙˚˛˜˝',[0x308,0x304,0x301,0x327,0x302,0x30c,0x306,0x307,0x30a,0x328,0x303,0x30b]))
# Extra accent forms for Slovak, Czech and Latvian.
add('caron.alt','M7 -20Q8 0 -8 28')
add('commaabove.alt','M-9 -2Q-10 -20 9 -38')
# Additional characters used in auxiliary European spellings.
add('Ŀ',G['L'][0],G['L'][1],[(69,101)])
add('ŀ',G['l'][0],G['l'][1],[(54,101)])
add('Ĳ','M0 32V182M61 180C81 234 160 226 160 151V32',[(0,16),(0,198),(160,16),(61,164)])
add('ĳ','M0 76V182M86 76V221Q86 282 35 282',[(0,198),(0,23),(86,23),(35,266)])
add('Ŋ','M0 182V0Q60 116 128 214V32M128 214Q128 282 68 282',[(0,198),(128,16),(68,266)])
add('ŋ','M-9 82Q0 91 0 119V182M0 144C0 65 91 44 91 131V222Q91 282 38 282',[(0,198),(38,266)])
extend('Ŧ','T','M19 109H111')
extend('ŧ','t','M-6 135H69')
add('ſ','M95 17C67 -22 16 12 16 77V182M-9 106H16',[(16,198)])
add('Ʒ','M0 0H118L39 92C155 58 162 239 21 210',[(0,16),(21,194)])
add('ʒ','M0 76H91L31 154C135 133 133 299 12 279',[(0,92),(12,263)])
extend('Ǥ','G','M99 155H173')
extend('ǥ','g','M55 225H132')
add('ʻ','M18 0Q1 16 0 47')
add('◌','',[],[(52+50*math.cos(i*math.pi/6),145+65*math.sin(i*math.pi/6),6) for i in range(12)])
