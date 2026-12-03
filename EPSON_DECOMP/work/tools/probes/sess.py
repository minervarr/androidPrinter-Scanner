import socket,struct,sys,time
import os
IP=os.environ['EPSON_IP']  # printer address: ask the owner, never commit it
def hdr(t,sub,n): return b'IS'+bytes([t,sub])+b'\x00\x0c'+struct.pack('>I',n)+b'\0\0'
def rd(s,n,to=6):
    s.settimeout(to);b=b''
    try:
        while len(b)<n:
            c=s.recv(n-len(b))
            if not c:break
            b+=c
    except socket.timeout: pass
    return b
s=socket.create_connection((IP,1865),timeout=5)
rd(s,17,3)
def xfer(cmd,rl):
    s.sendall(hdr(0x20,0,len(cmd)+8)+struct.pack('>II',len(cmd),rl)+cmd)
    h=rd(s,12)
    if len(h)<12: return None
    return rd(s,struct.unpack('>I',h[6:10])[0])
try:
    s.sendall(hdr(0x21,0,7)+bytes([1,0xa0,4,0,0,0,30])); print('lock',rd(s,13).hex())
    for a in sys.argv[1:]:
        c,rl=a.split(':'); b=xfer(bytes.fromhex(c),int(rl)); print(c,'->',None if b is None else b.hex())
        if b is None: break
finally:
    s.sendall(hdr(0x21,1,0)); time.sleep(1); s.close()
