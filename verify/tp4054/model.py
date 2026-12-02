import math,sys,re,subprocess,tempfile,os
W=lambda hz:2*math.pi*hz
MODELS=""".model IDEAL D(IS=1u RS=5m N=0.3)
.model BODY D(IS=1n RS=20m N=1.1)
.model B5819 D(IS=3u RS=0.08 N=1.1 BV=42 IBV=1m CJO=60p)
.model D4148 D(IS=2.5n RS=0.6 N=1.9 BV=100 IBV=1u CJO=2p)
.model MMBT5401 PNP(IS=20f BF={bf} VAF=100 IKF=0.2 RB=10 CJE=30p CJC=6p TF=1n TR=100n BVEB=6)
"""
def tps(vin='VIN',fb='FB',sw='SW'):
    on=f"min(1,max(0,(V({vin})-5.3)*5))"; err=f"(1.221-V({fb}))"; k1,k2=24e3/2170,54e3/2590
    ilim="min(1,max(0,(4.0-I(VUam))*5))"; ovp=f"min(1,max(0,(1.221*1.125-V({fb}))*50))"
    duty=f"(min(0.87,max(0,25*V(y2)/max(V({vin}),1)))*{on}*{ilim}*{ovp})"
    return f"""Cx0 x0 0 1
Bx0 0 x0 I = {W(2165):.1f}*{err}
Vhi hi 0 1.5
Dhi x0 hi IDEAL
Vlo lo 0 -0.2
Dlo lo x0 IDEAL
Brst x0 0 I = (1-{on})*V(x0)*10
Clp1 lp1 0 {1/W(24e3):.4e}
Blp1 0 lp1 I = V(x0)-V(lp1)
By1 y1 0 V = {k1:.4f}*V(x0)+{1-k1:.4f}*V(lp1)
Clp2 lp2 0 {1/W(54e3):.4e}
Blp2 0 lp2 I = V(y1)-V(lp2)
By2 y2 0 V = min(1.5,max(-0.1,{k2:.4f}*V(y1)+{1-k2:.4f}*V(lp2)))
Bsw swi 0 V = {duty}*V({vin})
VUam swi swj 0
Dsw swj {sw} IDEAL
Csw {sw} 0 470p
Bin {vin} 0 I = {duty}*max(I(VUam),0)+4.4m*{on}+20u*min(1,max(0,V({vin})/5))
Dhs {sw} {vin} BODY
"""
def tp4054(fcc=30e3,vreg=1.0,vsdr=1.21,vsdf=1.0,imax=.6):
    K=W(fcc)/10
    # s: 1 = Abschaltung ueber PROG (Hysterese); x: Ladestrom in A
    return f"""Bq VCC 0 I = (150u+50u*(1-V(s)))*min(1,V(VCC)/3)
Cs s 0 1u
Bs 0 s I = 1u*( (V(PROG)>{vsdr} ? 1e3*(1-V(s)) : 0) - (V(PROG)<{vsdf} ? 1e3*V(s) : 0) )
Rsl s 0 1G
Cxc xc 0 1
Bxc 0 xc I = {K:.3f}*({vreg}-V(PROG))*(1-V(s)) - 3e4*V(s)*V(xc)-(V(uv)<0.5 ? 1e3*V(xc) : 0)
Dxh xc xh IDEAL
Vxh xh 0 {imax}
Dxl xl xc IDEAL
Vxl xl 0 -0.002
Cuv uv 0 1u
Buv 0 uv I = 1u*( (V(VCC)>3.8 ? 1e4*(1-V(uv)) : 0) - (V(VCC)<3.6 ? 1e4*V(uv) : 0) )
Ruv uv 0 1G
Bib BATI 0 V = max(0,min(V(xc), min(max(0,(4.2-V(BAT))*2), max(0,(V(VCC)-V(BAT)-0.03)/0.9))))*V(uv)
Bvc VCC 0 I = V(BATI)
Bbt 0 BAT I = V(BATI)
Bpg 0 PROG I = V(BATI)/1000 + 2u
Rpc PROG pc 1k
Dpc pc pcl D4148
Vpc pcl 0 1.9
"""
def panel(isc,voc,sun=1.0,pwl=None):
    vta=36*1.3*0.02585*1.0; i0=isc/(math.exp(voc/vta)-1)
    S=("V(sunn)" if pwl else str(sun)); X=(f"Vsun sunn 0 PWL({pwl})\n" if pwl else ""); return X+f"""Bpv 0 PV I = {S}*{isc}-{i0:.4e}*(exp(min(V(PV),{voc*1.3:.2f})/{vta:.4f})-1)
Rpvp PV 0 1e5
Rpvs PV VRAW 0.3
""",vta,i0
def pmax(isc,voc,sun=1.0):
    vta=36*1.3*.02585; i0=isc/(math.exp(voc/vta)-1); best=(0,0)
    for k in range(1,800):
        v=voc*k/800; i=sun*isc-i0*(math.exp(v/vta)-1); best=max(best,(v*max(i,0),v))
    return best
