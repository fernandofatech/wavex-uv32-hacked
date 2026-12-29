from hx import *
D={'1':12,'2':8,'3':4,'4':13,'5':9,'6':5,'7':14,'8':10,'9':6,'0':11}
allst=[];bad=0
def run(c,w=0.8):
    r=cmd(c,w)
    for t,l in r:
        if ' tx=1' in l: raise SystemExit('ABORT TX '+c)
        if l.startswith('#st'): allst.append((t,l))
    global bad; bad+=sum(1 for t,l in r if l.startswith('#bad'))
    ok=[l for t,l in r if l.startswith('#ok')]
    return ok[-1] if ok else 'NO-ANSWER'
def st_now(sec=1.3):
    r=pump(sec); x=[l for t,l in r if l.startswith('#st')]
    for t,l in r:
        if l.startswith('#st'): allst.append((t,l))
        if ' tx=1' in l: raise SystemExit('ABORT TX')
    return x[-1] if x else 'NO-STATUS'
def lpmax(since):
    v=[int(re.search(r'lp=([0-9a-f]+)',l).group(1),16)/2 for t,l in allst if t>=since]
    return max(v) if v else None
def test(name,cmds,check=None):
    t0=time.time()
    for i in range(3):
        if run('K0').startswith('#ok s=00'): break
    for c,w in cmds: last=run(c,w)
    st=st_now()
    print(f'{name:22s} {last:22s} maxloop={lpmax(t0)}ms | {st[3:70]}',flush=True)
pump(1)
test('VFO mode (held 87)',[('H135',1.5)])
test('type 145.550',[(f'K{D[d]}',0.4) for d in '145550'])
test('knob +5 / -3',[('R5',1),('L3',1)])
test('up/down keys',[('K16',0.6),('K16',0.6),('K17',0.6)])
test('type 439.000',[(f'K{D[d]}',0.4) for d in '439000'])
test('reverse on/off',[('H129',1.2),('H129',1.2)])
test('offset screen',[('H130',1.5),('K0',1)])
test('monitor on/off',[('H131',1.5),('H131',1.2)])
test('dual watch on',[('H5',2.5)])
test('dual watch off',[('H5',2)])
test('channels mode',[('H135',1.5)])
test('channel up x3',[('K16',0.6)]*3)
test('zone next x2',[('H132',1),('H132',1)])
test('scan 8 s',[('H3',8)])
test('scan stop',[('K32',2),('K32',2)])   # FM on stops it, FM off comes back (OK only opens the apps and the scan goes on; BACK would mark the channel Skip)
test('FM on',[('K32',2)])
test('FM seek up',[('K18',6)])
test('FM seek down',[('K19',6)])
test('FM scan (#)',[('K7',8)])
test('FM stop + off',[('K0',1),('K32',2)])
test('A/B side (*)',[('K15',1.5),('K15',1.5)])
test('TX power cycle',[('H134',1),('H134',1),('H134',1)])

print('linhas recusadas (#bad):',bad)
