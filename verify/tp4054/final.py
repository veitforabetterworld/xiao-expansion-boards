from model import *
import json
from concurrent.futures import ThreadPoolExecutor as E
vta=36*1.3*.02585
def run(j):
    tag,lab,isc,voc,kw,win=j
    try:
        R=sim(isc=isc,voc=voc,**kw); x=[r for r in R if win[0]<=r[0]<=win[1]]
        return dict(tag=tag,lab=lab,VINmin=round(min(r[1] for r in x),2),VINmax=round(max(r[1] for r in x),2),V5min=round(min(r[2] for r in x),2),V5max=round(max(r[2] for r in x),3),PROGmax=round(max(r[3] for r in x),2),Imin=round(min(r[4] for r in x)*1e3,2),Imax=round(max(r[4] for r in x)*1e3,2))
    except Exception as e: return dict(tag=tag,lab=lab,err=str(e)[:50])
cl="0 1 0.04 1 0.0405 0.12 0.09 0.12 0.0905 1 0.16 1"
J=[]
for c,kw in (('nominal',{}),('Regler 3 kHz',dict(fcc=3e3)),('Regler 100 kHz',dict(fcc=100e3)),('Cout 25 µF',dict(cout=25e-6)),('Cout 150 µF',dict(cout=150e-6)),('beta 120',dict(bf=120))):
    J.append(('wolke',c+' Wolke',.3,21.5,dict(pwl=cl,t=.16,step=2e-5,**kw),(.07,.09)))
    J.append(('danach',c+' nach Wolke',.3,21.5,dict(pwl=cl,t=.16,step=2e-5,**kw),(.13,.16)))
wc=dict(vreg=1.07,vsdr=1.3,vsdf=1.1)
for name,f in (('Frost',dict(cold=True)),('Hitze',dict(hot=True))):
    for l,i,v in (('5 W',.3,21.5),('1 W',.06,20),('0,5 W',.03,19.3)):
        for vb in (3.0,4.0): J.append(('sperre',f'{name} {l} Akku {vb} V',i,v,dict(vbat=vb,t=.12,step=2e-5,**f,**wc),(.09,.12)))
# langsamer Sonnenaufgang bei Frost: Sonne 0..1 von 0,05 s bis 0,75 s, Isc 120 mA
J.append(('aufgang','neu',.12,20.8,dict(cold=True,pwl='0 0.02 0.05 0.02 0.75 1 0.8 1',t=.8,step=2e-5),(.76,.8)))
J.append(('aufgang','alt',.12,20.8,dict(cold=True,old=True,R14=15e3,R15=10e3,pwl='0 0.02 0.05 0.02 0.75 1 0.8 1',t=.8,step=2e-5),(.76,.8)))
with E(15) as x: O=list(x.map(run,J))
json.dump(O,open('final.json','w'))
for o in O: print(o)
