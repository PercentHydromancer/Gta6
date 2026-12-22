"""Bake an NCP1 data pack. RGB8 + normal XY / moisture / gravel, overview, stereo WAVs."""
from pathlib import Path
import json, subprocess, sys, zlib, io, wave
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools'))
from field_audio import render
surfaces=[
 'forest_ground_04 forest_ground_05 brown_mud_leaves_01',
 'withered_grass brown_mud_03 sandy_gravel',
 'coast_sand_01 coast_sand_rocks_02 rocky_gravel',
 'forest_floor brown_mud_leaves_01 gravel_floor',
 'leafy_grass muddy_tracks gravel_road',
 'sparse_grass sandy_gravel gravel_stones',
 'burned_ground_01 brown_mud_03 rocky_gravel',
 'bicolour_gravel forest_ground_05 gravel_floor']
def score(index,track):
 # Re-orchestrate the environmental score with an independent seed.
 site=[2,7,10,4,0,5,9,6][index]
 data=render(site,track%3,variation=index*4+1+track)
 with wave.open(io.BytesIO(data)) as stream:
  samples=np.frombuffer(stream.readframes(48000*60),dtype='<i2').reshape(-1,2).astype('f')
 t=np.arange(len(samples))/48000
 f=[110,98,65.406,82.407,73.416,92.499,61.735,77.782][index]
 if track==1: # contact
  beat=(t*(1.57+index*.064))%1
  pulse=np.exp(-beat*9)*np.sin(2*np.pi*(f*.6*beat+2*(1-np.exp(-35*beat))))
  samples+=pulse[:,None]*3650
 if track==2: # Rain on foliage, with distant thunder
  rng=np.random.default_rng(7031+index)
  samples+=rng.normal(size=samples.shape).astype('f')*(380+110*np.sin(.55*t[:,None]))
  for start in [3+index,33+index]:
   u=np.maximum(0,t-start)
   samples+=(np.sin(2*np.pi*(34*u+.8*np.sin(17*u)))*np.exp(-u*.47)*np.minimum(1,u*7)*3700)[:,None]
 if track==3: # reconnaissance
  arc=np.sin(2*np.pi*t/17)
  chime=np.sin(2*np.pi*f*4*t)*np.exp(-((t+.2)%4.25)*1.8)*np.minimum(1,((t+.2)%4.25)*28)
  samples+=np.column_stack([1-arc,1+arc])*chime[:,None]*890
 samples[-48000:]*=np.linspace(1,0,48000)[:,None]
 samples[:48000]*=np.linspace(0,1,48000)[:,None]
 buf=io.BytesIO()
 with wave.open(buf,'wb') as stream:
  stream.setparams((2,2,48000,len(samples),'NONE','NONE'))
  stream.writeframes(samples.clip(-32767,32767).astype('<i2').tobytes())
 return buf.getvalue()
def bake(index,count=100):
 assert 0<=index<8 and 0<count<=100
 path=root/f'Cape-{index+1:02}.ncp'
 data=bytearray()
 for kind in ['diff','nor_gl']:
  for surface in surfaces[index].split():
   with Image.open(root/'regions'/f'{surface}_{kind}_4k.jpg') as im:
    data.extend(im.convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS).tobytes())
 (root/'build').mkdir(exist_ok=True)
 exe=root/'build'/'atlas'
 subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fopenmp','-o',exe,root/'tools/atlas/bake.cpp'],check=True)
 overview=Image.new('RGB',(1000,1000))
 checks=[]
 with path.open('w+b') as file:
  file.seek(4096)
  with subprocess.Popen([exe,str(index),'0',str(count)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
   proc.stdin.write(data);proc.stdin.close()
   for i in range(count):
    tile=proc.stdout.read(16000000)
    assert len(tile)==16000000
    checks.append(zlib.crc32(tile))
    file.write(tile)
    im=Image.frombytes('RGB',(2000,2000),tile[:12000000]).resize((100,100),Image.Resampling.BOX)
    overview.paste(im,(100*(i%10),100*(i//10)))
    if i%10==9:print(i+1,'tiles',flush=True)
   assert proc.wait()==0
  assert len(set(checks))==len(checks)
  file.write(overview.tobytes())
  for track in range(4):
   wav=score(index,track)
   assert len(wav)==11520044
   file.write(wav)
  length=file.tell()
  assert length==4096+16000000*count+3000000+4*11520044
  meta=dict(format='NCP1',region=index,tiles=count,size=length,crc32=checks,materials=surfaces[index])
  file.seek(0);file.write((json.dumps(meta,separators=(',',':'))+'\n').encode('ascii'))
  assert file.tell()<=4096
  file.seek(4096)
  for crc in checks:assert zlib.crc32(file.read(16000000))==crc
  print(path,length)
if __name__=='__main__':bake(*map(int,sys.argv[1:]))
