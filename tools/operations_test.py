"""Test all 40 objectives with deterministic positions, check recovery and orders."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
source=(root/'index.html').read_text().replace('frame(0)\n}\n</script>', '''window.opTest=code=>eval(code)
}
</script>''')
with sync_playwright() as api:
    browser=api.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport=dict(width=844,height=390),has_touch=True,is_mobile=True)
    page.route('https://game.test/',lambda r:r.fulfill(body=source,content_type='text/html; charset=utf-8'))
    page.on('pageerror',lambda e:print("JS error",e))
    def run(code):
        return page.evaluate('code=>opTest(code)',code)
    def start():
        page.goto('https://game.test/')
        page.tap('#readWarning')
        page.tap('#acceptWarning')
        page.wait_for_function('!!window.opTest')
    for i in range(8):
        start()
        run(f'openOps.click();showOp({i});chooseOp.click();go.click()')
        result=run('''(()=>{
         const q={x:p.x+5,z:p.z-7}
         const route=squadPath(p,q)
         map.click();waitHere.click()
         if(order!=='hold')throw Error('hold')
         map.click();rally.click()
         if(order!=='follow')throw Error('follow')
         if(dist(p,goal)>70||nearBlocks(p.x,p.z).some(b=>inside(p.x,p.z,b,.22)))throw Error('insertion')
         const done=[]
         for(let step=0;step<5;step++){
          if(stage!==step||!live)throw Error('progress')
          let t=currentJob()
          p.x=goal.x;p.z=goal.z
          if(t==='U'){
           if(missionStep(.04,0))throw Error('no drone')
           charge=100;changeView();eye.x=goal.x;eye.z=goal.z
          }
          if(t==='S'&&missionStep(.04,1))throw Error('enemy remaining')
          for(let a of units)if(!a.ally)a.hp=0
          for(let d of swarm)d.retired=true
          update(.02)
          if(t==='H'&&(!reinforced||!units.some(a=>a.advance)))throw Error('no reinforcements')
          if(t!=='S'){
           if(stage!==step)throw Error('timer')
           phaseTime=jobs[t][1]-.01;update(.02)
          }
          if(readProgress(chosen)!==step+1)throw Error('checkpoint '+step)
          done.push(t)
         }
         return [done.join(''),heading.textContent,route.length]
        })()''')
        print(i+1,result,flush=True)
        assert result[1]=='ЭВАКУАЦИЯ ЗАВЕРШЕНА' and sorted(result[0])==sorted('UDSHE')
    start()
    run("localStorage.setItem('cape.op.3',2);openOps.click();showOp(3);resumeOp.click();go.click()")
    assert run("stage===2&&goal.name==='ЛЕСОПИЛКА'")
    print('Checkpoint resumed.')
    browser.close()
