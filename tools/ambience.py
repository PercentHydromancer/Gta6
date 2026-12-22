"""Generate stereo ambience loops. Offline authoring only, not required for packaging."""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
rng=np.random.default_rng(907)
sr=48000
n=sr*62
t=np.arange(n)/sr
def noise(lo,hi):
 a=sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=n))
 return a/a.std()
def swell(period,phase):
 return (.5+.5*np.cos((2*np.pi/period)*t+phase))**2
def chirp(out,sec,dur,f1,f2,vol,vib=0):
 i=int(sec*sr)
 a=np.arange(int(dur*sr))/sr
 wave=np.sin(2*np.pi*(a*f1+(f2-f1)*a*a/(2*dur))+vib*np.sin(38*a))
 out[i:i+len(a)]+=wave*vol*np.sin(np.pi*a/dur)**2
for kind in ['forest','coast','storm']:
 low=noise(52,163)*(.035+.038*swell(12.4,1)+.022*swell(6.2,0))
 channels=[]
 for k in range(2):
  wind=noise(250,980)*(.013+.019*swell(7.75,k*.62)+.016*swell(20.67,k))
  air=noise(1740,9100)
  a=low+wind+air*.009
  if kind=='forest':
   a+=noise(720,4400)*(.005+.013*swell(6.2,k*.3))
   for sec in (4,5.1,17,25,26.5,42,45.2,56):
    for j in range(3):
     chirp(a,sec+j*.19+k*.001,.144,2370+j*300,3560-j*510,.022*(k+1),8)
   for i in range(73):chirp(a,rng.uniform(0,61),.043,800,1950,rng.uniform(.016,.09))
  if kind=='coast':
   a+=noise(82,490)*(.021+.029*swell(7.75,k*.3))
   a+=(air*.033+noise(500,3500)*.05)*(.21+swell(7.75,k*.2)+.4*swell(4.43,2))
   for sec in [8,9,38,53,54]:
    chirp(a,sec+k*.002,.54,1450,680,.027,3)
    chirp(a,sec+k*.002,.52,2900,1360,.011,4)
  if kind=='storm':
   a+=noise(940,7600)*(.073+.018*swell(15.5,k*.15))+air*.028
   for j in range(1100):chirp(a,rng.random()*61,.023,1050,rng.uniform(2345,6700),rng.uniform(.02,.095))
   for sec in (6,34,50):a+=noise(30,85)*np.exp(-abs(t-sec)*np.where(t<sec,20,.59))*.16
  fade=np.linspace(0,1,sr*2)
  a[:len(fade)]=a[:len(fade)]*fade+a[-len(fade):]*(1-fade)
  channels.append(a[:-len(fade)])
 write(Path('hd')/(kind+'.wav'),sr,(np.clip(np.stack(channels,axis=1),-.98,.98)*32767).astype('<i2'))
