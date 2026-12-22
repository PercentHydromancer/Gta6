"""Synthetic multitouch regression test on the self-contained browser build."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
source = (root / "index.html").read_text()
# Control each time step to make the input sequence independent of GPU speed.
source = source.replace("frame(0)\n}\n</script>", "window.testRun=code=>eval(code)\n}\n</script>")
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=shutil.which("chromium"),
                                  args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport=dict(width=844, height=390),
                            has_touch=True, is_mobile=True)
    # A non-opaque test origin permits a real localStorage persistence check.
    page.route("https://northcape.test/", lambda route: route.fulfill(body=source,
               content_type="text/html; charset=utf-8"))
    page.goto("https://northcape.test/")
    page.tap("#readWarning")
    page.tap("#acceptWarning")
    page.wait_for_function("!!window.testRun")
    def run(js):
        return page.evaluate("s=>window.testRun(s)", js)

    run("go.click();update(.03)")
    for width, height in [(568,320),(667,375),(740,360),(390,844),(1024,768),(844,390)]:
        page.set_viewport_size(dict(width=width, height=height))
        overlaps = run("""(()=>{
            const active=[...hud.querySelectorAll('button,#pad,#map')].filter(b=>b.offsetWidth)
            const problems=[]
            for(let [i,a] of active.entries()){
                const x=a.getBoundingClientRect()
                if(x.left<0||x.top<0||x.right>innerWidth||x.bottom>innerHeight)problems.push(a.id)
                for(let b of active.slice(i+1)){
                    const y=b.getBoundingClientRect()
                    if(x.right>y.left&&x.left<y.right&&x.top<y.bottom&&x.bottom>y.top)
                        problems.push([a.id||a.ariaLabel,b.id||b.ariaLabel])
                }
            }
            return problems
        })()""")
        assert not overlaps, (width, height, overlaps)
    print("Six viewports passed.")
    client = page.context.new_cdp_session(page)
    def touch(action, points):
        client.send("Input.dispatchTouchEvent", dict(type="touch"+action,
                    touchPoints=[dict(x=x,y=y,id=i) for i,(x,y) in enumerate(points)]))

    touch("Start", [(97,265),(757,235),(190,142)])
    touch("Move", [(97,199),(717,235),(190,142)])
    assert run("update(.05);mz<-.99&&accelerating&&fingers.size===2&&held&&yaw>0&&mag[0]===29")
    touch("End", [])
    assert run("mz===0&&!accelerating&&!fingers.size&&!held")
    for key, choice, height in [('prone',2,.46),('crouch',1,1.06),('crouch',0,1.62)]:
        page.tap('#'+key)
        page.wait_for_function("s=>testRun('stance')===s", arg=choice)
        y=run("for(let i=0;i<20;i++)update(.035);eyeHeight")
        assert abs(y-height)<.003, (key,y)
    print("Three simultaneous touches and all camera heights passed.")
    page.tap("#pause")
    page.tap("#help")
    page.tap("#moveHud")
    page.wait_for_selector('#saveHud')
    touch("Start", [(757,235)])
    # Drag over several frames and settle before release to avoid a fling.
    for step in range(1,11):
        page.wait_for_timeout(25)
        touch("Move", [(757-5*step,235-step)])
    page.wait_for_timeout(150)
    touch("End", [])
    page.wait_for_timeout(300)
    page.tap("#saveHud")
    page.wait_for_function("editBar.hidden",timeout=3000)
    assert run("!live&&!held&&JSON.parse(localStorage.getItem(prefsKey)).fire[0]>84")
    page.reload()
    page.tap("#readWarning")
    page.tap("#acceptWarning")
    page.wait_for_function("!!window.testRun")
    assert run("parseFloat(fire.style.left)>84&&parseFloat(fire.style.left)<85")
    print("Button placement persisted across reload.")
    browser.close()
