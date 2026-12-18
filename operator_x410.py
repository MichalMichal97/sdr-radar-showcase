"""Generate offline X410 replay from local SC16 trials or a walk.py projection export."""
import argparse
import base64
import json
from pathlib import Path
import numpy as np

IDS = ['20260915_133921','20260915_133804','20260915_125245','20260922_160139','20260922_155551']
N = 3072

def pack(x):
    return base64.b64encode(np.clip(np.rint(150+20*np.log10(np.maximum(x,1e-8))),0,150).astype('u1')).decode()

def read_trial(path):
    if path.stat().st_size % (8*N) or not 1 <= path.stat().st_size//(800*N) <= 600:
        raise ValueError(f'Niepoprawna długość {path}')
    raw=np.memmap(path,mode='r',dtype='<i2').reshape(-1,N,4)
    fast=np.hanning(N)
    slow=np.hanning(100)[:,None]
    cube=[]
    for i in range(0,len(raw)-99,100):
        a=raw[i:i+100]
        z=(a[:,:,0]+1j*a[:,:,1])/32768
        y=np.fft.fft(z*fast,axis=1)[:,-147:][:,::-1]/fast.sum()
        y-=y.mean(axis=0)
        rd=np.abs(np.fft.fftshift(np.fft.fft(y*slow,axis=0),axes=0))/slow.sum()
        rd[50]=0
        cube.append(rd.astype('f'))
    cube=np.array(cube)
    return dict(name=path.name,n=len(cube),rd=pack(cube),
                rt=pack(cube[:,38:63].max(1)),dt=pack(cube[:,38:63,4:].max(2)))

def render(records,out):
    records.sort(key=lambda d:IDS.index(d['name'][:15]) if d['name'][:15] in IDS else 99)
    if not records:
        raise ValueError('Brak plików X410-1000 w podanym katalogu')
    for d in records:
        for key,width in [('rt',147),('dt',25),('rd',14700)]:
            if key=='rd' and key not in d:
                continue
            if len(base64.b64decode(d[key],validate=True))!=width*d['n']:
                raise ValueError(key)
    with out.open('x',encoding='utf8') as f:
        f.write(PAGE.replace('DATA_HERE',json.dumps(records).replace('<',r'\u003c')))
    print(out.resolve())

