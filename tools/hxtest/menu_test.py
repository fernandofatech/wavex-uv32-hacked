from hx import *
import re
pump(2)
def ok(c,w=1.2):
    r=[l for t,l in cmd(c,w) if l.startswith('#ok')]; return r[-1] if r else 'NO'
DIG={1:'K12',2:'K8',3:'K4',4:'K13',5:'K9',6:'K5'}
PAGES=[[('Scan','00'),('Scope','03'),('FM','00'),('Dual','00'),('Repeaters','12'),('Settings','01')],
       [('Satellites','0e'),('GPS','05'),('Compass','05'),('APRS','0f'),('Waypoints','08'),('Sweep','06')],
       [('S-meter','10'),('Hunt','02'),('CW','18'),('Text','0a'),('Pager','1c'),('DTMF','0c')],
       [('Bands','1e'),('Counter','14'),('Timer','15'),('Tools','16'),('SOS','1f')]]
def home():
    for i in range(4):
        if ' s=00' in ok('K0',0.9): return
bad=0
for p,items in enumerate(PAGES):
    for n,(name,want) in enumerate(items,1):
        home(); ok('K1',1.5)
        for _ in range(p): ok('K18',1.2)
        r=ok(DIG[n],2.5); got=re.search(r's=(\w\w)',r); got=got.group(1) if got else '??'
        st=[l for t,l in pump(1.3) if l.startswith('#st')]
        txt=st[-1] if st else ''
        if 'tx=1' in txt: print('TX! abort'); raise SystemExit
        lp=re.search(r'lp=([0-9a-f]+)',txt); lp=int(lp.group(1),16)/2 if lp else None
        flag='OK' if got==want else 'FALHA'
        if got!=want: bad+=1
        print(f'p{p+1} {n} {name:11s} s={got} (esperado {want}) {flag} lp={lp}')
        if name=='Scan': ok('K1',1.2); ok('K0',1)
        if name=='FM': ok('H6',2)
        if name=='Dual': ok('H5',2)
home()
print('falhas',bad, ok('K0'))
