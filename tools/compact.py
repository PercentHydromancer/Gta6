"""Refresh the offline HD client, retaining the AAC beds from the 0.8 build."""
import zipfile,plistlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
output=root/'downloads/NorthCape-10.ipa'
with zipfile.ZipFile(root/'downloads/NorthCape-08.ipa') as source,zipfile.ZipFile(output,'w') as archive:
 for meta in source.infolist():
  name=Path(meta.filename)
  if name.name=='index.html':
   data=(root/'build/HD/index.html').read_bytes().replace(b'const online4K=false',b'const online4K=true')
  elif name.name=='Info.plist':
   info=plistlib.loads(source.read(meta))
   info.update(CFBundleVersion='10',CFBundleShortVersionString='1.0.0')
   data=plistlib.dumps(info)
  else:data=source.read(meta)
  archive.writestr(meta,data,zipfile.ZIP_DEFLATED,compresslevel=5)
print(output.stat().st_size)
assert output.stat().st_size<100*1024**2
