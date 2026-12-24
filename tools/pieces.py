"""문장을 제어코드 기준 조각으로 나눠 고유 조각만 번역한다.
trans/pieces.tsv : 번호<TAB>파일<TAB>원문조각(루비 정리, 줄바꿈=/)
trans/ko/p*.txt  : 번호<TAB>번역"""
import re,glob,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from textio import TOK,NL
JP=re.compile(r'[\u3041-\u30fa\u4e00-\u9fff]')
CUT=re.compile(r'(<E>|<W>|<P>|<B>|<0>|<3:[^>]*>|<c9:[^>]*>|<#[^>]*>|<19:[^>]*>|<13:[^>]*>|<14:[^>]*>)')
def split(t): return CUT.split(t)
def ruby(m):
    b,r=re.split(r'[|\\]',m.group()[1:-1]); return b if re.fullmatch('[ぁ-んー]+',r) else r
def norm(p): return re.sub(r'\[[^\]|\\]*[|\\][^\]]*\]',ruby,p).replace(NL,'/')
def rows(fn='trans/ja.tsv'):
    for l in open(fn,encoding='utf-8'):
        x=l.rstrip('\n').split('\t'); yield int(x[0]),x[1],x[4]
OLD='../세인트세이야_성역12궁편/trans'
def main():
    ja={}
    for f in('ja.tsv','ja2.tsv'):
        for k,_,t in rows(f'{OLD}/{f}'): ja[k]=t
    tm={}
    for f in sorted(glob.glob(OLD+'/ko/*.tsv')):
        for l in open(f,encoding='utf-8'):
            if not l.strip() or l[0]=='#': continue
            k,t=l.rstrip('\n').split('\t',1); a=split(ja[int(k)]);b=split(t)
            if len(a)==len(b) and a[1::2]==b[1::2]:
                for x,y in zip(a[::2],b[::2]):
                    if JP.search(x): tm.setdefault(norm(x).strip('　 '),y.strip('　 ').replace(NL,'/'))
    tmfull={int(l.split('\t')[0]) for l in open('trans/ko/tm.tsv',encoding='utf-8')}
    seen={};out=[];hit=[]
    for k,f,t in rows():
        if k in tmfull: continue
        for p in split(t)[::2]:
            if not JP.search(p): continue
            n=norm(p).strip('　 ')
            if n in seen: continue
            seen[n]=len(out)
            out.append((len(out),f,n))
            if n in tm: hit.append((seen[n],tm[n]))
    open('trans/pieces.tsv','w',encoding='utf-8',newline='\n').writelines('%d\t%s\t%s\n'%x for x in out)
    open('trans/ko/p00_tm.txt','w',encoding='utf-8',newline='\n').writelines('%d\t%s\n'%x for x in hit)
    h={a for a,_ in hit}
    print(len(out),sum(len(x[2]) for x in out),'tm',len(hit),'남음',sum(len(x[2]) for x in out if x[0] not in h))
if __name__=='__main__': main()
