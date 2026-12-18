from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None)
    for width in [1280,390]:
        p=browser.new_page(viewport=dict(width=width,height=920))
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto(Path(sys.argv[1]).resolve().as_uri())
        assert not errors,errors
        assert p.evaluate('rhythm(Array.from({length:250},(_,i)=>Math.sin(2*Math.PI*2*i*T)))')==2
        assert p.evaluate('rhythm(Array(100).fill(null))') is None
        p.select_option('#mode','2')
        for i in range(5):
            p.select_option('#files',str(i))
            if i==4:
                assert not p.is_visible('#micro')
                continue
            p.click('#mainTrack')
            assert p.is_visible('#micro')
            if width==1280:
                print(i,p.evaluate('[0,1,2,3].map(w=>spectrum(w).values.map(v=>v?.toFixed(2)))'))
            p.select_option('#width','1')
            assert p.evaluate('micro.gate.every((v,k)=>v===null||v<=micro.full[k])')
            assert p.evaluate('micro.series.every((v,k)=>(v===null)===!!path[k].miss)')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if i==0:
                with p.expect_download() as ev:
                    p.click('#png')
                assert Path(ev.value.path()).read_bytes()[:4]==b'\x89PNG'
        assert not errors,errors
        p.close()
    browser.close()
