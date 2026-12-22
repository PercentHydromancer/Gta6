"""Optional distribution build for hosts limiting individual uploads to 100 MiB.
Use the same game, but encode the three soundscapes as stereo AAC-LC.
"""
import base64, subprocess, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
output=root/'downloads/NorthCape-07.ipa'
with zipfile.ZipFile(root/'NorthCape-unsigned.ipa') as source,zipfile.ZipFile(output,'w') as archive:
 for meta in source.infolist():
  name=Path(meta.filename)
  sound=root/'hd'/(name.stem+'.wav')
  if name.stem.endswith('_4k'):continue
  if name.name=='index.html':
   data=source.read(meta).replace(b'const online4K=false',b'const online4K=true')
  elif sound.exists() and name.suffix=='.js':
   track=root/'build'/(name.stem+'.m4a')
   subprocess.run(['ffmpeg','-v','error','-y','-i',str(sound),'-c:a','aac','-b:a','420k','-movflags','+faststart',str(track)],check=True)
   data=b'window.capeAsset("'+base64.b64encode(track.read_bytes())+b'");'
  else:data=source.read(meta)
  archive.writestr(meta,data,zipfile.ZIP_DEFLATED,compresslevel=5)
print(output.stat().st_size)
assert output.stat().st_size<100*1024**2
