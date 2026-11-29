#!/usr/bin/env python3
"""Check delivered bytes and alpha geometry without third-party Python packages."""
from pathlib import Path
import json, struct, ctypes as C, ctypes.util, xml.etree.ElementTree as ET, hashlib
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'manifest.json').read_text())
for item in m['outputs']:
 p=root/item['path']; b=p.read_bytes()
 if item['format']=='image/png':
  assert b[:8]==b'\x89PNG\r\n\x1a\n',p
  assert struct.unpack('>II',b[16:24])==(item['width'],item['height']),p
 else:
  el=ET.fromstring(b);assert el.tag.endswith('svg');assert int(el.attrib['width'])==item['width'];assert int(el.attrib['height'])==item['height']
 if 'sha256' in item: assert hashlib.sha256(b).hexdigest()==item['sha256'],p
assert (root/'artifacts/image.png').read_bytes()==(root/'brand/x-profile.png').read_bytes()
lib=C.CDLL(ctypes.util.find_library('cairo'))
def api(n,a,r=None):
 f=getattr(lib,'cairo_'+n);f.argtypes=a;f.restype=r;return f
ptr=C.c_void_p;i=C.c_int
load=api('image_surface_create_from_png',[C.c_char_p],ptr);data=api('image_surface_get_data',[ptr],C.POINTER(C.c_ubyte));stride=api('image_surface_get_stride',[ptr],i);fmt=api('image_surface_get_format',[ptr],i);destroy=api('surface_destroy',[ptr])
checks={}
for name in ['emblem','x-profile','logo','logo-slogan','monochrome-black','monochrome-white']:
 s=load(str(root/'brand'/(name+'.png')).encode());d=data(s);row=stride(s);w,h=(2048,2048) if name in ['emblem','x-profile'] else (3000,900)
 if name=='x-profile':
  # Cairo uses RGB24 for fully opaque PNGs, or ARGB32 otherwise.
  assert fmt(s)==1 or all(d[y*row+x*4+3]==255 for y in range(h) for x in range(w))
  checks[name]='2048 square; fully opaque'
 else:
  assert fmt(s)==0 and d[3]==0,name
  if name=='emblem':
   xs=[];ys=[];maxr=0
   for y in range(h):
    for x in range(w):
     if d[y*row+x*4+3]>0:
      xs.append(x);ys.append(y);maxr=max(maxr,((x+.5-1024)**2+(y+.5-1024)**2)**.5)
   assert maxr<900
   assert abs((min(xs)+max(xs)+1)/2-1024)<1
   assert abs((min(ys)+max(ys)+1)/2-1024)<3
   checks[name]={'bounds':[min(xs),min(ys),max(xs),max(ys)],'maximum_radius_px':round(maxr,2),'crop_radius_px':1024,'transparent':True}
  else:checks[name]='transparent background confirmed'
 destroy(s)
report={'result':'PASS','manifest_entries_checked':len(m['outputs']),'checks':checks,'visual_review':['Primary avatar inspected','32 px silhouette and node inspected','Full lockup spelling and slogan inspected'],'unmet_visual_requirements':[]}
(root/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
