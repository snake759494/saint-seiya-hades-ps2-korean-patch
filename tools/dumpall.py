"""일본판이 쓰는 AFS 항목을 압축 해제해 work/raw.pack(파일 하나)에 저장. 외장 HDD라 순차 읽기만 한다."""
import sys,os,re,struct,pickle;sys.path.insert(0,os.path.dirname(__file__))
from afs import *; import lznb
SK=re.compile(r'\.(adx|gai|mpl|bsb|jnt|gli|glc)$|_(uk|sp|it|fr|us|du)\.|^SE_|_rec_|^\d+_\d+(_\d+)?\.bin$|^\d+_(smash_[abc]|resident)\.bin$',re.I)
def main():
    f=open(ISO,'rb',buffering=0); e,nm,_=entries(f); idx={}; pos=0
    L=sorted((e[i][0],e[i][1],i,nm[i]) for i in range(len(e)) if not SK.search(nm[i]))
    print(len(L),sum(x[1] for x in L)/1e6,'MB')
    # 인접 항목(빈틈 1MB 이하)은 묶어 읽음
    grp=[];
    for x in L:
        if grp and x[0]-(grp[-1][-1][0]+grp[-1][-1][1])<1<<20 and x[0]-grp[-1][0][0]<48<<20: grp[-1].append(x)
        else: grp.append([x])
    print('groups',len(grp))
    with open('work/raw.pack','wb') as out:
        for g in grp:
            a=g[0][0]; n=g[-1][0]+g[-1][1]-a; f.seek(AFS_LBA*2048+a); buf=f.read(n)
            for o,s,i,n in g:
                b=buf[o-a:o-a+s]; c=b[:4]==b'CMPS'
                if c: b=lznb.dec(b)
                out.write(b); idx[i]=(n,pos,len(b),s,c); pos+=len(b)
    pickle.dump(idx,open('work/raw.idx','wb')); print(pos/1e6,'MB raw')
    f.seek(306*2048); open('work/SLPS_257.44','wb').write(f.read(4223280))
class Pack:
    def __init__(s):
        s.idx=pickle.load(open('work/raw.idx','rb')); s.f=open('work/raw.pack','rb'); s.name={v[0]:k for k,v in s.idx.items()}
    def get(s,k):
        if isinstance(k,str): k=s.name[k]
        v=s.idx[k]; s.f.seek(v[1]); return s.f.read(v[2])
if __name__=='__main__': main()
