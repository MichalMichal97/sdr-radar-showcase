"""Build the offline portfolio viewer from the five-trial RD export."""
import base64,json,subprocess,sys
from pathlib import Path
import numpy as np
from operator_x410 import PAGE,IDS

def build(source,output):
    data=json.JSONDecoder().raw_decode(source.read_text(encoding='utf8').split('const data=',1)[1])[0]
    byname={v['name'][:15]:v for v in data}
    records=[byname[k] for k in IDS]
    engine=PAGE[PAGE.index('const power='):PAGE.index('function analyze()')]
    script="""const R=.749481145,T=.08,$=k=>({value:({margin:10,floor:12,hold:6})[k]});
    let d,rt,rd,ref;
    """+engine+"""
    const data=JSON.parse(require('fs').readFileSync(0,'utf8'));
    const res=data.map((trial,index)=>{
      d=trial;rt=Uint8Array.from(Buffer.from(d.rt,'base64'));rd=Buffer.from(d.rd,'base64');
      const a=index>=3?Uint8Array.from(Buffer.from(data[4].rt,'base64')):rt;
      ref=Array.from({length:147},(_,k)=>{let v=a.filter((_,j)=>j%147===k).sort();return v[Math.floor((v.length-1)*(index>=3?.95:.3))]-150});
      return compute(true,'kf').map(f=>f.tracks.map(q=>[q.id,+q.r.toFixed(3),+q.v.toFixed(3),q.fd,q.miss]));
    });process.stdout.write(JSON.stringify(res))"""
    tracks=json.loads(subprocess.run(['node','-e',script],input=json.dumps(records),text=True,capture_output=True,check=True).stdout)
    bundle=[]
    for d,track in zip(records,tracks):
        rd=np.frombuffer(base64.b64decode(d['rd']),'u1').reshape(d['n'],100,147)[:,38:63,:]
        assert rd.max(1).tobytes()==base64.b64decode(d['rt'])
        bundle.append(dict(n=d['n'],cube=base64.b64encode(rd.tobytes()).decode(),track=track))
    page=Path(__file__).with_name('showcase.html').read_text(encoding='utf8')
    with output.open('x',encoding='utf8') as f:
        f.write(page.replace('__TRIALS__',json.dumps(bundle,separators=(',',':'))))

if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
