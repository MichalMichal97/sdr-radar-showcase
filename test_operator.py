from operator_x410 import read_trial, render
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import base64

def fixture(folder):
    p=folder/'test.dat'
    a=np.zeros((100,3072,4),dtype='<i2')
    z=8000*np.exp(2j*np.pi*(np.arange(100)[:,None]*3/100-np.arange(3072)*42/3072))
    a[:,:,0],a[:,:,1]=z.real,z.imag
    a.tofile(p)
    d=read_trial(p)
    rd=np.frombuffer(base64.b64decode(d['rd']),'u1').reshape(100,147)
    assert np.unravel_index(rd.argmax(),rd.shape)==(53,41)
    assert np.all(rd[50]==0)
    assert np.all(rd[38:63].max(0)==np.frombuffer(base64.b64decode(d['rt']),'u1'))
    render([d],folder/'test.html')

if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        fixture(Path(tmp))
