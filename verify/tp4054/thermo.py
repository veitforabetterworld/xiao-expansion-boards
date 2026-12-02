"""Schwellen des LM393-Thermostaten, wenn COLD/HOT zusaetzlich ueber BAV70 + Rinj in PROG speisen."""
import math
B=3950;R0=10e3;T0=298.15
Rn=lambda t:R0*math.exp(B*(1/(t+273.15)-1/T0))
def bis(f,a,b):
    fa=f(a)
    for _ in range(70):
        m=(a+b)/2; fm=f(m)
        if (fa<0)==(fm<0): a,fa=m,fm
        else: b=m
    return (a+b)/2
def high(V,Rup,Ra,Vol=.08):
    I=(V-Vol)/(Rup+2*Ra); return V-I*Rup, Vol+I*Ra, I
def tcold(V,vo,R2=30e3,R3=4.7e3,R6=300e3):
    g=1/R2+1/R3+1/R6; return (V/R2+vo/R6)/g
def tntc(V,t,R1=4.7e3,R4=100e3,R5=39e3,R7=2e6,vh=.1):
    # Knoten x=T_NTC, y=T_HOT
    Rt=Rn(t); a=1/Rt+1/R1+1/R4; b=1/R4; c=1/R4; d=1/R4+1/R5+1/R7
    e=V/Rt; f=vh/R7; det=a*d-b*c; x=(e*d+b*f)/det; y=(a*f+c*e)/det; return x,y
def th(V=4.92,Rup=10e3,Rinj=None,R6=300e3,R7=2e6):
    vhc=high(V,Rup,Rinj)[0] if Rinj is not None else V
    vhh=vhc
    cold_on=bis(lambda t:tntc(V,t,R7=R7)[0]-tcold(V,.1,R6=R6),-30,30)      # faellt: Output geht hoch
    cold_off=bis(lambda t:tntc(V,t,R7=R7)[0]-tcold(V,vhc,R6=R6),-30,30)
    hot_on=bis(lambda t:tntc(V,t,R7=R7,vh=.1)[1]-tcold(V,.1,R6=R6),10,70)
    hot_off=bis(lambda t:tntc(V,t,R7=R7,vh=vhh)[1]-tcold(V,.1,R6=R6),10,70)
    return cold_on,cold_off,hot_on,hot_off,vhc
if __name__=='__main__':
    print('bisher',[round(x,2) for x in th()])
    for Rup in (4.7e3,10e3):
        for V in (4.92,4.3,3.9):
            h=high(V,Rup,18e3); print(int(Rup),V,'Vhigh',round(h[0],2),'PROG',round(h[1],2),'uA',round(h[2]*1e6))
        print(int(Rup),'Schwellen',[round(x,2) for x in th(4.92,Rup,18e3)])
    # ungünstig: R +-1 %, Vol 0
    for V in (4.92,3.9): print('min PROG',V,round((V)*17.82e3/(4.747e3+18.18e3+17.82e3),3))
