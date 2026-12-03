import struct,sys
def an(fn):
    d=open(fn,'rb').read()
    i=d.find(b'\x1b(e\x02\x00')+7; seq=[]; adv=0; pos=0; res=[]
    while i<len(d):
        if d[i:i+3]==b'\x1b(v': adv=struct.unpack('<I',d[i+5:i+9])[0]; pos+=adv; i+=9; npass=len(res); res.append(('v',adv,pos))
        elif d[i:i+3]==b'\x1b($': i+=9
        elif d[i:i+2]==b'\x1bi':
            col,comp,bits,w,h=d[i+2],d[i+3],d[i+4],*struct.unpack('<HH',d[i+5:i+9]); i+=9
            rows=[];cur=bytearray()
            while len(rows)<h:
                c=d[i]; i+=1
                if c<128: cur+=d[i:i+c+1]; i+=c+1
                else: cur+=bytes([d[i]])*(257-c); i+=1
                while len(cur)>=w and len(rows)<h: rows.append(bytes(cur[:w])); cur=cur[w:]
            nz=[k for k,r in enumerate(rows) if any(r)]
            if nz: res.append(('c',col,nz,pos))
        elif d[i]==0x0d: i+=1
        else: break
    return res
for r in sys.argv[1:]:
    print(r,[x for x in an(r) if x[0]=='c'])
