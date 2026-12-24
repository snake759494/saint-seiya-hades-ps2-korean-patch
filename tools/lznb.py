"""CMPS(LZSS) 고속판: numba"""
import numpy as np,struct
from numba import njit
@njit(cache=True)
def _dec(b,size):
    ring=np.zeros(4096,np.uint8); r=0xfee; out=np.zeros(size+32,np.uint8); n=0;p=16;fl=0
    while n<size:
        fl>>=1
        if not fl&0x100: fl=int(b[p])|0xff00; p+=1
        if fl&1:
            c=b[p];p+=1;out[n]=c;n+=1;ring[r]=c;r=(r+1)&0xfff
        else:
            i=int(b[p])|((int(b[p+1])&0xf0)<<4); j=(int(b[p+1])&15)+3; p+=2
            for k in range(j):
                c=ring[(i+k)&0xfff];out[n]=c;n+=1;ring[r]=c;r=(r+1)&0xfff
    return out[:size]
def dec(b):
    assert b[:4]==b'CMPS'
    return _dec(np.frombuffer(b+bytes(8),np.uint8),struct.unpack_from('<I',b,8)[0]).tobytes()
@njit(cache=True)
def _enc(buf,pre,depth):
    N=4096;F=18;end=len(buf);n=end
    head=np.full(1<<16,-1,np.int64);prev=np.full(n,-1,np.int64)
    ml=np.zeros(n,np.int64);mp=np.zeros(n,np.int64)
    for pos in range(max(0,pre-N+F),end):
        if pos+3>end: break
        h=((int(buf[pos])*2654435)^(int(buf[pos+1])*40503)^(int(buf[pos+2])*65599))&0xffff
        if pos>=pre:
            best=0;bp=0;c=head[h];t=0;lim=min(F,end-pos)
            while c>=0 and pos-c<N-F and t<depth:
                l=0
                while l<lim and buf[c+l]==buf[pos+l]: l+=1
                if l>best:
                    best=l;bp=c
                    if l==lim: break
                c=prev[c];t+=1
            if best>=3: ml[pos]=best;mp[pos]=bp
        prev[pos]=head[h];head[h]=pos
    L=end-pre;cost=np.zeros(L+1,np.int64);ch=np.zeros(L+1,np.int64)
    for i in range(L-1,-1,-1):
        bc=cost[i+1]+9;bl=1
        for l in range(3,ml[i+pre]+1):
            v=cost[i+l]+17
            if v<bc: bc=v;bl=l
        cost[i]=bc;ch[i]=bl
    out=np.zeros(L+L//8+16,np.uint8);o=0;i=0
    while i<L:
        fi=o;o+=1;fl=0
        for bit in range(8):
            if i>=L: break
            l=ch[i];p=i+pre
            if l==1: fl|=1<<bit;out[o]=buf[p];o+=1;i+=1
            else:
                ri=mp[p]&0xfff;out[o]=ri&0xff;out[o+1]=((ri>>4)&0xf0)|(l-3);o+=2;i+=l
        out[fi]=fl
    return out[:o]
def enc(data,typ=1,depth=1024):
    return struct.pack('<4sIII',b'CMPS',typ,len(data),0)+_enc(np.frombuffer(bytes(0xfee)+bytes(data),np.uint8),0xfee,depth).tobytes()
