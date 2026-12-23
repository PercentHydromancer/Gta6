import sys,re,base64
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(n):return (root/'src'/n).read_text()
def embed(m):
 n=m[1]
 return 'data:image/webp;base64,'+base64.b64encode((root/'assets'/(n+'.webp')).read_bytes()).decode()
s=read('scene').replace('//ANATOMY',read('portraits').replace('__PORTRAITS__',(root/'assets/portraits.b64').read_text())+read('tailoring')+read('anatomy')).replace('__RUINS__',read('ruins')).replace('//TERRAIN',read('terrain')).replace('//DETAILS',read('details')).replace('//GEAR',read('gear'))+read('drone')+read('effects')+read('motion')+read('combat')+read('impact')+read('sim')
s=s.replace('//DISTRICTS',read('districts')).replace('//TILES',read('tiles'))+read('controller')+read('atlas')+read('hd')+read('controls')+read('operations')+read('squad')+read('tactics')+read('inspection')+read('end')
(root/'build').mkdir(exist_ok=True)
(root/'build/check.js').write_text('function startCape(){'+s.split('</script>')[0])
ui=read('ui').replace('__WARN__',read('warn')).replace('__THREE__',(root/'assets/three.min.js').read_text()).replace('</style>',read('style')+'</style>')
(root/'index.html').write_text(ui+re.sub(r'@(\w+)@',embed,s))

# Classic scripts work offline, including from file URLs in WKWebView.
out=root/'build/HD'
(out/'hd').mkdir(parents=True,exist_ok=True)
(out/'index.html').write_text((root/'index.html').read_text().replace('const hasHD=false','const hasHD=true').replace('Графика · Высокая','Графика · HD').replace('const ultraPack=false','const ultraPack='+('true' if (root/'ultra').exists() else 'false')))
if "--client-only" in sys.argv:sys.exit(0)
for asset in sorted((root/'hd').glob('*'))+sorted((root/'ultra').glob('*.jpg')):
 if asset.suffix not in {'.jpg','.wav'}:continue
 dest=out/'hd'/(asset.stem+'.js')
 if dest.exists() and dest.stat().st_mtime>max(asset.stat().st_mtime,Path(__file__).stat().st_mtime):continue
 dest.write_bytes(b'window.capeAsset("'+base64.b64encode(asset.read_bytes())+b'");')
