"""줄 폭 검사: 번역 줄이 원문 최장 줄(같은 문자열)보다 넓으면 표시"""
import sys,struct,re;sys.path.insert(0,'tools')
import font,merge,pieces;from dumpall import Pack
P=Pack();gl,_=font.load_font(P.get('font.bin'));e=open('work/SLPS_257.44','rb').read()
W={chr(c):struct.unpack_from('<H',gl[k],0x24)[0] for c,k in font.table(e)}
def w(l):
    l=re.sub(r'\[([^|\]\\]*)[|\\][^\]]*\]',r'\1',l); n=len(re.findall('<c8:',l)); return sum(W.get(c,16) for c in re.sub(r'<[^>]*>','',l))+n*16
sp=lambda t:re.split(r'\\n|<P>|<W>|<E>',t)
if __name__=='__main__':
    o,_,_=merge.load(); lim=int(sys.argv[1]) if len(sys.argv)>1 else 12; import collections; fm=collections.defaultdict(int); c=0
    R=list(pieces.rows())
    for k,f,t in R: fm[re.sub(r'\d+','#',f)]=max(fm[re.sub(r'\d+','#',f)],max(map(w,sp(t))))
    print(dict(fm))
    for k,f,t in R:
        m=max(map(w,sp(t))); fam=fm[re.sub(r'\d+','#',f)]
        for x in sp(o[t]):
            if w(x)>m+lim: c+=1; print(k,f,m,w(x),x)
    print(c)
