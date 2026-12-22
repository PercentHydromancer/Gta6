"""Extract only the head of MakeHuman hm08 (CC0). Runtime needs no external assets."""
from pathlib import Path
import base64,struct,sys
src=Path(sys.argv[1]).read_text()
assert 'CC0' in src[:500]
v=[]; idx=[]; ids={}; points=[]
for line in src.splitlines():
 if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
 if line=='g helper-tights':break
 if not line.startswith('f '):continue
 poly=[int(t.split('/')[0])-1 for t in line.split()[1:]]
 if min(v[i][1] for i in poly)<5.96:continue
 for i in poly:
  if i not in ids:
   ids[i]=len(ids)
   x,y,z=v[i]
   points.extend(round(a*10000) for a in (-x,y-7.3,.59-z))
 for i in range(1,len(poly)-1):idx.extend(ids[j] for j in (poly[0],poly[i],poly[i+1]))
print(len(ids),len(idx)//3)
data=struct.pack('<I',len(points))+struct.pack('<%dh'%len(points),*points)+struct.pack('<%dH'%len(idx),*idx)
(Path(__file__).resolve().parents[1]/'assets/head.b64').write_text(base64.b64encode(data).decode())
