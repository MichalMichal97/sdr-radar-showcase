"""Run all four tracker/detector combinations in the generated offline app."""
import argparse
import csv
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

def run(page, out):
    writer=csv.writer(out)
    writer.writerow(['trial','detector','tracker','frames','ids','longest','multiple','coast','max_coast','measured_frames','median_v_longest'])
    for i in range(page.locator('#files option').count()):
        page.select_option('#files',str(i))
        for mode in ['1','2']:
            if mode=='2' and page.is_disabled('#mode'):
                continue
            page.select_option('#mode',mode)
            for tracker in ['ab','kf']:
                page.select_option('#tracker',tracker)
                stats=page.evaluate("""()=>{
                  const ids=new Map();let multi=0,coast=0,maxMiss=0,measured=0;
                  for(const f of frames){
                    if(f.tracks.length>1)multi++;
                    if(f.tracks.some(q=>!q.miss))measured++;
                    for(const q of f.tracks){
                      if(!Number.isFinite(q.r+q.v)||('a' in q&&!(q.a*q.c>q.b*q.b&&q.a>0)))throw Error('invalid estimate');
                      if(!ids.has(q.id))ids.set(q.id,[]);
                      ids.get(q.id).push(q);
                      if(q.miss)coast++;
                      maxMiss=Math.max(maxMiss,q.miss);
                    }
                  }
                  const longest=[...ids.values()].sort((a,b)=>b.length-a.length)[0]||[];
                  const vs=longest.filter(q=>!q.miss).map(q=>q.v).sort((a,b)=>a-b);
                  return [frames.length,ids.size,longest.length,multi,coast,maxMiss,measured,vs.length?((vs[Math.floor(vs.length/2)]+vs[Math.floor((vs.length-1)/2)])/2).toFixed(3):''];
                }""")
                assert stats[5]<=6
                writer.writerow([page.evaluate('d.name.slice(0,15)'),mode,tracker,*stats])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html',type=Path)
    parser.add_argument('--chromium')
    args=parser.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.chromium)
        page=browser.new_page()
        page.goto(args.html.resolve().as_uri())
        run(page,sys.stdout)
        browser.close()
