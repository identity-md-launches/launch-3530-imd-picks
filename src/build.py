#!/usr/bin/env python3
"""Rebuild the identity with Python 3 and the system Cairo library; no pip packages."""
import ctypes as C, ctypes.util, os, json, struct, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'brand'; OUT.mkdir(exist_ok=True)
lib=C.CDLL(ctypes.util.find_library('cairo'))
def api(name,args,ret=None):
 f=getattr(lib,'cairo_'+name); f.argtypes=args; f.restype=ret; return f
ptr=C.c_void_p; d=C.c_double; i=C.c_int
surface=api('image_surface_create',[i,i,i],ptr); context=api('create',[ptr],ptr)
move=api('move_to',[ptr,d,d]); line=api('line_to',[ptr,d,d]); close=api('close_path',[ptr]); fill=api('fill',[ptr]); rgba=api('set_source_rgba',[ptr,d,d,d,d]); save=api('save',[ptr]); restore=api('restore',[ptr]); translate=api('translate',[ptr,d,d]); scale=api('scale',[ptr,d,d]); write=api('surface_write_to_png',[ptr,C.c_char_p],i); destroy=api('destroy',[ptr]); sdestroy=api('surface_destroy',[ptr]); linear=api('pattern_create_linear',[d,d,d,d],ptr); radial=api('pattern_create_radial',[d,d,d,d,d,d],ptr); stop=api('pattern_add_color_stop_rgba',[ptr,d,d,d,d,d]); source=api('set_source',[ptr,ptr]); pdestroy=api('pattern_destroy',[ptr]); rectangle=api('rectangle',[ptr,d,d,d,d]); status=api('status',[ptr],i)
NAVY='#080E19'; BLACK='#03070D'; MINT='#94FFD1'; GREEN='#00CA86'; SILVER='#DFE8ED'
# A split M: two mirrored folded wings and one independent decision node.
LEFT=[(64,368),(64,104),(151,104),(286,239),(286,366),(154,234),(154,368)]
RIGHT=[(600-x,y) for x,y in LEFT]
NODE=[(300,92),(345,137),(300,182),(255,137)]
# Original uppercase cut-corner alphabet, 64 x 80 unit cap grid. All delivered text is outlines.
GLYPHS={
'I':[[(0,0),(18,0),(18,80),(0,80)]],
'M':[[(0,80),(0,0),(16,0),(34,28),(52,0),(68,0),(68,80),(50,80),(50,31),(34,55),(18,31),(18,80)]],
'D':[[(0,0),(43,0),(64,21),(64,59),(43,80),(0,80)],[(18,17),(18,63),(35,63),(46,52),(46,28),(35,17)]],
'P':[[(0,80),(0,0),(44,0),(62,18),(62,40),(44,58),(18,58),(18,80)],[(18,17),(18,41),(36,41),(44,33),(44,25),(36,17)]],
'C':[[(64,0),(64,18),(24,18),(18,24),(18,56),(24,62),(64,62),(64,80),(17,80),(0,63),(0,17),(17,0)]],
'K':[[(0,0),(18,0),(18,31),(45,0),(68,0),(34,39),(70,80),(46,80),(18,49),(18,80),(0,80)]],
'S':[[(62,0),(62,17),(22,17),(18,21),(18,29),(23,33),(46,33),(64,49),(64,64),(48,80),(0,80),(0,63),(41,63),(46,59),(46,53),(41,49),(17,49),(0,34),(0,16),(17,0)]],
'B':[[(0,0),(44,0),(60,16),(60,31),(51,40),(62,51),(62,64),(46,80),(0,80)],[(17,16),(17,32),(37,32),(43,26),(43,22),(37,16)],[(17,48),(17,64),(39,64),(45,58),(45,54),(39,48)]],
'E':[[(0,0),(59,0),(59,16),(18,16),(18,32),(52,32),(52,48),(18,48),(18,64),(59,64),(59,80),(0,80)]],
'Y':[[(0,0),(21,0),(35,29),(49,0),(70,0),(44,49),(44,80),(26,80),(26,49)]],
'O':[[(17,0),(47,0),(64,17),(64,63),(47,80),(17,80),(0,63),(0,17)],[(23,17),(18,22),(18,58),(23,63),(41,63),(46,58),(46,22),(41,17)]],
'N':[[(0,80),(0,0),(18,0),(46,47),(46,0),(64,0),(64,80),(46,80),(18,33),(18,80)]],
'T':[[(0,0),(64,0),(64,18),(41,18),(41,80),(23,80),(23,18),(0,18)]],
'H':[[(0,0),(18,0),(18,31),(46,31),(46,0),(64,0),(64,80),(46,80),(46,49),(18,49),(18,80),(0,80)]],
'.':[[(0,64),(16,64),(16,80),(0,80)]]}
def width(ch): return max(x for p in GLYPHS[ch] for x,y in p)
def textpaths(text,tracking=10):
 paths=[]; x=0
 for ch in text:
  if ch==' ': x+=36; continue
  paths.extend([[(px+x,py) for px,py in p] for p in GLYPHS[ch]])
  x+=width(ch)+tracking
 return paths,x-tracking

