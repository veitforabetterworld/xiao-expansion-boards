from model import *
import json
from concurrent.futures import ThreadPoolExecutor as E
P=[('10 W',.6,21.5),('5 W',.3,21.5),('2 W',.12,20.8),('1 W',.06,20),('0,5 W',.03,19.3),('0,25 W',.015,18.6),('0,1 W',.006,17.6)]
def m(isc,voc,r):
    pm,vm=pmax(isc,voc); vta=36*1.3*.02585; i0=isc/(math.exp(voc/vta)-1); vp=r['VIN']+.25; ip=isc-i0*(math.exp(vp/vta)-1); return vp,vp*ip,pm,vm
def go(j):
    tag,lab,isc,voc,kw=j
    try:
        R=sim(t=kw.pop('t',.12),step=kw.pop('step',2e-5),isc=isc,voc=voc,**kw); r=tail(R,.72); vp,pp,pm,vm=m(isc,voc,r)
        return dict(tag=tag,lab=lab,VPV=round(vp,2),use=round(pp/pm*100),Pmpp=round(pm,2),V5=round(r['V5'],3),PROG=round(r['PROG'],3),I=round(r['I']*1e3,2),ppV=round(r['ppVIN'],3),ppI=round(r['ppI']*1e3,2))
    except Exception as e: return dict(tag=tag,lab=lab,err=str(e)[:60])
J=[]
for vb in (3.0,3.7,4.15):
    for l,i,v in P: J.append((f'laden{vb}',l,i,v,dict(vbat=vb)))
for c,kw in (('nom',{}),('vreg1.07',dict(vreg=1.07)),('vreg.93',dict(vreg=.93)),('beta120',dict(bf=120)),('beta300',dict(bf=300)),('fcc3k',dict(fcc=3e3)),('fcc100k',dict(fcc=100e3)),('C25u',dict(cout=25e-6)),('C150u',dict(cout=150e-6))):
    for l,i,v in (P[3],P[4],P[5]): J.append(('kor_'+c,l,i,v,dict(kw)))
for vc in ((4.92,'kalt'),):
    pass
for l,i,v in (P[1],P[2],P[3]):
    J.append(('frost',l,i,v,dict(cold=True,vreg=1.07,vsdr=1.3,vsdf=1.1)))
    J.append(('hitze',l,i,v,dict(hot=True,vreg=1.07,vsdr=1.3,vsdf=1.1)))
for l,i,v in [('Isc %d mA'%x,x/1000,20.5) for x in (15,30,45,60,75,90,120)]:
    J.append(('lock_neu',l,i,v,dict(cold=True,t=.16)))
    J.append(('lock_alt',l,i,v,dict(cold=True,old=True,R14=15e3,R15=10e3,t=.16)))
cl="0 1 0.04 1 0.0405 0.12 0.09 0.12 0.0905 1 0.16 1"
for c,kw in (('nom',{}),('fcc3k',dict(fcc=3e3)),('fcc100k',dict(fcc=100e3)),('C25u',dict(cout=25e-6)),('C150u',dict(cout=150e-6))):
    J.append(('wolke_'+c,'5 W',.3,21.5,dict(pwl=cl,t=.16,step=2e-5,**kw)))
with E(15) as x: O=list(x.map(go,J))
json.dump(O,open('full.json','w'),indent=0)
print(len(O),'Laeufe,',sum('err' in o for o in O),'Fehler')
