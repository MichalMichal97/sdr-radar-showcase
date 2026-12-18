"""Offline gallery for September X410-1000 walks. Python 3.9+, NumPy."""
import argparse
import base64
import json
from pathlib import Path
import numpy as np

RADIAL = '20260922_160139'
STATIC = '20260922_155551'
ORDER = [RADIAL, '20260918_162430', '20260916_114655', '20260915_125128',
         '20260915_133921', '20260915_133804', '20260915_125359',
         '20260915_125329', '20260915_125245', '20260915_125159', STATIC]
N = 3072
CPI = 100
STEP = 299792458 / 400e6


def discover(root):
    paths = {}
    for folder in [root, root/'field_truth_v0']:
        if not folder.is_dir():
            continue
        for p in folder.glob('**/*_X410-1000_raw_sc16_2rx*.dat' if folder != root else '*_X410-1000_raw_sc16_2rx*.dat'):
            stamp = p.name[:15]
            if stamp in ORDER:
                paths.setdefault(stamp, p)
    return [paths[t] for t in ORDER if t in paths]


def process(path):
    size = path.stat().st_size
    if size % (8*N) or not 1 <= size//(8*N*CPI) <= 1500:
        raise ValueError('Invalid length for interleaved X410-1000')
    raw = np.memmap(path, dtype='<i2', mode='r').reshape(-1,N,4)
    fast, slow = np.hanning(N), np.hanning(CPI)[:,None]
    rt, dt = [], []
    for start in range(0,len(raw)-CPI+1,CPI):
        a = raw[start:start+CPI]
        z = (a[:,:,0]+1j*a[:,:,1])/32768
        y = np.fft.fft(z*fast,axis=1)[:, -147:][:,::-1]/fast.sum()
        y -= y.mean(axis=0)
        rd = np.abs(np.fft.fft(y*slow,axis=0)[np.arange(-12,13)])/slow.sum()
        rd[12] = 0
        rt.append(rd.max(axis=0))
        dt.append(rd[:,4:].max(axis=1))
    db = lambda a: 20*np.log10(np.maximum(a,1e-8))
    return db(rt), db(dt)


def pack(a):
    return base64.b64encode(np.clip(np.rint(a+150),0,150).astype('u1')).decode()


def build(paths, output):
    results = []
    baseline = None
    for p in paths:
        print('RX0',p.name,flush=True)
        rt, dt = process(p)
        if p.name.startswith(STATIC):
            baseline = np.percentile(rt,95,axis=0)
        results.append((p,rt,dt))
    entries = []
    for p,rt,dt in results:
        paired = p.name.startswith(RADIAL) and baseline is not None
        ref = baseline if paired else np.percentile(rt,30,axis=0)
        entries.append(dict(name=p.name,n=len(rt),rt=pack(rt),dt=pack(dt),
                            ref=ref.round(1).tolist(),paired=paired))
    if not entries:
        raise SystemExit('Brak pasujących nagrań. Podaj katalog x410_recordings.')
    payload = json.dumps(entries,ensure_ascii=True).replace('<',r'\u003c')
    with output.open('x',encoding='utf8') as f:
        f.write(HTML.replace('__DATA__',payload))
    print(output.resolve())


