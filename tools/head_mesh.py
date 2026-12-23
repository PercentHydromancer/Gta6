"""Compile CC0 MakeHuman hm08 face mesh, macro targets and head-only texture atlases.
Pass the folder containing base.obj, the four .target files and skins02_cc0.zip.
"""
import base64, io, struct, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
src=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]/'assets'
groups={}
base=[];tex=[]
for line in (src/'base.obj').read_text().splitlines():
 if line.startswith('v '):base.append(list(map(float,line.split()[1:])))
 if line.startswith('vt '):tex.append(list(map(float,line.split()[1:])))
 if line.startswith('g '):group=groups.setdefault(line.split()[1],[])
 if line.startswith('f '):group.append([tuple(int(i)-1 for i in token.split('/')[:2]) for token in line.split()[1:]])
base=np.array(base)
delta=[]
for name in ['caucasian-male-young','caucasian-male-old','african-male-young','asian-male-young']:
 s=(src/(name+'.target')).read_text()
 assert 'CC0' in s[:300]
 v=base.copy()
 for line in s.splitlines():
  if not line.strip() or line.startswith('#'):continue
  i,*a=line.split()
  v[int(i)]+=np.array(a,float)
 eye=v[[a for face in groups['joint-l-eye'] for a,b in face]].mean(0)
 v=(v-[0,eye[1],eye[2]])*[-.106,.106,-.106]
 v[:,1]-=.043
 v[:,2]-=.079
 delta.append(v)
# The head UV island occupies the right side of the canonical UV map.
ids={};indices=[]
for face in groups['body']:
 if not all(tex[t][0]>.64 and .145<tex[t][1]<.83 and base[i,1]>6.10 for i,t in face):continue
 for vertex in face:ids.setdefault(vertex,len(ids))
 for j in range(1,len(face)-1):indices.extend(ids[face[k]] for k in (0,j,j+1))
vs,ts=zip(*ids)
print(len(vs),len(indices)//3)
uv=np.array(tex)[list(ts)]
uv=(uv-[.637,.14])/[.363,.69]
assert uv.min()>=0 and uv.max()<=1
blob=struct.pack('<II',len(ids),len(indices))
for v in delta:blob+=np.rint(v[list(vs)]*100000).astype('<i2').tobytes()
blob+=np.rint(uv*65535).astype('<u2').tobytes()+np.array(indices,'<u2').tobytes()
(out/'portraits.b64').write_text(base64.b64encode(blob).decode('ascii'))
textures=['Jartur_mid_old','Aksel_Skin_diffuse','_male_african_middleage.png','Freckles.png','Jartur_old','Bronze.png']
with zipfile.ZipFile(src/'skins02_cc0.zip') as skins:
 for j,name in enumerate(textures):
  entry=next(p for p in skins.namelist() if name in p.split('/')[-1] and p.endswith('.png'))
  im=Image.open(io.BytesIO(skins.read(entry)))
  w,h=im.size
  atlas=im.crop((round(w*.637),round(h*.17),w,round(h*.86))).convert('RGB')
  atlas.thumbnail((1024,1800),Image.Resampling.LANCZOS)
  atlas.save(out/f'portrait{j}.webp',quality=90,method=5)
  print(j,entry,atlas.size)
