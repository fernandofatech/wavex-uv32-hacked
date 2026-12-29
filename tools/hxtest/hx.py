import serial,time,sys,re
s=serial.Serial(__import__('os').environ.get('PORT','/dev/cu.usbserial-110'),115200,timeout=0.05)
buf=b''
def pump(sec):
    global buf
    t=time.time();out=[]
    while time.time()-t<sec:
        buf+=s.read(4096)
        while b'\n' in buf:
            l,buf=buf.split(b'\n',1); out.append((round(time.time(),2),l.decode('latin1').strip()))
    return out
def cmd(c,wait=0.6):
    out=[]
    for a in range(3):
        ck=chr(65+sum(c.encode())%26)
        for ch in ('!'+c+'='+ck+'\n').encode():
            s.write(bytes([ch])); time.sleep(0.02)
        r=pump(wait); out+=r
        if any(l.startswith('#ok') for t,l in r): break
        if a<2: out+=pump(0.4)
    return out
if __name__=='__main__':
    for l in pump(3): print(l)
    for c in sys.argv[1:]:
        r=cmd(c,1.0); print(c, [x for x in r if x[1].startswith('#')])
