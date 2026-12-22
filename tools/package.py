from pathlib import Path
import base64,plistlib, zipfile, stat
base=Path(__file__).resolve().parents[1]
folder='Payload/NorthCape.app/'
info={
 'CFBundleName':'NorthCape','CFBundleDisplayName':'Северный мыс','CFBundleExecutable':'NorthCape',
 'CFBundleIdentifier':'com.percenthydromancer.northcape','CFBundlePackageType':'APPL',
 'CFBundleDevelopmentRegion':'ru','CFBundleInfoDictionaryVersion':'6.0',
 'CFBundleSupportedPlatforms':['iPhoneOS'],'CFBundleVersion':'10','CFBundleShortVersionString':'1.0.0',
 'LSRequiresIPhoneOS':True,'UIRequiredDeviceCapabilities':['arm64'],'MinimumOSVersion':'16.0',
 'UISupportedInterfaceOrientations':['UIInterfaceOrientationLandscapeRight','UIInterfaceOrientationLandscapeLeft'],
 'UIRequiresFullScreen':True,'UIDeviceFamily':[1],'UIStatusBarHidden':True,'UILaunchScreen':{},
 'CFBundleIcons':{'CFBundlePrimaryIcon':{'CFBundleIconFiles':['Icon60']}}
}
def write(archive,name,data,executable=False):
 meta=zipfile.ZipInfo(folder+name,(2026,1,1,0,0,0))
 meta.external_attr=(stat.S_IFREG|(0o755 if executable else 0o644))<<16
 meta.create_system=3
 archive.writestr(meta,data,zipfile.ZIP_DEFLATED,compresslevel=2)
with zipfile.ZipFile(base/'NorthCape-10-Ultra.ipa','w') as archive:
 write(archive,'Info.plist',plistlib.dumps(info))
 write(archive,'NorthCape',(base/'build/NorthCape').read_bytes(),True)
 for resource in [base/'build/HD/index.html',*sorted((base/'build/HD/hd').glob('*.js'))]:
  if resource.is_file():write(archive,resource.relative_to(base/'build/HD').as_posix(),resource.read_bytes())
 for path in sorted((base/'regions').glob('*.jpg')):
  write(archive,'hd/'+path.stem+'.js',b'window.capeAsset("'+base64.b64encode(path.read_bytes())+b'");')
 for icon in (base/'ios').glob('Icon*.png'):write(archive,icon.name,icon.read_bytes())

 from field_audio import render
 for site in range(11):
  for part in range(3):
   write(archive,f'hd/field_{site}_{part}.js',b'window.capeAsset("'+base64.b64encode(render(site,part))+b'");')