PAGE=r'''<!doctype html><html lang="pl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>X410 | Odtwarzacz RX0</title>
<style>
*{box-sizing:border-box}body{max-width:1450px;margin:auto;padding:16px;background:#0a1321;color:#dae6ef;font:15px/1.5 system-ui}
h1{font-size:21px;margin:0}section{border:1px solid #30445c;padding:12px;margin:10px 0;background:#101e30}
button,select{background:#213957;color:white;padding:8px;border:1px solid #466080;font:inherit;max-width:100%;cursor:pointer}
input{accent-color:#58dec6;max-width:100%}.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
#time{flex:1;min-width:120px}#files{width:100%;margin:8px 0}canvas{width:100%;display:block;height:210px;cursor:crosshair}
#rt{height:clamp(280px,34vw,440px)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(345px,100%),1fr));gap:10px}
output,b{color:#7eead9}small{color:#aec2da}table{border-collapse:collapse;width:100%;font:14px monospace}td,th{padding:6px;border-bottom:1px solid #30445c;text-align:left}
label{display:flex;align-items:center;gap:4px;flex-wrap:wrap}#play{background:#116457}article{min-width:0}
</style>
<h1>X410 / RX0 · Odtwarzanie pomiarów</h1>
<select id="files" aria-label="Pomiar"></select><small id="meta"></small>
<section><div class="row"><button id="play">Odtwórz</button><button id="prev">−80 ms</button><button id="next">+80 ms</button>
<select id="speed" aria-label="Tempo"><option value=".25">0,25×</option><option value=".5">0,5×</option><option value="1" selected>1×</option><option value="2">2×</option></select>
<input type="range" id="time" min="0" value="0" aria-label="Czas"><output id="clock"></output></div>
<canvas id="rt"></canvas>
<div class="row"><label>Zakres [m] <select id="max"><option>110</option><option>75</option><option>60</option><option>30</option></select></label>
<label><input id="dots" type="checkbox">Detekcje</label><label><input id="lines" type="checkbox" checked>Ślady</label>
<label><input id="past" type="checkbox">Tylko historia</label><button id="csv">Eksport CSV</button></div>
<small id="hint"></small></section>
<div class="grid"><article>Profil ruchomych ech [dBFS] / odległość [m]<canvas id="profile"></canvas></article>
<article>Doppler [Hz] / czas [s]<canvas id="dt"></canvas></article>
<article id="rdBox">Odległość [m] / Doppler [Hz]<canvas id="rd"></canvas></article></div>
<section><div class="row"><label>CA-CFAR <input id="margin" type="range" min="3" max="25" value="10"><output id="db"></output></label>
<label>Ponad tło <input id="floor" type="range" min="0" max="30" value="12"><output id="bg"></output></label>
<label>Podtrzymanie <input id="hold" type="range" min="0" max="15" value="6"><output id="delay"></output></label>
<button id="reset">Reset</button></div>
<p id="summary"></p>
<div style="overflow:auto"><table><thead><tr><th>ID</th><th>Stan</th><th>R [m]</th><th>dR/dt [m/s]</th><th>Trafienia</th></tr></thead><tbody id="rows"></tbody></table></div>
<small id="method"></small></section>
<details><summary>Jak interpretować wynik?</summary>
<p>Żółte punkty to lokalne maksima. Linie łączą estymaty po potwierdzeniu śladu. Przerywany odcinek oznacza predykcję. COAST oznacza brak dopasowanej obserwacji. ID może się zmienić po utracie śladu. Prędkość wynika ze zmian odległości, dodatni znak oznacza oddalanie. Kliknij wykres główny, by wybrać czas i komórkę. Spacja i strzałki działają poza polami formularza.</p>
<p>RX0, 100 chirpów na ramkę. Profil jest maksimum po Dopplerze ±150 Hz po usunięciu składowej stałej. Dolna mapa czasu uwzględnia wszystkie odległości od 3,75 m. Zakres widoku nie zmienia detekcji. Skala odległości nominalna, bez korekcji opóźnienia. Detektor 1D używa 8 komórek odniesienia i 2 ochronnych po każdej stronie. Pomija 10 skrajnych komórek na obu końcach. Próg w dB nie jest skalibrowanym prawdopodobieństwem fałszywego alarmu.</p>
<p>To analiza offline. Estymacja tła może wykorzystywać cały zapis. Ślad nie potwierdza tożsamości człowieka. Odbicia wielodrogowe mogą tworzyć dodatkowe ślady.</p></details>
<script>
const data=DATA_HERE,$=id=>document.getElementById(id),R=.749481145,T=.08;
const unpack=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const names=['Podejście','Odejście','Daleki marsz','Marsz z postojem','Pusta scena'];
const ids=['20260915_133921','20260915_133804','20260915_125245','20260922_160139','20260922_155551'];
data.forEach((v,i)=>$('files').add(new Option((names[ids.indexOf(v.name.slice(0,15))]||'Pomiar')+' · '+v.name,i)));
let d,rt,dt,rd,ref,frames,lo,hi,bin=32,anim=0,base,start;
const colors=['#73fbe1','#ff87bc','#b5a3ff','#fcad63','#9be171'];
function analyze(){
 const margin=+$('margin').value,floor=+$('floor').value,hold=+$('hold').value;
 $('db').textContent=margin+' dB';$('bg').textContent=floor+' dB';$('delay').textContent=(hold*T).toFixed(2)+' s';
 let active=[],id=0;
 frames=Array.from({length:d.n},(_,i)=>{
 const a=rt.subarray(i*147,(i+1)*147),det=[],thr=[];
 for(let k=10;k<137;k++){
 let sum=0;for(let j=3;j<=10;j++)sum+=10**((a[k-j]-150)/10)+10**((a[k+j]-150)/10);
 thr[k]=Math.max(10*Math.log10(sum/16)+margin,ref[k]+floor);
 if(a[k]-150>=thr[k]&&a[k]>a[k-1]&&a[k]>=a[k+1])det.push((k+1)*R)
 }
 const pairs=[];
 for(const q of active)det.forEach((r,j)=>{
 const dist=Math.abs(q.r+q.v*T-r);
 if(dist<=1.2) pairs.push({q,j,dist})
 });
 const used=new Set(),matched=new Set();
 for(const {q,j} of pairs.sort((a,b)=>a.dist-b.dist)){
 if(used.has(j)||matched.has(q))continue;
 used.add(j);matched.add(q);
 const e=det[j]-q.r-q.v*T;
 q.r+=q.v*T+.42*e;q.v=Math.max(-4,Math.min(4,q.v+.055*e/T));
 q.miss=0;q.hits++;q.ok=q.hits>=3
 }
 for(const q of active)if(!matched.has(q)){q.miss++;q.r+=q.v*T}
 active=active.filter(q=>q.ok?q.miss<=hold:q.miss<=1&&i-q.birth<4);
 det.forEach((r,j)=>{if(!used.has(j))active.push({r,v:0,miss:0,hits:1,id:++id,birth:i,ok:false})});
 return {det,thr,tracks:active.filter(q=>q.ok).map(q=>({...q}))}
 });
 draw()
}
function load(){
 stop();d=data[+$('files').value];rt=unpack(d.rt);dt=unpack(d.dt);rd=d.rd?unpack(d.rd):null;
 $('rdBox').hidden=!rd;
 $('meta').textContent='RX0 · '+(d.n*T).toFixed(2)+' s · '+(rd?'Pełna mapa RD · 100 × 147 · wycięte 0 Hz':'Projekcje RT i DT · brak wspólnej mapy Range–Doppler');
 $('time').max=d.n-1;$('time').value=0;
 const st=d.name.startsWith('20260922')&&data.find(x=>x.name.startsWith('20260922_155551'));
 const a=st?unpack(st.rt):rt;
 ref=Array.from({length:147},(_,k)=>{let v=a.filter((_,j)=>j%147===k).sort();return v[Math.floor((v.length-1)*(st?.95:.3))]-150});
 $('method').textContent=st?'Tło P95 z pustej sceny 22.09. Dla samej pustej sceny to kontrola na danych użytych do estymacji tła.':'Tło P30 z całego wybranego nagrania.';
 let sorted=rt.filter((_,i)=>i%147>=4).sort();lo=sorted[Math.floor(sorted.length*.2)]-150;hi=Math.max(lo+22,sorted[Math.floor(sorted.length*.999)]-150);
 analyze()
}
function draw(){
 const t=+$('time').value,range=+$('max').value,n=Math.round(range/R),f=frames[t];
 bin=Math.min(n-1,bin);
 $('clock').textContent=(t*T).toFixed(2)+' s · '+(t+1)+'/'+d.n;
 $('hint').textContent='Odległość [m] / czas [s] · '+lo+' … '+hi+' dBFS · kursor '+((bin+1)*R).toFixed(2)+' m, '+(rt[t*147+bin]-150)+' dBFS';
 $('summary').textContent=f.det.length+' detekcji · '+f.tracks.length+' śladów · cały zakres detekcji';
 $('rows').innerHTML=f.tracks.map(q=>'<tr><td style="color:'+colors[q.id%5]+'">'+q.id+'</td><td>'+(q.miss?'COAST':'TRACK')+'</td><td>'+q.r.toFixed(2)+'</td><td>'+q.v.toFixed(2)+'</td><td>'+q.hits+'</td></tr>').join('');
 for(const key of ['rt','profile','dt',...(rd?['rd']:[])]){
 const cv=$(key),w=cv.clientWidth,h=cv.clientHeight,W=w-62,H=h-36,c=cv.getContext('2d'),s=devicePixelRatio;
 cv.width=w*s;cv.height=h*s;c.scale(s,s);
 const prof=key==='profile',dop=key==='dt',map=key==='rd',rows=dop?25:n,cols=map?100:prof?n:d.n;
 const x=i=>43+W*(i+.5)/cols,y=k=>10+H*(1-(k+.5)/rows);
 c.save();c.beginPath();c.rect(43,10,W,H);c.clip();
 if(prof){
 const py=v=>10+H*(hi-v)/(hi-lo);
 for(const [color,fn] of [['#69e4cd',k=>rt[t*147+k]-150],['#ffb853',k=>f.thr[k]]]){
 c.beginPath();c.strokeStyle=color;for(let k=0;k<n;k++){let v=fn(k);if(v!==undefined)c.lineTo(x(k),py(v))}c.stroke()
 }
 c.fillStyle='white';c.fillRect(x(bin),10,1,H);
 }else{
 const a=document.createElement('canvas');a.width=cols;a.height=rows;const g=a.getContext('2d'),im=g.createImageData(cols,rows);
 for(let i=0;i<cols;i++)for(let k=0;k<rows;k++){
 if(!map&&$('past').checked&&i>t)continue;
 const v=map?rd[(t*100+i)*147+k]:dop?dt[i*25+k]:rt[i*147+k],q=Math.min(1,Math.max(0,(v-150-lo)/(hi-lo))),o=4*((rows-k-1)*cols+i);
 im.data[o]=21+225*q**4;im.data[o+1]=17+211*q;im.data[o+2]=55+135*Math.sin(q*3);im.data[o+3]=255
 }
 g.putImageData(im,0,0);c.drawImage(a,43,10,W,H);
 if(key==='rt'){
 let prev=new Map();
 for(let i=0;i<($('past').checked?t+1:d.n);i++){
 let now=new Map();
 if($('lines').checked)for(const q of frames[i].tracks){
 now.set(q.id,q.r);
 if(prev.has(q.id)){c.strokeStyle=colors[q.id%5];c.lineWidth=2;c.setLineDash(q.miss?[1,2]:[]);c.beginPath();c.moveTo(x(i-1),y(prev.get(q.id)/R-1));c.lineTo(x(i),y(q.r/R-1));c.stroke()}
 }
 prev=now;
 if($('dots').checked)for(const r of frames[i].det){c.fillStyle='#ffcb48';c.fillRect(x(i)-1,y(r/R-1)-1,3,3)}
 }
 }
 c.fillStyle='#ffffffaa';if(!map)c.fillRect(x(t),10,1,H);if(!dop)c.fillRect(43,y(bin),W,1)
 }
 c.restore();c.fillStyle='#ccdcec';c.font='11px monospace';
 for(let j=0;j<=4;j++){
 c.textAlign='left';c.fillText(Math.round(prof?lo+(hi-lo)*j/4:dop?-150+75*j:range*j/4),3,14+H*(1-j/4));
 c.textAlign='center';c.fillText(map?Math.round(-625+1250*j/4):+(prof?range*j/4:d.n*T*j/4).toFixed(1),43+W*j/4,h-6)
 }
 cv.onclick=e=>{stop();if(!map&&!prof)$('time').value=Math.floor((e.offsetX-43)*d.n/W);
 if(!dop)bin=Math.max(0,Math.min(n-1,Math.floor(n*(prof?(e.offsetX-43)/W:1-(e.offsetY-10)/H))));draw()}
 }
}
function stop(){cancelAnimationFrame(anim);anim=0;$('play').textContent='Odtwórz'}
function tick(now){
 const i=base+Math.floor((now-start)*+$('speed').value/80);
 if(i!==+$('time').value){$('time').value=i;draw()}
 if(i>=d.n-1)return stop();anim=requestAnimationFrame(tick)
}
$('play').onclick=()=>{if(anim)return stop();if(+$('time').value>=d.n-1)$('time').value=0;base=+$('time').value;start=performance.now();$('play').textContent='Pauza';draw();anim=requestAnimationFrame(tick)};
$('speed').onchange=()=>{base=+$('time').value;start=performance.now()};
$('prev').onclick=()=>{stop();$('time').stepDown();draw()};$('next').onclick=()=>{stop();$('time').stepUp();draw()};
document.onkeydown=e=>{if(e.target!==document.body)return;let id={Space:'play',ArrowLeft:'prev',ArrowRight:'next'}[e.code];if(id){e.preventDefault();$(id).click();$(id).blur()}};
$('files').onchange=load;$('time').oninput=()=>{stop();draw()};
for(const id of ['max','dots','lines','past'])$(id).oninput=draw;
for(const id of ['hold','floor','margin'])$(id).oninput=analyze;
$('reset').onclick=()=>{$('margin').value=10;$('floor').value=12;$('hold').value=6;analyze()};
$('csv').onclick=()=>{
 const a=['frame,time_s,id,status,range_m,range_rate_m_s,hits,cfar_db,background_db,hold_frames'];
 frames.forEach((f,i)=>f.tracks.forEach(q=>a.push([i,(i*T).toFixed(2),q.id,q.miss?'COAST':'TRACK',q.r.toFixed(3),q.v.toFixed(3),q.hits,$('margin').value,$('floor').value,$('hold').value].join(','))));
 const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([a.join('\n')],{type:'text/csv'}));link.download=d.name.slice(0,15)+'-tracks.csv';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000)
};
window.onresize=draw;load();
</script></html>'''

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path.home()/'x410_recordings')
    p.add_argument('--gallery',type=Path)
    p.add_argument('--out',type=Path,default=Path('X410-Operator-RD.html'))
    args=p.parse_args()
    if args.gallery:
        records=json.JSONDecoder().raw_decode(args.gallery.read_text(encoding='utf8').split('const data=',1)[1])[0]
    else:
        records=[]
        for stamp in IDS:
            folder=args.root/'field_truth_v0' if stamp.startswith('20260922') else args.root
            matches=list(folder.glob(('**/' if folder!=args.root else '')+stamp+'_X410-1000_raw_sc16_2rx*.dat'))
            if len(matches)!=1:
                raise SystemExit(f'{stamp}: oczekiwano jednego pliku, znaleziono {len(matches)}')
            print(stamp,flush=True)
            records.append(read_trial(matches[0]))
    render(records,args.out)
