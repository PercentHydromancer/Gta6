import re,base64
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(n):return (root/'src'/n).read_text()
def embed(m):
 n=m[1]
 return 'data:image/webp;base64,'+base64.b64encode((root/'assets'/(n+'.webp')).read_bytes()).decode()
s=read('scene').replace('__RUINS__',read('ruins')).replace('//TERRAIN',read('terrain')).replace('//DETAILS',read('details')).replace('//GEAR',read('gear'))+read('drone')+read('combat')+read('sim')+read('end')
(root/'build').mkdir(exist_ok=True)
(root/'build/check.js').write_text('function startCape(){'+s.split('</script>')[0])
ui=read('ui').replace('__WARN__',read('warn')).replace('__THREE__',(root/'assets/three.min.js').read_text()).replace('</style>',read('style')+'</style>')
(root/'index.html').write_text(ui+re.sub(r'@(\w+)@',embed,s))
