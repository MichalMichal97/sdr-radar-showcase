const el=id=>document.getElementById(id);
const data=profiles(), canvas=el('chart'), ctx=canvas.getContext('2d');
let rows,timer;
function draw(){
  const i=+el('time').value, m=rows[i], w=canvas.clientWidth,h=canvas.clientHeight;
  if(!w)return;
  const scale=devicePixelRatio;
  canvas.width=w*scale; canvas.height=h*scale;
  ctx.scale(scale,scale);
  const dx=(w-54)/121,dy=(h-42)/64;
  const x=j=>38+(j+.5)*dx,y=r=>h-26-(r+.5)*dy;
  data.forEach((p,j)=>p.forEach((v,k)=>{
    const a=Math.max(0,Math.min(1,(v+38)/38));
    ctx.fillStyle='hsl('+(243-80*a)+' 58% '+(9+45*a*a)+'%)';
    ctx.fillRect(x(j)-dx/2,y(k)-dy/2,dx+.5,dy+.5);
  }));
  ctx.font='12px monospace';ctx.fillStyle='#bad0e6';
  for(let k=0;k<=60;k+=10)ctx.fillText(k+'m',2,y(k)+4);
  for(let j=0;j<=120;j+=20)ctx.fillText(j/10+'s',x(j)-9,h-5);
  rows.forEach((o,j)=>{
    if(el('line').checked && j && o.r!==null && rows[j-1].r!==null){
      const coast=o.state==='COAST';
      ctx.strokeStyle=coast?'#ffc464':'#69e4cd';ctx.lineWidth=3;
      ctx.setLineDash(coast?[3,2]:[]);ctx.beginPath();
      ctx.moveTo(x(j-1),y(rows[j-1].r));ctx.lineTo(x(j),y(o.r));ctx.stroke();
    }
    if(el('dots').checked && o.detection!==null){
      ctx.fillStyle='white';ctx.beginPath();ctx.arc(x(j),y(o.detection),1.6,0,7);ctx.fill();
    }
  });
  ctx.fillStyle='#ffffffaa';ctx.fillRect(x(i),12,1,h-34);
  if(m.r!==null){ctx.strokeStyle='white';ctx.setLineDash([]);ctx.lineWidth=2;ctx.beginPath();ctx.arc(x(i),y(m.r),7,0,7);ctx.stroke()}
  el('state').textContent=m.state;el('state').className=m.state==='TRACK'?'':'amber';
  el('range').textContent=m.r===null?'— m':m.r.toFixed(1)+' m';
  el('hits').textContent=m.hits+' / '+(i+1)+' updates';
  el('clock').textContent=(i/10).toFixed(1)+' s';
  el('note').textContent='Peak '+m.peak.toFixed(1)+' dB. '+({TRACK:'The strongest bin passed the threshold and was accepted.',COAST:'No matching update. The amber segment extrapolates the previous motion.',LOST:'No active track. A new qualifying peak can start another track.'})[m.state];
}
function update(){
  rows=follow(data,+el('level').value,+el('hold').value);
  el('db').textContent=el('level').value+' dB';
  el('seconds').textContent=(el('hold').value/10).toFixed(1)+' s';
  draw();
}
function stop(){clearInterval(timer);timer=null;el('play').textContent='Play'}
el('play').onclick=()=>{
  if(timer)return stop();
  if(+el('time').value===120)el('time').value=0;
  el('play').textContent='Pause';
  timer=setInterval(()=>{el('time').stepUp();draw();if(+el('time').value===120)stop()},100);
};
el('reset').onclick=()=>{stop();el('level').value=-10;el('hold').value=9;el('time').value=62;el('dots').checked=el('line').checked=true;update()};
for(const id of ['time','level','hold','dots','line'])el(id).oninput=update;
for(const id of ['real','sim'])el(id).onclick=()=>{
  stop();el('lab').hidden=id==='real';el('field').hidden=id==='sim';
  for(const key of ['real','sim'])el(key).setAttribute('aria-pressed',String(key===id));
  draw();
};
window.onresize=draw;update();
