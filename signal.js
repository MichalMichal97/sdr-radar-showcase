// One complex beat tone per frame. Bin spacing is 1 m by construction.
function profiles() {
  let seed = 41;
  const noise = () => ((seed = (1664525*seed+1013904223)>>>0)/4294967296)-.5;
  const N=64, tau=2*Math.PI;
  const basis=Array.from({length:N},(_,k)=>Array.from({length:N},(_,n)=>
    [Math.cos(tau*k*n/N),Math.sin(tau*k*n/N)]));
  return Array.from({length:121},(_,i)=>{
    const range=53-.35*i, amp=i>=59 && i<=65 ? 0 : .76+.19*Math.cos(i/6);
    const iq=basis[0].map((_,n)=>{
      const phase=tau*range*n/N, w=.5-.5*Math.cos(tau*n/N);
      return [w*(amp*Math.cos(phase)+noise()), w*(amp*Math.sin(phase)+noise())];
    });
    return basis.map(row=>{
      let re=0, im=0;
      row.forEach(([c,s],n)=>{
        const [x,y]=iq[n];
        re+=x*c+y*s;
        im+=y*c-x*s;
      });
      return 20*Math.log10(Math.max(1e-8,2*Math.hypot(re,im)/N));
    });
  });
}

function follow(data, threshold, hold) {
  let last=null, speed=0, hits=0;
  return data.map((p,i)=>{
    const peak=Math.max(...p), bin=p.indexOf(peak);
    const detection=peak>=threshold ? bin : null;
    const prediction=last && last.r+speed*(i-last.i);
    if(detection!==null && (!last || Math.abs(bin-prediction)<=3)){
      if(last) speed=.75*speed+.25*(bin-last.r)/(i-last.i);
      last={i,r:bin};
      hits++;
      return {detection,r:bin,state:'TRACK',speed,peak,hits};
    }
    if(last && i-last.i<=hold)
      return {detection,r:prediction,state:'COAST',speed,peak,hits};
    last=null;
    speed=0;
    return {detection,r:null,state:'LOST',speed,peak,hits};
  });
}
if(typeof module!=='undefined') module.exports={profiles,follow};
