"""한글판 ISO 생성. mods: {afs번호: 압축 전 바이트}, elf: 새 ELF.
모든 항목은 원래 자리·원래 섹터 수를 유지(파일 이동 없음). 결과 ISO가 있으면 바뀐 부분만 다시 쓴다."""
import os,sys,struct,shutil,json,hashlib,pickle;sys.path.insert(0,os.path.dirname(__file__))
from afs import ISO,AFS_LBA,entries
import lznb
OUT='Saint Seiya - Meiou Hades Juunikyuu-hen (Korean).iso'
STATE='work/iso_state.json'; CACHE='work/cmps.cache'
def fit(raw,olen):
    if len(raw)<olen:
        pl=len(raw); raw=bytearray(raw)+bytes(olen-pl)
        if raw[:4]==b'FJF\0':
            n=struct.unpack_from('<H',raw,4)[0]; h0=8+4*n
            if h0+4<=len(raw) and struct.unpack_from('<I',raw,h0)[0]==pl: struct.pack_into('<I',raw,h0,olen)
    return bytes(raw)
def pack(mods,P):
    cache=pickle.load(open(CACHE,'rb')) if os.path.exists(CACHE) else {}
    new={}; out={}; over=[]
    for i,raw in sorted(mods.items()):
        nm,_,olen,csz,c=P.idx[i]; raw=fit(raw,olen); h=hashlib.sha1(raw).hexdigest()
        if c:
            d=cache.get(h)
            if d is None:
                d=lznb.enc(raw)
                assert lznb.dec(d)==raw,nm
            new[h]=d
        else: d=raw
        if len(d)<csz: d+=bytes(csz-len(d))
        if (len(d)+2047)//2048>(csz+2047)//2048: over.append((i,nm,len(d),(csz+2047)//2048*2048,len(raw),olen))
        out[i]=d
    pickle.dump(new,open(CACHE,'wb'))
    return out,over
def build(mods,elf,P):
    data,over=pack(mods,P)
    for x in over: print('섹터 초과',x)
    assert not over
    src=open(ISO,'rb',buffering=0); e,nm,_=entries(open(ISO,'rb'))
    if not os.path.exists(OUT) or os.path.getsize(OUT)!=os.path.getsize(ISO) or not os.path.exists(STATE):
        print('원본 복사'); shutil.copyfile(ISO,OUT); st={}
    else: st=json.load(open(STATE))
    n=0
    with open(OUT,'r+b') as o:
        for k in [k for k in st if k.isdigit() and int(k) not in data]:
            i=int(k); a,s=e[i]; src.seek(AFS_LBA*2048+a); d=src.read((s+2047)//2048*2048)
            o.seek(AFS_LBA*2048+a); o.write(d); o.seek(AFS_LBA*2048+8+8*i+4); o.write(struct.pack('<I',s)); del st[k]; n+=1
        for i,d in sorted(data.items()):
            h=hashlib.sha1(d).hexdigest()
            if st.get(str(i))==h: continue
            a,s=e[i]; o.seek(AFS_LBA*2048+a); o.write(d+bytes(-len(d)%2048))
            o.seek(AFS_LBA*2048+8+8*i+4); o.write(struct.pack('<I',len(d))); st[str(i)]=h; n+=1
        o.seek(306*2048); o.write(elf)
        mv='work/mv/ko/GX_JP.SFD'   # 오프닝(같은 크기)
        if os.path.exists(mv):
            d=open(mv,'rb').read(); h=hashlib.sha1(d).hexdigest(); assert len(d)==75683840
            if st.get('mv')!=h: o.seek(1867880*2048); o.write(d); st['mv']=h; print('동영상')
    json.dump(st,open(STATE,'w')); print('built',OUT,'쓴 항목',n)
