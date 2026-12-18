import base64
import tempfile
from pathlib import Path
import numpy as np
from export_g4 import export

with tempfile.TemporaryDirectory() as root:
    path = Path(root)/'tone.dat'
    phase = np.arange(1000)[:,None]*7/1000 - np.arange(384)*33/384
    z = 16384*np.exp(2j*np.pi*phase)
    np.rint(np.stack([z.real,z.imag],axis=-1)).astype('<i2').tofile(path)
    data = export(path)
    rt = np.frombuffer(base64.b64decode(data['rt']),dtype='u1')
    rd = np.frombuffer(base64.b64decode(data['rd']),dtype='u1').reshape(51,96)
    assert data['frames']==1 and rt.argmax()==32 and rt.max()==134
    assert np.unravel_index(rd.argmax(),rd.shape)==(25+7,32)
    path.write_bytes(b'bad')
    try:
        export(path)
    except ValueError:
        pass
    else:
        raise AssertionError('Malformed input accepted')
print('G4 fixture passed: bin 33, +70 Hz, -6 dBFS')
