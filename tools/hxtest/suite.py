from hx import *
import json
log=[]
def run(c,w):
    r=cmd(c,w); log.extend(r)
    for t,l in r:
        if ' tx=1' in l: raise SystemExit('ABORT: TX seen after '+c+': '+l)
    ok=[l for t,l in r if l.startswith('#ok')]
    st=[l for t,l in r if l.startswith('#st')]
    return ok,st
def lp(st):
    v=[int(re.search(r'lp=([0-9a-f]+)',l).group(1),16)/2 for l in st if 'lp=' in l]
    return max(v) if v else None
def home():
    for i in range(4):
        ok,st=run('K0',0.7)
        if ok and ok[-1].startswith('#ok s=00'): return True
    return False
pump(1)
res=[]
def step(name,cmds):
    home()
    allst=[];oks=[]
    for c,w in cmds:
        ok,st=run(c,w); allst+=st; oks+=ok
    gaps=[]
    ts=[t for t,l in log[-200:] if l.startswith('#st')]
    back=home()
    scr=oks[0].split()[1] if oks else '?'
    res.append((name,scr,lp(allst),back))
    print(f'{name:14s} {scr:6s} maxloop={lp(allst)} ms  back_home={back}',flush=True)
APPS={16:'sos (abrir)',5:'dual on',6:'fm',8:'settings',1:'spectrum',2:'hunt',7:'gps',9:'range',10:'band',11:'waypoints',12:'cw',13:'text',17:'sat',18:'aprs',19:'compass',20:'smeter',21:'repeaters',22:'freqcount',23:'clock',24:'tools',25:'pager'}
for n,name in APPS.items():
    step(name,[('H%d'%n,3)]+([] if n in (5,6,16) else [('K16',1),('K17',1),('R2',1),('L2',1),('K16',1.5)]))   # dual and FM land on the home screen: keys there would change the channel or zone
json.dump(log,open('suite-log.json','w'))
