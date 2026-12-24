"""모든 TIM 그림을 목록화: 중복(해시) 제거 → work/img.pkl {해시:(w,h,[(afs,이름,경로,pi)...])}, 접촉 시트"""
import sys,os,hashlib,pickle,re;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from dumpall import Pack
from sheet import walk
import tim,ftim
def main():
    P=Pack(); D={}
    for i,v in sorted(P.idx.items()):
        if i==1535 or v[0].endswith('.gmi') : continue
        b=P.get(i)
        def cb(path,t):
            try: hs=tim.pics(t)
            except Exception: return
            for j,h in enumerate(hs):
                if h['w']<24 or h['h']<10 or h['w']>1024: continue
                try: a=ftim.decode(t,h)
                except Exception as x: print('x',v[0],path,x); continue
                k=hashlib.md5(a.tobytes()+bytes(str(a.shape),'ascii')).hexdigest()
                D.setdefault(k,[a.shape[1],a.shape[0],[]])[2].append((i,v[0],tuple(path),j))
        walk(b,[],cb)
    pickle.dump(D,open('work/img.pkl','wb')); print(len(D),sum(len(v[2]) for v in D.values()))
if __name__=='__main__': main()