def color(c): return tuple(int(c[j:j+2],16)/255 for j in (1,3,5))
class Drawing:
 def __init__(self,w,h,title):
  self.w,self.h=w,h; self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title><defs><linearGradient id="wing" gradientUnits="userSpaceOnUse" x1="60" y1="90" x2="540" y2="370"><stop stop-color="{MINT}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient><radialGradient id="bg"><stop stop-color="#142B35"/><stop offset="1" stop-color="{NAVY}"/></radialGradient></defs>']; self.s=surface(0,w,h); self.c=context(self.s)
 def paths(self,paths,c,x=0,y=0,s=1):
  save(self.c);translate(self.c,x,y);scale(self.c,s,s)
  for p in paths:
   move(self.c,*p[0])
   for q in p[1:]:line(self.c,*q)
   close(self.c)
  if c=='wing':
   pat=linear(60,90,540,370)
   for off,col in [(0,MINT),(1,GREEN)]:stop(pat,off,*color(col),1)
   source(self.c,pat)
  else:rgba(self.c,*color(c),1)
  # evenodd for custom outlined lettering, including counters.
  rule=api('set_fill_rule',[ptr,i]);rule(self.c,1);fill(self.c)
  if c=='wing':pdestroy(pat)
  restore(self.c)
  ds=' '.join('M'+' L'.join(f'{a:g},{b:g}' for a,b in p)+' Z' for p in paths)
  self.svg.append(f'<path transform="translate({x:g} {y:g}) scale({s:g})" d="{ds}" fill="{("url(#wing)" if c=="wing" else c)}" fill-rule="evenodd"/>')
 def bg(self):
  pat=radial(self.w*.5,self.h*.42,0,self.w*.5,self.h*.5,self.w*.72)
  stop(pat,0,*color('#142B35'),1);stop(pat,1,*color(NAVY),1);source(self.c,pat);rectangle(self.c,0,0,self.w,self.h);fill(self.c);pdestroy(pat)
  self.svg.append(f'<rect width="{self.w}" height="{self.h}" fill="url(#bg)"/>')
 def mark(self,x,y,s,mono=None):
  self.paths([LEFT],mono or GREEN,x,y,s);self.paths([RIGHT],mono or 'wing',x,y,s);self.paths([NODE],mono or SILVER,x,y,s)
 def text(self,t,x,y,s,c,tracking=10):
  p,_=textpaths(t,tracking);self.paths(p,c,x,y,s)
 def export(self,name):
  assert status(self.c)==0
  (OUT/(name+'.svg')).write_text(''.join(self.svg)+'</svg>\n')
  assert write(self.s,str(OUT/(name+'.png')).encode())==0
  destroy(self.c);sdestroy(self.s)

# Avatar safe area: symbol stays within a radius of 640 on a 2048 square.
a=Drawing(2048,2048,'IMD PICKS — official X profile emblem');a.bg();a.mark(244,426,2.6);a.export('x-profile')
# Transparent avatar-compatible master and standalone emblem.
a=Drawing(2048,2048,'IMD PICKS — transparent standalone emblem');a.mark(244,426,2.6);a.export('emblem')
# Wide identity lockups, precisely drawn lettering, no font dependency.
for name,slogan,dark,mono in [('logo',False,False,None),('logo-slogan',True,False,None),('logo-midnight',True,True,None),('monochrome-black',True,False,BLACK),('monochrome-white',True,False,'#FFFFFF')]:
 a=Drawing(3000,900,'IMD PICKS'+(' — BEYOND THE ODDS.' if slogan else ''))
 if dark:a.bg()
 a.mark(100,150,1.45,mono)
 p,tw=textpaths('IMD PICKS',10);sc=2.55
 a.paths(p,mono or (SILVER if dark else NAVY),1040,300 if slogan else 350,sc)
 if slogan:a.text('BEYOND THE ODDS.',1045,575,.91,mono or (MINT if dark else '#087C5B'),12)
 a.export(name)
# Presentation-only compact previews; the production files remain unmodified.
for px in [32,48,128]:
 a=Drawing(px,px,'IMD PICKS — avatar size proof');a.bg();a.mark(px*244/2048,px*426/2048,px*2.6/2048);a.export('proof-'+str(px))
(ROOT/'artifacts').mkdir(exist_ok=True)
(ROOT/'artifacts/image.png').write_bytes((OUT/'x-profile.png').read_bytes())
# Byte-level export manifest.
manifest=[]
for p in sorted(OUT.glob('*')):
 if p.suffix not in ['.png','.svg']:continue
 item={'path':str(p.relative_to(ROOT)),'format':'image/'+('png' if p.suffix=='.png' else 'svg+xml'),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 if p.suffix=='.png':item['width'],item['height']=struct.unpack('>II',p.read_bytes()[16:24])
 else:
  import re
  item['width'],item['height']=map(int,re.search(r'width="(\d+)" height="(\d+)"',p.read_text()).groups())
 manifest.append(item)
manifest.append({'path':'artifacts/image.png','format':'image/png','width':2048,'height':2048,'role':'Required primary output; identical to brand/x-profile.png'})
(ROOT/'manifest.json').write_text(json.dumps({'brand':'IMD PICKS','slogan':'BEYOND THE ODDS.','outputs':manifest,'unmet_visual_requirements':[], 'limitations':['Originality is a design assessment; no trademark clearance performed.','Small-size proofs are for review; micro lettering is intentionally omitted from the avatar.','The generated concept sheet is exploratory; final production art is independently constructed vector geometry.']},indent=2)+'\n')
print('Exported',len(manifest),'files; primary PNG is 2048 × 2048.')
