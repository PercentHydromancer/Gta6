"""Run after build.py with playwright and Chromium. Tests run on the generated game."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
checks="""
window.runSmoke=()=>{
 const valid=(x,z)=>abs(x)<limit&&abs(z)<limit&&!nearBlocks(x,z).some(o=>inside(x,z,o,.21))
 const cells=new Set,queue=[[0,65]]
 for(let i=0;i<queue.length;i++){
  const [x,z]=queue[i]
  for(let [u,v] of [[x+1,z],[x-1,z],[x,z+1],[x,z-1]]){
   const key=u+','+v
   if(!cells.has(key)&&valid(u,v)){cells.add(key);queue.push([u,v])}
  }
 }
 const checks={reachable:goals.every(a=>cells.has(a.x+','+a.z)),spawns:units.every(a=>valid(a.x,a.z))}
 go.click()
 p.x=-3;p.z=40;yaw=0;update(.02);interaction();ask()
 for(let i=0;i<90;i++){clock+=.016;updateMotion(.016)}
 let a=units[2]
 animateBody(a,ground(a.x,a.z),2)
 checks.kneel=a.state==='yield'&&!a.rifle.visible&&!dropped.length&&a.a.children[1].children[1].rotation.x< -1.5
 ask();checks.captured=prisoners===1&&a.state==='prisoner'
 const test=units[3],h=ground(test.x,test.z)
 test.a.position.set(test.x,h,test.z);test.a.rotation.y=Math.PI
 holdRifle(test.a,0,0)
 function trace(x,y){
 let origin=new V(test.x+x,h+y,test.z+3)
 return traceBody(test,origin,new V(0,0,-1),6)
 }
 let leg=trace(.124,.30),head=trace(0,1.75),arm=trace(.25,1.44)
 checks.areas=leg?.part==='leg'&&head?.part==='head'&&arm?.part==='arm'
 if(leg)damageAt(test,leg,0)
 if(arm)damageAt(test,arm,0)
 checks.wounds=!!test.limp&&!!test.weakArm&&test.hp>0
 hurtUnit(units[3],120,p)
 let rag=falling[0]
 for(let i=0;i<210;i++){clock+=.016;updateMotion(.016)}
 checks.fall=falling.length===0&&rag.nodes.every(({pos})=>pos.y>ground(pos.x,pos.z)-.03&&pos.y<ground(pos.x,pos.z)+1)
 uav.click();let z=eye.z;keys.KeyW=1;update(.07);keys.KeyW=0;fpv.click()
 checks.flight=airMode&&!consoleView&&charge<100&&eye.z<z
 uav.click();equip(1);shoot();loadGun()
 checks.fire=mag[1]===11&&timer>0&&shells.length===1
 for(let i=0;i<goals.length;i++){
  for(let a of units)if(!a.ally&&a.zone===i)a.hp=0
  p.x=goal.x;p.z=goal.z;update(.016)
 }
 checks.finish=heading.textContent==='МЫС ВЗЯТ'
 return checks
}
"""
html=html.replace('frame(0)\n}\n</script>', checks+'\n}\n</script>')
with sync_playwright() as api:
 browser=api.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':960,'height':465},has_touch=True,is_mobile=True)
 page.set_content(html)
 assert page.locator('#acceptWarning').is_disabled()
 page.tap('#readWarning')
 page.tap('#acceptWarning')
 page.wait_for_function('!!window.runSmoke || bootMessage.textContent',timeout=120000)
 assert not page.locator('#bootMessage').text_content()
 result=page.evaluate('runSmoke()')
 print(result)
 assert all(result.values())
 browser.close()
