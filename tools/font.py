"""font.bin + ELF 코드표 재구성. 표: ELF 0x31f4c4, 1567쌍(문자코드→글리프). 16x22 4bpp, 외곽선 없음"""
import struct,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
TAB=0x31f4c4; NBIG=1567
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_TTF='NanumSquareNeo-dEb.ttf'; FONT_SZ=20; W,H=16,22
def load_font(raw):
    n=struct.unpack_from('<I',raw,4)[0]; offs=list(struct.unpack_from(f'<{n}I',raw,8))
    ends=offs[1:]+[len(raw)]
    return [raw[o:e] for o,e in zip(offs,ends)], raw[8+4*n:offs[0]]
_f={}
def render(ch,ttf=FONT_TTF,sz=FONT_SZ):
    S=8; f=_f.setdefault((ttf,sz),ImageFont.truetype(os.path.join(ROOT,ttf),sz*S))
    adv=f.getlength('가'); cw=int(adv)
    im=Image.new('L',(cw,H*S),0); d=ImageDraw.Draw(im)
    asc,desc=f.getmetrics(); bb=f.getbbox('뷁',anchor='ls'); base=(H*S-(bb[3]-bb[1]))//2-bb[1]
    d.text((0,base),ch,font=f,fill=255,anchor='ls')
    im=im.resize(((W-1)*S,H*S),Image.LANCZOS).resize((W-1,H),Image.BOX)
    a=np.zeros((H,W),np.float32); a[:,:W-1]=np.asarray(im,np.float32)/255  # 오른쪽 1픽셀 여백
    return np.clip(np.rint(np.clip(a*1.15,0,1)*15),0,15).astype(np.uint8)
def removable(c): return 0x3041<=c<=0x30fa or 0x3400<=c<=0x9fff or c in(0x3005,0x3013)
def table(elf): return [struct.unpack_from('<HH',elf,TAB+4*i) for i in range(NBIG)]
def build(raw,elf,hangul):
    gl,hdr=load_font(raw); tab=table(elf)
    kanji=[x for x in tab if removable(x[0]) and x[0]>=0x3400 or x[0] in(0x3005,0x3013)]
    kana=[x for x in tab if 0x3041<=x[0]<=0x30fa]; keep=[x for x in tab if not removable(x[0])]
    free=kanji+kana[::-1]; assert len(hangul)<=len(free),(len(hangul),len(free))
    used=free[:len(hangul)]; nt=keep+free[len(hangul):]
    for ch,(c,k) in zip(hangul,used):
        g=gl[k]; assert struct.unpack_from('<HH',g,0x24)==(W,H)
        p=render(ch).ravel(); d=(p[0::2]|(p[1::2]<<4)).tobytes()
        gl[k]=g[:0x40]+d+g[0x40+len(d):]; nt.append((ord(ch),k))
    nt.sort()
    for i,(c,k) in enumerate(nt): struct.pack_into('<HH',elf,TAB+4*i,c,k)
    n=len(gl); offs=struct.unpack_from(f'<{n}I',raw,8); out=bytearray(raw)
    for o,g in zip(offs,gl): out[o:o+len(g)]=g
    assert len(out)==len(raw); return bytes(out)
