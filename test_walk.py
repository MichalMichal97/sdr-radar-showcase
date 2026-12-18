from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from walk import STATIC, RADIAL, discover, process, build

def check(root):
    for stamp in [RADIAL, STATIC]:
        folder = root/'field_truth_v0'/stamp
        folder.mkdir(parents=True)
        path = folder/(stamp+'_X410-1000_raw_sc16_2rx_test.dat')
        with path.open('wb') as out:
            for k in [42,41,40,39]:
                a = np.zeros((100,3072,4),dtype='<i2')
                if stamp == RADIAL:
                    z = 8000*np.exp(2j*np.pi*(np.arange(100)[:,None]*3/100-np.arange(3072)*k/3072))
                    a[:,:,0],a[:,:,1] = z.real,z.imag
                a[:,:,2] = 10000
                a.tofile(out)
    paths = discover(root)
    assert len(paths)==2
    rt,dt = process(paths[0])
    assert list(rt.argmax(1)+1)==[42,41,40,39]
    assert np.all(dt.argmax(1)==15)
    assert np.allclose(rt.max(1),-12.25,atol=.1)
    assert process(paths[1])[0].max() < -140
    build(paths,root/'test.html')

if __name__ == '__main__':
    with TemporaryDirectory() as temp:
        check(Path(temp))
