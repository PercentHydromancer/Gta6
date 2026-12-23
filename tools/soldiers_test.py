"""Simulate the squad and inspect the same rigs that ship in index.html."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
checks=r"""
window.testTeam=()=>{
 const checks={},names=new Set(),faces=new Set(),maps=new Set()
 let allFinite=true,handError=0
 inspectSquad.click()
 for(let n=0;n<6;n++){
  let model=exhibit.a,f=model.getObjectByName('face')
  names.add(personName.textContent);faces.add(f.geometry);maps.add(f.material.map)
  if(f.morphTargetInfluences.length!==3||!f.geometry.index.count)throw Error('Missing face')
  for(let load of [0,.15,.38,.55,.72,1]){
   const tilt=-.47-.17*load
   holdRifle(model,.003,0,tilt,load)
   model.updateMatrixWorld(true)
   const gun=model.children[5],mag=gun.children[1]
   if(load>=.38){
    const hand=model.children[3].children[1].children[1]
    handError=max(handError,hand.getWorldPosition(new V).distanceTo(mag.localToWorld(new V(-.038,-.085,-.003))))
   }
   model.traverse(o=>{if(!o.matrixWorld.elements.every(Number.isFinite))allFinite=false})
  }
  personNext.click()
 }
 const triangles=()=>{let n=0;exhibit.a.traverseVisible(o=>{if(o.isMesh)n+=o.geometry.index.count/3});return n}
 const full=triangles()
 soldierDetail(exhibit,31);const reduced=triangles()
 soldierDetail(exhibit,21);checks.hysteresis=triangles()===reduced
 soldierDetail(exhibit,3)
 checks.lod=reduced<full*.85&&full===triangles()
 checks.people=names.size===6&&faces.size===6&&maps.size===6&&pageIndex===0
 checks.joints=allFinite&&handError<.045
 changePose.click();changePose.click()
 checks.inspect=stanceDemo===2&&zoomIndex===1&&!live&&menu.hidden
 rosterBack.click()
 checks.back=roster.hidden&&!menu.hidden&&menuMode
 go.click()
 const [a,b]=team,c=units[2],prev={x:a.x,z:a.z}
 p.x=0;p.z=110
 fieldMovement(a,dist(a,p),.05)
 checks.follow=dist(a,prev)<.48&&dist(a,p)>48
 p.z=65
 takeCover(c,p)
 fieldMovement(c,dist(c,p),.08)
 checks.cover=c.duck>.25&&c.suppressed>clock&&c.alert>clock
 c.rounds=1;triggerUnit(c)
 checks.reload=c.reloadUntil>clock+2&&c.rounds>0&&c.cd>2
 a.x=p.x;a.z=p.z-1.6
 hurtUnit(a,300,c);interaction()
 checks.casualty=a.state==='aid'&&candidate===a&&!aidInfo.hidden&&!take.hidden
 clock+=1;aidPose(a,ground(a.x,a.z),2)
 const kits=med;med=0;ask()
 checks.needsKit=a.state==='aid'
 med=kits;ask();interaction()
 checks.rescue=a.hp===115&&!a.state&&a.wasRescued&&med===kits-1&&aidInfo.hidden&&a.a.children[5].visible
 hurtUnit(a,300,c)
 checks.once=a.state==='down'&&a.hp===0
 hurtUnit(b,300,c)
 clock+=31.91;interaction();aidPose(b,ground(b.x,b.z),3)
 checks.before=b.state==='aid'
 clock+=.1;interaction()
 checks.expiry=b.state==='down'&&b.hp===0&&falling.length===2&&aidInfo.hidden
 for(let i=0;i<230;i++){clock+=.016;updateMotion(.016)}
 checks.rest=falling.length===0&&dropped.length===0
 checks.finite=team.every(a=>a.a.children.every(o=>o.position.toArray().every(Number.isFinite)))
 const count=units.length
 callReserve();callReserve()
 checks.reserve=units.length===count+1&&team[0].name==='Ветер'&&team[0].hp>0&&dist(team[0],p)>=7-.001
 return {checks,handError,full,reduced}
}
"""
html=html.replace('frame(0)\n}\n</script>', checks+'\n}\n</script>')
with sync_playwright() as api:
 browser=api.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':844,'height':390},has_touch=True,is_mobile=True)
 page.on('pageerror',lambda error:print(error))
 page.set_content(html)
 page.tap('#readWarning')
 page.tap('#acceptWarning')
 page.wait_for_function('!!window.testTeam || bootMessage.textContent',timeout=120000)
 assert not page.locator('#bootMessage').text_content()
 page.tap('#inspectSquad')
 for w,h in [(568,320),(844,390),(320,568),(390,844),(1280,720)]:
  page.set_viewport_size(dict(width=w,height=h))
  assert page.evaluate("""()=>{
  const els=[...roster.querySelectorAll('button,#personCard,#rotateHint')].filter(o=>o.offsetWidth).map(o=>o.getBoundingClientRect())
  return els.every((a,k)=>a.left>=0&&a.right<=innerWidth+.01&&a.top>=0&&a.bottom<=innerHeight+.01&&els.slice(k+1).every(b=>a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))
  }"""),(w,h)
 page.tap('#rosterBack')
 result=page.evaluate('testTeam()')
 print(result)
 assert all(result['checks'].values())
 browser.close()
