"""Replot a trusted walk.py export. Requires numpy, scipy and matplotlib."""
import base64
import json
from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import theilslopes
from walk import HTML, STEP

cases = [
    ('20260915_133921','Podejście',25,70,75,-114,-76),
    ('20260915_133804','Odejście',30,75,75,-114,-76),
    ('20260915_125245','Marsz w oddali',65,100,110,-114,-84),
    ('20260922_160139','Podejście i powrót',0,0,60,-89,-39),
    ('20260922_155551','Pusta scena',0,0,60,-89,-39)]
src=Path(sys.argv[1]).read_text(encoding='utf8')
records=json.JSONDecoder().raw_decode(src.split('const data=',1)[1])[0]
by_id={d['name'][:15]:d for d in records}
selected=[]
fig=plt.figure(figsize=(14,11),facecolor='#071423')
ink='#ebf5ff'
aqua='#6ae7cb'
def label(x,y,s,size=12,color=ink,weight='normal'):
    fig.text(x,y,s,fontsize=size,color=color,weight=weight)
label(.065,.95,'USRP X410     /     RX0      •      WRZESIEŃ 2026',12,aqua,'bold')
label(.065,.895,'Jak radar widzi kierunek marszu?',28,ink,'bold')
label(.065,.853,'Każdy panel to osobna rejestracja. Jasność pokazuje siłę echa po tłumieniu składowej stałej.',14)
for i,(key,title,l,h,top,lo,hi) in enumerate(cases):
    d=by_id[key]
    a=np.frombuffer(base64.b64decode(d['rt']),'u1').reshape(d['n'],147).astype(float)-150
    r=np.arange(1,148)*STEP
    T=.08*len(a)
    sub=''
    if h:
        m=(r>=l)&(r<=h)
        z=r[m][a[:,m].argmax(1)]
        v,b,*_=theilslopes(z,(np.arange(len(a))+.5)*.08)
        sub=f'{b:.0f} → {b+v*T:.0f} m   ·   {v:+.2f} m/s'.replace('.',',')
    selected.append(dict(d,caption=title+'  '+sub))
    if i==2:
        continue
    col=i in (1,4)
    x=.068+.485*col
    y=.526 if i<2 else .153
    label(x,y+.265,title,17,ink,'bold')
    label(x,y+.234,sub or ('Ruch w dwóch odcinkach' if i==3 else 'Pasmo tła w pobliżu 24–25 m'),13,aqua)
    ax=fig.add_axes([x,y,.39,.213])
    ax.imshow(a.T,origin='lower',extent=(0,T,.5*STEP,147.5*STEP),aspect='auto',vmin=lo,vmax=hi,cmap='viridis',interpolation='nearest')
    ax.set_ylim(1,top)
    ax.set_xlabel('Czas [s]',color=ink)
    ax.set_ylabel('Odległość [m]',color=ink)
    ax.tick_params(colors=ink,length=3)
    for sp in ax.spines.values():sp.set_visible(False)
label(.065,.068,'Skala barw w górnym rzędzie od −114 do −76 dBFS, w dolnym od −89 do −39 dBFS. Okno analizy 80 ms.',12)
label(.065,.038,'Odległości nominalne. Prędkość radialną oszacowano z nachylenia pasma echa metodą Theila–Sena.',12)
fig.savefig('Marsz-X410.png',dpi=150)
page=HTML.replace('new Option(v.name,i)','new Option(v.caption,i)').replace('type="checkbox" checked','type="checkbox"')
page=page.replace("d=data[+$('files').value];","d=data[+$('files').value];$('max').value=+$('files').value>=3?'60':'110';")
page=page.replace('Jak radar widzi marsz?</h1>', 'Jak radar widzi marsz?</h1><p>Wybierz próbę i przeciągnij kursor po wykresie. Opadające pasmo oznacza podejście, a rosnące odejście. Wartości w menu to przybliżenia z dopasowania prostej do maksimum echa w wybranym zakresie odległości.</p>')
page=page.replace('Sprawdź przesunięcie względem początku zapisu.', 'To plan orientacyjny. Na mapie zmianę odległości widać około 11–19 s i 24–32 s.')
page=page.replace('Przebieg do oceny wizualnej','Pomiar RX0 · skala barw dopasowana do rejestracji')
Path('Marsz-X410.html').write_text(page.replace('__DATA__',json.dumps(selected).replace('<',r'\u003c')),encoding='utf8')
