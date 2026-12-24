"""한글판 빌드: python tools/build.py [--noiso]"""
import sys,os,re,struct;sys.path.insert(0,os.path.dirname(__file__))
import fjf,textio,font,isobuild,merge
from dumpall import Pack
jp=re.compile(r'[\u3041-\u30ff\u4e00-\u9fff]')
def fix_tail(j,k):
    m=re.search(r'(<E>)([^<]*)$',j)
    if m and m.group(2) and not k.endswith(m.group(2)): k=k+m.group(2)
    return k
def rebuild(b,tr,stat,nm=''):
    if b[:4]==b'FJF\0':
        try: p=fjf.fjf_parse(b)
        except Exception: return b
        if not p['n'] or p['offs'][0]<8 or any(o>len(b) for o in p['offs']): return b
        items=[rebuild(it,tr,stat,nm) if 0<len(it)<len(b) else it for it in p['items']]
        if items==p['items']: return b
        if p['n']==7 and p['hdr'][:14]==struct.pack('<7H',0,1,2,3,4,5,6) and fjf.is_textA(p['items'][0]):
            items=[items[0]]*7
        return fjf.fjf_build(p,items)
    if fjf.is_textA(b):
        segs,tail=fjf.textA_parse(b); ch=False; out=[]
        for sg in segs:
            t=textio.seg2t(sg)
            if t in tr and tr[t]!=t: out.append(textio.t2seg(fix_tail(t,tr[t]))); ch=True; stat['ok']+=1
            else:
                if jp.search(t): stat.setdefault('miss',{}).setdefault(nm,[]).append(t)
                out.append(sg)
        return fjf.textA_build(out,tail) if ch else b
    return b
SKIP=re.compile(r'\.(tpl|tm2|gmi|adx|jnt|gli|glc|gsb|raw|gci)$',re.I)
def main():
    P=Pack(); tr,_,_=merge.load(); stat={'ok':0}; mods={}
    for i,v in P.idx.items():
        if SKIP.search(v[0]) or i==1535: continue
        b=P.get(i); nb=rebuild(b,tr,stat,v[0])
        if nb!=b: mods[i]=nb
    chars=set('예아니요')
    for t in tr.values(): chars|={c for c in re.sub(r'<[^>]*>','',t) if '가'<=c<='힣'}
    elf=bytearray(open('work/SLPS_257.44','rb').read())
    mods[1535]=font.build(P.get(1535),elf,sorted(chars))
    for o,a,b in ((0x3af986,'□□','예　'),(0x3af98e,'□□□','아니요')):
        a=a.encode('utf-16le'); assert elf[o:o+len(a)]==a; elf[o:o+len(a)]=b.encode('utf-16le')
    try: import images
    except ImportError as x: print('images 없음',x)
    else:
        if hasattr(images,'NEW'): images.apply(mods,P)
    print('text',stat['ok'],'miss',{k:len(v) for k,v in stat.get('miss',{}).items()},'한글',len(chars),'mods',len(mods))
    if '--noiso' in sys.argv: print(isobuild.pack(mods,P)[1])
    else: isobuild.build(mods,bytes(elf),P)
if __name__=='__main__': main()
