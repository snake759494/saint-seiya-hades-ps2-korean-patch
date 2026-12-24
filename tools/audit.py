"""완성 ISO의 그림 전수 검사: 바뀐 그림은 원본과 글자 상자를 재어 비교, 안 바뀐 그림은 전부 접촉 시트로. python tools/audit.py 출력폴더"""
import sys,os,struct,hashlib,pickle,json,re;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw
from afs import ISO,AFS_LBA,entries
from dumpall import Pack
from isobuild import OUT
import lznb,tim,ftim,imgedit as ie
def main(out):
    P=Pack(); D=pickle.load(open('work/img.pkl','rb')); st=json.load(open('work/iso_state.json')); e,_,_=entries(open(ISO,'rb')); f=open(OUT,'rb',buffering=0)
    f.seek(AFS_LBA*2048+8); T=f.read(8*len(e)); new={}
    for k in sorted((int(x) for x in st if x.isdigit()),key=lambda i:e[i][0]):
        o,s=struct.unpack_from('<II',T,8*k); f.seek(AFS_LBA*2048+o); d=f.read(s); new[k]=lznb.dec(d) if d[:4]==b'CMPS' else d
    ch=[];same=[]; miss=[]
    for h,(w,hh,l) in D.items():
        diff=0; pair=None
        for i,nm,p,j in l:
            if i in new:
                a=ie.get(P.get(i),p); b=ie.get(new[i],p)
                if a!=b: diff+=1; pair=(a,b,j,nm,p)
        if diff: 
            ch.append((nm,p,pair,diff,len(l)))
            if diff!=len(l): miss.append((l[0][1],p,diff,len(l)))
        else: same.append((l[0][1],l[0],w,hh))
    print('그림',len(D),'바뀜',len(ch),'안 바뀜',len(same),'일부 사본만 바뀜',miss)
    pickle.dump((ch,same),open(out+'/audit.pkl','wb'))
    import collections; c=collections.Counter(re.sub(r'\d+','#',x[0]) for x in same); print(c.most_common(70))
main(sys.argv[1])
