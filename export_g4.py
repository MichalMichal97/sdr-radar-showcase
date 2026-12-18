"""Generate a local, phase-free replay from a single G4 channel. Requires NumPy."""
import argparse
import base64
import json
from pathlib import Path
import numpy as np


def export(path):
    if path.stat().st_size % 4:
        raise ValueError("Incomplete SC16 pair")
    x = np.memmap(path, mode="r", dtype="<i2").reshape(-1, 2)
    frames = len(x) // 384000
    if not 1 <= frames <= 600:
        raise ValueError("Expected 0.1 to 60 seconds of G4 SC16")
    fast = np.hanning(384)
    slow = np.hanning(1000)[:, None]
    rt, rd = [], []
    for i in range(frames):
        a = x[i*384000:(i+1)*384000]
        z = (a[:,0] + 1j*a[:,1]).reshape(1000,384)/32768
        y = np.fft.fft(z*fast, axis=1)[:, -96:][:, ::-1]/fast.sum()
        rt.append(np.sqrt(np.mean(abs(y)**2, axis=0)))
        spectrum = np.fft.fft((y-y.mean(axis=0))*slow,axis=0)/slow.sum()
        rd.append(abs(spectrum[np.arange(-25,26)]))
    def pack(a):
        db = 20*np.log10(np.maximum(a,1e-10))
        return base64.b64encode(np.clip(np.rint(db+140),0,140).astype('u1')).decode()
    return dict(schema='g4-v1', frames=frames, rt=pack(rt), rd=pack(rd))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('channel',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    result = export(args.channel)
    with args.output.open('x') as out:
        json.dump(result,out,separators=(',',':'))