HTML = """<!doctype html><html lang="pl"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X410 · Marsz</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1260px;background:#071321;color:#dbecff;padding:3vw;font:16px/1.5 system-ui}
b,output{color:#64e3c9;font:600 15px monospace}h1{font-size:clamp(25px,4vw,44px);margin:12px 0}
section{background:#102338;padding:16px;border:1px solid #28465c;border-radius:12px;margin:12px 0}
.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
select,button{background:#203c56;color:white;border:0;border-radius:7px;padding:10px;font:inherit;max-width:100%}
button{cursor:pointer}select{width:100%;font:14px monospace}
canvas{display:block;width:100%;height:clamp(250px,33vw,390px);cursor:crosshair}#dt{height:185px}
input{max-width:100%;accent-color:#64e3c9}#t{flex:1;min-width:100px}
small,p{color:#aac4da}label{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
</style>
<b>USRP X410 / RX0 · 80 ms</b><h1>Jak radar widzi marsz?</h1>
<select id="files" aria-label="Rejestracja"></select>
<p id="info"></p>
<section><div class="row"><button id="play">Odtwórz</button><input id="t" type="range" min="0" value="0" aria-label="Czas"><output id="sec"></output><button id="save">Zapisz PNG</button></div>
<br><b>Odległość nominalna [m] / czas [s]</b>
<canvas id="rt"></canvas>
<div class="row"><label>Zakres <select id="max" style="width:auto"><option>110</option><option>60</option><option>30</option></select></label>
<label><input id="points" type="checkbox" checked>Piki</label><label><input id="lines" type="checkbox" checked>Odcinki</label>
<label>Próg <input type="range" min="3" max="35" value="12" id="th"><output id="val"></output></label></div>
<p id="ref"></p><b>Doppler [Hz] / czas [s]</b><canvas id="dt"></canvas>
<small id="scale"></small></section>
<p>Żółte punkty to lokalne maksima powyżej progu. Turkus łączy bliskie piki w kolejnych ramkach. To wskazówki wizualne, bez identyfikacji osoby i bez predykcji. Kliknij wykres, aby ustawić czas. Suwak zakresu ogranicza tylko górny wykres.</p>
<script>
const data=__DATA__, $=id=>document.getElementById(id);
let d,rt,dt,timer,lo,hi;
data.forEach((v,i)=>$('files').add(new Option(v.name,i)));
const decode=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
function stop(){clearInterval(timer);timer=null;$('play').textContent='Odtwórz'}
function load(){
 stop();d=data[+$('files').value];rt=decode(d.rt);dt=decode(d.dt);
 $('t').max=d.n-1;$('t').value=0;
 $('info').textContent=(d.n*.08).toFixed(2)+' s · '+(d.name.startsWith('20260922_160139')?'Plan próby: 0–8 s postój · 8–16 s podejście · 16–22 s postój · 22–30 s odejście · 30–40 s postój. Sprawdź przesunięcie względem początku zapisu.':'Przebieg do oceny wizualnej');
 $('ref').textContent=d.paired?'Próg względem 95. percentyla pustej sceny z 22 września dla każdej odległości.':'Próg względem 30. percentyla tej rejestracji dla każdej odległości.';
 let a=rt.filter((_,i)=>i%147>=4).sort();lo=a[Math.floor(.2*a.length)];hi=Math.max(lo+22,a[Math.floor(.999*a.length)]);
 draw()
}
function draw(){
 const t=+$('t').value,th=+$('th').value;
 $('sec').textContent=(t*.08).toFixed(2)+' s';$('val').textContent=th+' dB';
 $('scale').textContent='Skala barw '+(lo-150)+' … '+(hi-150)+' dBFS · tłumienie stałego echa · bez kalibracji opóźnienia toru. Doppler pokazuje maksimum dla odległości od 3,75 do 110,17 m.';
 for(const id of ['rt','dt']){
 const cv=$(id),c=cv.getContext('2d'),w=cv.clientWidth,h=cv.clientHeight,W=w-62,H=h-36;
 cv.width=w*devicePixelRatio;cv.height=h*devicePixelRatio;c.scale(devicePixelRatio,devicePixelRatio);
 const range=id==='rt',n=range?Math.round(+$('max').value/.749481145):25;
 const a=document.createElement('canvas');a.width=d.n;a.height=n;const g=a.getContext('2d'),im=g.createImageData(d.n,n);
 const x=i=>43+W*(i+.5)/d.n,y=k=>10+H*(1-(k+.5)/n);
 let prev=[];
 const marks=[];
 for(let i=0;i<d.n;i++){
 let peaks=[];
 for(let k=0;k<n;k++){
 const j=i*(range?147:25)+k,v=(range?rt:dt)[j],q=Math.min(1,Math.max(0,(v-lo)/(hi-lo))),o=4*((n-k-1)*d.n+i);
 im.data[o]=21+225*q**4;im.data[o+1]=17+211*q;im.data[o+2]=55+135*Math.sin(q*3);im.data[o+3]=255;
 if(range&&k>=4&&k<n-1&&v>rt[j-1]&&v>=rt[j+1]&&v-150-d.ref[k]>=th)peaks.push(k);
 }
 peaks.sort((a,b)=>rt[i*147+b]-rt[i*147+a]);peaks=peaks.slice(0,6);
 for(const k of peaks){let match=prev.findIndex(p=>Math.abs(p-k)<=1);marks.push([i,k,match<0?null:prev.splice(match,1)[0]])}
 prev=peaks;
 }
 g.putImageData(im,0,0);c.drawImage(a,43,10,W,H);
 for(const [i,k,p] of marks){
 if(p!==null&&$('lines').checked){c.strokeStyle='#55ffe2';c.lineWidth=2;c.beginPath();c.moveTo(x(i-1),y(p));c.lineTo(x(i),y(k));c.stroke()}
 if($('points').checked){c.fillStyle='#ffcb48';c.beginPath();c.arc(x(i),y(k),2,0,7);c.fill()}
 }
 c.fillStyle='#d5e5f7';c.font='11px monospace';
 if(range){for(let m=0;m<=+$('max').value;m+=+$('max').value===30?5:10)c.fillText(m,8,14+H*(1-m/(n*.749481145)))}
 else for(let k=0;k<=24;k+=6)c.fillText((k-12)*12.5,4,y(k)+3);
 c.textAlign='center';const steps=w<500?4:8;
 for(let j=0;j<=steps;j++)c.fillText(+(d.n*.08*j/steps).toFixed(2),43+j*W/steps,h-6);
 c.fillRect(x(t),10,1,H);
 cv.onclick=e=>{$('t').value=Math.floor((e.offsetX-43)*d.n/W);draw()}
 }
}
$('save').onclick=()=>{
 const a=document.createElement('canvas'),s=devicePixelRatio;
 a.width=$('rt').width;a.height=$('rt').height+$('dt').height+135*s;
 const c=a.getContext('2d');c.fillStyle='#102338';c.fillRect(0,0,a.width,a.height);
 c.fillStyle='#ddfaff';c.font=14*s+'px monospace';
 c.fillText('RX0 / '+d.name.slice(0,15)+' / Range [m] vs time [s]',10*s,25*s,a.width-20*s);
 c.drawImage($('rt'),0,36*s);
 c.fillText('Doppler [Hz] vs time [s]',10*s,$('rt').height+62*s);
 c.drawImage($('dt'),0,$('rt').height+72*s);
 c.fillText((lo-150)+' to '+(hi-150)+' dBFS | threshold +'+$('th').value+' dB | '+(d.paired?'static P95':'local P30'),10*s,a.height-20*s,a.width-20*s);
 const l=document.createElement('a');l.href=a.toDataURL();l.download=d.name.slice(0,15)+'.png';l.click()
};
$('play').onclick=()=>{if(timer)return stop();if(+$('t').value===d.n-1)$('t').value=0;
 $('play').textContent='Pauza';timer=setInterval(()=>{$('t').stepUp();draw();if(+$('t').value===d.n-1)stop()},80)};
$('files').onchange=load;for(const k of ['max','points','lines','th','t'])$(k).oninput=draw;
window.onresize=draw;load();
</script></html>"""

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',nargs='?',type=Path,default=Path.home()/'x410_recordings')
    parser.add_argument('--all',action='store_true',help='Include nine additional named walking trials')
    parser.add_argument('--out',type=Path,default=Path('X410-walk.html'))
    args = parser.parse_args()
    paths = discover(args.root)
    if not args.all:
        paths = [p for p in paths if p.name.startswith((STATIC,RADIAL))]
    if not any(p.name.startswith(RADIAL) for p in paths):
        print('UWAGA: brak próby radialnej z 22 września.')
    build(paths,args.out)
