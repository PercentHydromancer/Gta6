"""Render original location beds in 64-second stereo sections. No network or samples."""
import io, wave
import numpy as np
sr=48000
duration=64
length=sr*duration
tau=2*np.pi
# Village, relay, mill, fort, rail, airfield, yard, grain, outpost, pit, cape
sites=['village','relay','mill','fort','rail','airfield','yard','grain','outpost','pit','cape']
def render(site,part,variation=0):
 rng=np.random.default_rng(97091+site*57+part+variation*349)
 def air(n,period):
  size=1+n//period
  u=rng.standard_normal(size+1).astype('f')
  a=np.arange(period,dtype='f')/period
  return (u[:-1,None]+(u[1:]-u[:-1])[:,None]*a).ravel()[:n]
 def band(n,lo,hi):
  from scipy.signal import butter,sosfilt
  y=sosfilt(butter(2,[lo,hi],fs=sr,btype='band',output='sos').astype('f'),rng.standard_normal(n,dtype='f'))
  return y/max(.0001,np.std(y))
 def drift(period):
  return np.clip(air(length,round(sr*period))*.22+.51,.03,1)
 out=np.zeros((2,length),dtype='f')
 gust=drift(3.8+site*.17)
 low=band(length,54+site*3,187)*(.019+.046*gust)
 water=site in (3,6,10)
 for k in range(2):
  wind=band(length,220,850+site*60)
  out[k]=low+wind*(.008+gust*drift(.84)*.058)
  out[k]+=band(length,1350,8300)*(.004+.012*drift(1.2))
  if water:
   swell=np.sin(np.arange(length,dtype='f')*(tau/sr/(6.7+.18*part))+.54*k+part)*.5+.5
   out[k]+=band(length,130,1130)*(.01+.051*swell**2)
   out[k]+=band(length,1470,9660)*(.006+.039*swell**4)
  if site in (0,2,8):
   out[k]+=band(length,600,6200)*.023*drift(.22)*gust
 def event(start,span,volume,pan,kind,f):
  n=round(span*sr)
  t=np.arange(n)/sr
  frac=t/span
  env=np.sin(np.pi*frac)**2
  if kind=='bell':
   env=np.exp(-6*frac)*np.minimum(1,t*130)*np.minimum(1,(span-t)*11)
   y=sum(v*np.sin(tau*f*a*t) for a,v in [(1,.6),(2.01,.35),(2.71,.2),(4.11,.08)])
  if kind=='bird':
   y=np.sin(tau*f*(t+.003*np.sin(t*29)+.35*t*frac))
  if kind=='gull':
   y=np.sin(tau*f*(t-.17*t*frac+.0013*np.sin(t*39)))+.3*np.sin(tau*f*t*2.1)
  if kind=='motor':
   phase=tau*f*(t-.086*t*frac+.0016*np.sin(3*t))
   y=.38*band(n,87,381)+.72*np.sin(phase)+.41*np.sin(phase*2)+.22*np.sin(phase*5)
   pan=pan*(2*frac-1)
  if kind=='clack':
   env=np.exp(-9*frac)*np.minimum(1,t*600)
   y=.7*band(n,140,f*4)+.6*np.sin(tau*f*t)
  if kind=='pad':
   y=sum(np.sin(tau*(f*ratio+detune)*t)*amp for ratio,amp,detune in [(1,.74,0),(1,.46,.32),(2,.2,-.08),(3,.11,.6)])
  for k in range(2):
   j=round(start*sr)+k*13
   m=min(n,length-j)
   if m>0:out[k,j:j+m]+=(volume*env*y*np.sqrt(.5+(.46 if k else -.46)*pan))[:m]
 if site in (0,2,3,8,10):
  for start in rng.uniform(2,61,7):
   pan=rng.uniform(-.9,.9)
   f=rng.uniform(1580,3070)
   for j in range(int(rng.integers(2,5))):
    event(start+.168*j,.155,.034,pan,'bird',f*(1-j*.041))
 if water:
  for s in rng.uniform(4,58,3):event(s,.78,.043,rng.uniform(-.9,.9),'gull',rng.uniform(715,1010))
 if site in (1,2,4,5,6,7,9):
  for s in (3,32):
   event(s+rng.random()*6,18+part,.076,(-1)**part,'motor',[0,101,89,0,73,113,64,98,0,57,0][site])
 if site in (2,4,6,7,9):
  for j in range(12):
   event(12+j*(.53 if site==4 else .97),.31,.071,.44,'clack',192+24*site)
   if site==4:event(12.18+j*.53,.24,.061,.32,'clack',410)
 if site in (0,4,6,10):
  for j in range(2+part):event(37+3*j,5,.051,-.57,'bell',[312,0,0,0,517,0,241,0,0,0,169][site])
 # A three-movement low string motif with different voicings per location.
 root=[73.416,82.407,65.406,98,87.307,73.416,65.406,110,82.407,69.296,98][site]
 progression=[[0,7,3,5],[3,10,7,0],[5,3,-2,0]][part]
 for j,step in enumerate(progression):
  f=root*2**(step/12)
  event(1+j*14,18,.038,-.21,'pad',f)
  event(4+j*14,13,.021,.4,'pad',f*1.4983)
  event(8+j*14,8,.009,-.34,'pad',f*2.0)
 fade=np.linspace(0,1,sr,dtype='f')
 out[:,:sr]*=fade;out[:,-sr:]*=fade[::-1]
 assert np.isfinite(out).all() and np.max(abs(out))<1 and np.std(out)>.012
 buf=io.BytesIO()
 with wave.open(buf,'wb') as stream:
  stream.setparams((2,2,sr,length,'NONE','NONE'))
  stream.writeframes((out.T*32766).astype('<i2').tobytes())
 return buf.getvalue()
if __name__=='__main__':
 import zlib,base64,sys
 total=0
 for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 11):
  for j in range(3):
   data=render(i,j)
   total+=len(zlib.compress(base64.b64encode(data),2))
  print(sites[i],total,flush=True)
