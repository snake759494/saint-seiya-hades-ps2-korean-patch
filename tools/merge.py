"""조각 번역(trans/ko/p*.txt)+전작 TM(tm.tsv) → 완성 번역 dict{원문:번역}, 검증"""
import sys,os,re,glob,struct;sys.path.insert(0,os.path.dirname(__file__))
import pieces,textio
from pieces import split,norm,JP,NL
SKIPN=set(range(2183,2216))  # 개발용 글자표
def load():
    ko={}
    for f in sorted(glob.glob('trans/ko/p*.txt')):
        for l in open(f,encoding='utf-8'):
            l=l.rstrip('\n')
            if l.strip(): k,t=re.split(r'[\t ]',l,maxsplit=1); ko[int(k)]=t
    src={}
    for l in open('trans/pieces.tsv',encoding='utf-8'): k,f,t=l.rstrip('\n').split('\t'); src[t]=int(k)
    tm={}
    for l in open('trans/ko/tm.tsv',encoding='utf-8'): k,t=l.rstrip('\n').split('\t',1); tm[int(k)]=t
    out={};miss=[];bad=[]
    FW=str.maketrans({':':'：','+':'＋','·':'・','~':'～','㎏':'kg','㎝':'cm','＊':'*','→':'-'})
    for k,f,t in pieces.rows():
        if k in tm: r=tm[k]
        else:
            a=split(t)
            for i in range(0,len(a),2):
                p=a[i]
                if not JP.search(p): continue
                n=norm(p); s=n.strip('　 '); q=src.get(s)
                if q not in ko: 
                    if q not in SKIPN: miss.append((k,q,s))
                    continue
                y=ko[q]
                if y.count('/')!=s.count('/') and '기타' not in y and '작곡/어' not in y: bad.append((q,'줄수',s,y))
                a[i]=p[:len(p)-len(p.lstrip('　 '))]+y.replace('/',NL)+p[len(p.rstrip('　 ')):]  # 루비 안의 정렬용 공백은 빼고 원문 자체 공백만 유지
            r=''.join(a)
        if textio.ctrl(r)!=textio.ctrl(t): bad.append((k,'제어',t,r))
        if JP.search(re.sub(r'<[^>]*>','',r)): bad.append((k,'일본어',r[:60]))
        out[t]=''.join(x if x.startswith('<') else x.translate(FW) for x in re.split(r'(<[^>]*>)',r))
    for pre in ('','This message is not use.\\n','not use\\n','□□□\\n'):
        out[pre+'□□□□□□□□□□□□\\n□□□□□□□□<E>']='지금까지의 게임 내용을\\n세이브하시겠습니까？<E>'
        out[pre+'□□□□□□□□□□□□□□□□□□g<E>']='정말로 세이브하지 않아도 되겠습니까？<E>'
    return out,miss,bad
if __name__=='__main__':
    o,m,b=load(); print(len(o),'miss',len(m),'bad',len(b))
    for x in m[:20]+b[:40]: print(x)
    ch={c for v in o.values() for c in re.sub(r'<[^>]*>','',v)}
    print('한글',sum('가'<=c<='힣' for c in ch)); print(''.join(sorted(c for c in ch if not '가'<=c<='힣')))
