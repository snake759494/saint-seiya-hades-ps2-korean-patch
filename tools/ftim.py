"""TIM2/3 고속 디코드(numpy) → RGBA uint8"""
import numpy as np,struct
def clut(b,h):
    co=h['o']+h['hs']+h['isz'];n=h['cc'];ct=h['ct']&0x3f
    if ct==3: c=np.frombuffer(b,np.uint8,4*n,co).reshape(-1,4).copy(); c[:,3]=np.minimum(255,c[:,3].astype(int)*2)
    elif ct==2: c=np.concatenate([np.frombuffer(b,np.uint8,3*n,co).reshape(-1,3),np.full((n,1),255,np.uint8)],1)
    else:
        v=np.frombuffer(b,'<u2',n,co).astype(int); c=np.stack([(v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3,np.where(v&0x8000,255,0)],1).astype(np.uint8)
    if h['it']==5 and not h['ct']&0x80 and n%32==0:
        c=c.reshape(-1,4,8,4)[:,[0,2,1,3]].reshape(-1,4)
    return c
def decode(b,h):
    w,H=h['w'],h['h'];o=h['o']+h['hs'];it=h['it'];n=w*H
    if it in(4,5):
        c=np.zeros((256,4),np.uint8); q=clut(b,h); c[:len(q)]=q[:256]
        if it==5: ix=np.frombuffer(b,np.uint8,n,o)
        else: r=np.frombuffer(b,np.uint8,(n+1)//2,o); ix=np.stack([r&15,r>>4],1).ravel()[:n]
        return c[ix].reshape(H,w,4)
    if it==3: a=np.frombuffer(b,np.uint8,4*n,o).reshape(H,w,4).copy(); a[...,3]=np.minimum(255,a[...,3].astype(int)*2); return a
    if it==2: return np.concatenate([np.frombuffer(b,np.uint8,3*n,o).reshape(H,w,3),np.full((H,w,1),255,np.uint8)],2)
    v=np.frombuffer(b,'<u2',n,o).astype(int); return np.stack([(v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3,np.where(v&0x8000,255,0)],1).astype(np.uint8).reshape(H,w,4)
def unswz8(a):
    """PSMT8 스위즐 해제(256x256 등): a 는 인덱스 HxW"""
    H,w=a.shape; y,x=np.mgrid[0:H,0:w]
    bl=(y&~15)*w+(x&~15)*2; sw=(((y+2)>>2)&1)*4
    py=(((y&~3)>>1)+(y&1))&7; cl=py*w*2+((x+sw)&7)*4; bn=((y>>1)&1)+((x>>2)&2)
    return a.ravel()[bl+cl+bn]
def decode2(b,h):
    if b[4]==0xc4 and h['it']==5:
        ix=np.frombuffer(b,np.uint8,h['w']*h['h'],h['o']+h['hs']).reshape(h['h'],h['w']); c=np.zeros((256,4),np.uint8);q=clut(b,h);c[:len(q)]=q[:256]
        return c[unswz8(ix)]
    return decode(b,h)
