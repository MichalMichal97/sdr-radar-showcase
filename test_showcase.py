from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None)
    for w,h in [(1440,960),(390,844)]:
        p=b.new_page(viewport=dict(width=w,height=h))
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto(Path(sys.argv[1]).resolve().as_uri())
        assert not errors,errors
        p.screenshot(path=f'X410-{w}.png',full_page=True)
        for i in range(5):
            p.select_option('#trial',index=i)
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert p.evaluate('path.filter(Boolean).length')==[285,285,285,122,0][i]
            p.click('#play')
            p.wait_for_function('document.querySelector("#play").textContent.includes("Pauza")',timeout=2000)
            p.click('#next')
            p.click('#rt')
            p.check('#others')
            p.select_option('#id','0')
            assert p.inner_text('#range')=='—'
            p.locator('#time').press('End')
            assert p.evaluate('Number(document.querySelector("#time").value)===d.n-1')
        p.click('#about');p.click('dialog button')
        assert not errors,errors
        print(w,'OK')
        p.close()
    b.close()
