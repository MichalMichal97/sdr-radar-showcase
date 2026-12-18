from operator_x410 import read_trial,render
from pathlib import Path
import tempfile,sys
import numpy as np
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
    root=Path(tmp)
    raw=root/'fixture.dat'
    a=np.zeros((100,3072,4),dtype='<i2')
    z=8000*np.exp(2j*np.pi*(np.arange(100)[:,None]*3/100-np.arange(3072)*42/3072))
    a[:,:,0],a[:,:,1]=z.real,z.imag
    a[:,:,2]=32000
    a.tofile(raw)
    render([read_trial(raw)],root/'index.html',True)
    b=pw.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
    for width in [390,1280]:
        p=b.new_page(viewport=dict(width=width,height=950))
        p.set_default_timeout(4000)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto((root/'index.html').as_uri())
        p.click('#lab summary');p.click('#synthetic')
        print(errors,p.inner_text('#peak'))
        assert '37.5 Hz' in p.inner_text('#peak')
        p.uncheck('#mti')
        assert ' 0 Hz' in p.inner_text('#peak')
        p.check('#mti')
        p.set_input_files('#raw',str(raw))
        p.wait_for_function("document.querySelector('#source').textContent.includes('fixture.dat')")
        p.locator('#cell').evaluate("e=>{e.value=42;e.dispatchEvent(new Event('input'))}")
        print(p.inner_text('#peak'))
        assert '37.5 Hz' in p.inner_text('#peak') and ': 0 dB' in p.inner_text('#peak')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
    b.close()
