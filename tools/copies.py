"""같은 그림의 사본이 하나라도 원본(일본어)으로 남았는지 검사: python tools/copies.py"""
import sys,os,pickle;sys.path.insert(0,os.path.dirname(__file__))
import images,imgedit as ie
from dumpall import Pack
P=Pack();m={};images.apply(m,P); D=pickle.load(open('work/img.pkl','rb')); bad=0;n=0;C={}
for k,(w,h,l) in D.items():
    r=[]
    for i,nm,q,j in l:
        if i in m:
            a=ie.get(P.get(i),q) if q else P.get(i); b=ie.get(m[i],q) if q else m[i]; r.append(a!=b)
        else: r.append(False)
    if any(r):
        n+=1
        if not all(r): bad+=1; print('남음',[(x[1],x[2]) for x,y in zip(l,r) if not y])
print('바뀐 그림',n,'종, 사본이 남은 것',bad)