def net(isc=.3,voc=21.5,sun=1.,vbat=3.7,cold=False,hot=False,R13=56e3,R14=18e3,R15=2.2e3,Ra=18e3,Rol=0.08,Rup=4.7e3,RP=10e3,bf=250,fcc=30e3,cout=60e-6,dload=True,vreg=1.0,solar=True,Rc=5.1e3,pwl=None,old=False,vsdr=1.21,vsdf=1.0,extra='',t=.25,step=2e-5,uic=True,D5=True):
    p,_,_=panel(isc,voc,sun,pwl)
    src=f"""* Lader 12 V Solar mit TP4054
{MODELS.format(bf=bf)}{p}DRAW VRAW VIN B5819
C3 VIN 0 3u
C5 VIN 0 100n
{tps()}D3 0 SW B5819
L1 SW V5L 22u
RL V5L V5 0.45
COUT V5 0 {cout}
R10 V5 FB 10k
R11 FB 0 3.3k
C9 V5 FB 2.2n
R12 FB FBRC 510
C10 FBRC 0 100n
C11 FB 0 150p
RVCC V5 VCC 0.02
CVCC VCC 0 3u
{tp4054(fcc=fcc,vreg=vreg,vsdr=vsdr,vsdf=vsdf)}RA PROG CA {Ra}
RB PROG CB {Ra}
CPROG PROG 0 15p
Vbat bt 0 {vbat}
Rbat BAT bt 0.15
"""
    if solar:
        src+=f"""R13 VIN PVD {R13}
R14 PVD 0 {R14}
R15 V5 PVE {R15}
Q5 PVC PVD PVE MMBT5401
"""
        src+=("RC PVC FB 1\n" if old else f"RC PVC FB {Rc}\nD5 PVC PROG D4148\n")
    src+=(f"R8 V5 CA {Rup}\nRheat V5 0 60\n" if cold else f"VCA CA 0 {Rol}\n")
    src+=(f"R9 V5 CB {Rup}\n" if hot else f"VCB CB 0 {Rol}\n")
    return src+extra
RUN=lambda n,t,step:n+f"\n.options method=gear reltol=2e-3 abstol=1n vntol=50u itl4=200\n.ic V(VIN)=12 V(V5)=0.5 V(xc)=0 V(s)=0 V(uv)=0\n.tran {step} {t} uic\n.control\nrun\nwrdata OUT v(VIN) v(V5) v(PROG) v(BATI) v(FB)\nquit\n.endc\n.end\n"
def sim(**k):
    t=k.pop('t',.08); step=k.pop('step',5e-6); n=net(**k)
    d=tempfile.mkdtemp(); f=d+'/a.cir'; o=d+'/o'
    open(f,'w').write(RUN(n,t,step).replace('OUT',o))
    r=subprocess.run(['ngspice','-b',f],capture_output=True,text=True,timeout=150)
    if not os.path.exists(o) and not os.path.exists(o+'.data'): raise RuntimeError(r.stdout[-700:]+r.stderr[-300:])
    p=o if os.path.exists(o) else o+'.data'; R=[]
    for l in open(p):
        a=l.split()
        if len(a)>=10 and a[0][0] in '0123456789':
            R.append((float(a[0]),float(a[1]),float(a[3]),float(a[5]),float(a[7]),float(a[9])))
    subprocess.run(['rm','-rf',d]); return R
def tail(R,fr=.6):
    t=R[-1][0]; x=[r for r in R if r[0]>t*fr]; n=len(x)
    f=lambda i:sum(r[i] for r in x)/n; pp=lambda i:max(r[i] for r in x)-min(r[i] for r in x)
    return dict(VIN=f(1),V5=f(2),PROG=f(3),I=f(4),ppVIN=pp(1),ppI=pp(4),ppV5=pp(2),npts=len(R))
