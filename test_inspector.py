"""Browser regression on the five-trial offline export. Pass path and optional Chromium binary."""
from pathlib import Path
import csv
import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None)
    for width in (390,1280):
        p=browser.new_page(viewport=dict(width=width,height=950))
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto(Path(sys.argv[1]).resolve().as_uri())
        assert not errors,errors
        p.select_option('#mode','2')
        p.click('#mainTrack',timeout=3000)
        p.check('#solo')
        locked=p.input_value('#focus')
        p.click('#gap')
        assert 'COAST' in p.inner_text('#status')
        p.click('#near')
        print(width,p.inner_text('#trackInfo'))
        p.click('#compare')
        assert p.locator('#results tr').count()==5
        assert p.input_value('#focus')==locked
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        with p.expect_download(timeout=4000) as ev:
            p.click('#csv')
        with Path(ev.value.path()).open() as source:
            rows=list(csv.DictReader(source))
        assert len(rows)==285 and all(r['id']==locked and float(r['sigma_range_m'])>0 for r in rows)
        p.select_option('#files','3')
        p.click('#mainTrack')
        print(p.inner_text('#trackInfo'))
        p.check('#solo')
        p.click('#near')
        print(p.evaluate('frames[238].tracks.map(q=>[q.id,q.r,q.v,q.fd])'))
        p.click('#last')
        p.click('#next')
        assert 'poza okresem' in p.inner_text('#status')
        assert p.locator('#rows tr').count()==0
        p.select_option('#files','4')
        assert p.is_disabled('#mainTrack')
        assert not errors,errors
        p.close()
    browser.close()
