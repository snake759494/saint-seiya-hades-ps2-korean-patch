"""완성 ISO 검사: 기록된 해시와 대조 + 모든 텍스트 블록의 대사 수·제어 태그를 원본과 대조"""
import sys,os,json,hashlib,struct,re;sys.path.insert(0,os.path.dirname(__file__))
import fjf,textio,lznb
from afs import ISO,AFS_LBA,entries
from dumpall import Pack
from isobuild import OUT
def texts(b,path=''):
    if b[:4]==b'FJF\0':
        try: p=fjf.fjf_parse(b)
        except Exception: return
        if not p['n'] or p['offs'][0]<8 or any(o>len(b) for o in p['offs']): return
        for i,it in enumerate(p['items']):
            if 0<len(it)<len(b): yield from texts(it,f'{path}/{i}')
    elif fjf.is_textA(b): yield path,[textio.seg2t(s) for s in fjf.textA_parse(b)[0]]
tags=lambda t: sorted(re.findall(r'<[^>]*>',t))
if __name__=='__main__':
    st=json.load(open('work/iso_state.json')); P=Pack(); e,_,_=entries(open(ISO,'rb')); f=open(OUT,'rb',buffering=0); bad=0; nt=0; diff=[]
    f.seek(AFS_LBA*2048+8); T=f.read(8*len(e))
    for k in sorted((int(x) for x in st if x.isdigit()),key=lambda i:e[i][0]):
        off,size=struct.unpack_from('<II',T,8*k); f.seek(AFS_LBA*2048+e[k][0]); d=f.read((size+2047)//2048*2048)[:size]
        if hashlib.sha1(d).hexdigest()!=st[str(k)] or off!=e[k][0]: bad+=1; print('손상',k,P.idx[k][0]); continue
        a=dict(texts(P.get(k))); b=dict(texts(lznb.dec(d) if d[:4]==b'CMPS' else d))
        if set(a)!=set(b): diff.append((P.idx[k][0],'블록 수',len(a),len(b)))
        for x in set(a)&set(b):
            if len(a[x])!=len(b[x]): diff.append((P.idx[k][0],x,'대사 수'))
            for n,(s,t) in enumerate(zip(a[x],b[x])):
                nt+=1
                if tags(s)!=tags(t): diff.append((P.idx[k][0],x,n,s,t))
    if 'mv' in st:
        f.seek(1867880*2048); h=hashlib.sha1(f.read(75683840)).hexdigest(); print('동영상',h==st['mv'])
    print('항목',len(st),'손상',bad,'대사',nt,'태그 차이',len(diff))
    for x in diff[:40]: print(x)
