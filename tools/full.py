"""모든 스토리 스크립트(본편·선택지 분기·보너스)를 재생하며 대사 번호별 화면을 기록: python tools/full.py 폴더 대사.pkl [초] [이름 일부,...]
스토리 표의 3번 칸에 스크립트 번호를 차례로 써 넣어 전투 없이 이어 재생. 대사 창 객체의 '현재 대사' 포인터를 읽으므로 나온 대사를 빠짐없이 대조 가능.
잠긴 선택지(????)는 열렸을 때 문구로 바꿔 표시. 본편 이벤트 재생 중에 실행. 이어서 하기 가능(done.json)."""
import sys,os,time,struct,pickle,json,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
import emu,ram
D,KP=sys.argv[1:3]; SEC=float(sys.argv[3]) if len(sys.argv)>3 else 1e9; ONLY=sys.argv[4].split(',') if len(sys.argv)>4 else None
K=pickle.load(open(KP,'rb')); r=ram.M(); T0=time.time(); A=0x7fe680; POS=A+0x84; N=3; TAB=0x417250+8*N+2
idx=pickle.load(open('work/raw.idx','rb'))
L=[(v[0][6:-7],k+1) for k,v in sorted(idx.items()) if v[0].startswith('story_') and v[0].endswith('_jp.gsb')]
L.sort(key=lambda x:x[0]); BR={}
for nm,num in L:
    if nm.count('_'): BR.setdefault(nm[:4],[]).append(num)
J=D+'/log.json'; C=json.load(open(J)) if os.path.exists(J) else {}
DN=D+'/done.json'; done=json.load(open(DN)) if os.path.exists(DN) else []
Q=[x for x in L if x[0] not in done and (not ONLY or any(o in x[0] for o in ONLY))]
def log(*a): print(round(time.time()-T0),*a,flush=True)
def w16(a,v): r.write(a,struct.pack('<H',v))
def words(): return np.frombuffer(r.read(0x540000,0x1ac0000),'<u4')
KEY={}   # 대사 앞부분(끝까지) → 번호, 파일별
def table(nm):
    f=f'story_{nm[:4]}_jp.bin' if nm[:4].isdigit() or nm[0]=='0' else nm+'_jp.bin'
    return f,(K[f][1] if f in K else [])
def at(a,seg):
    """메모리 a의 문자열이 이 파일의 몇 번 대사인가(같은 문구면 첫 번호)"""
    b=r.read(a,600); e=b.find(b'\0\0\xff\0')
    while e>0 and e%2: e=b.find(b'\0\0\xff\0',e+1)
    return seg.get(b[:e+4]) if e>=0 else None
def finder(seg):
    """현재 대사를 가리키는 창 객체를 찾음"""
    w=words(); 
    for x in np.nonzero(w[4:]==0x4d0060)[0]:
        a=int(w[x])&0x1ffffff
        if 0x640000<a<0x1fff000 and at(a,seg) is not None: return 0x540000+4*int(x)
def choice(nm,texts):
    """선택지 준비 상태면 (활성 칸, [(고칠 칸,새 주소)], 문구 번호)"""
    br=BR.get(nm[:4])
    if not br or len(br)<2 or '_' in nm: return
    w=words(); mem=w.tobytes()
    for x in np.nonzero((w[:-2]==br[0])&(w[2:]==br[1]))[0]:
        t=[int(w[x-1+2*j]) for j in range(len(br))]
        if any(i>=len(texts) for i in t): continue
        k=-1; blob=b''.join(texts[t[0]:t[-1]+1])
        while 1:
            k=mem.find(blob,k+1)
            if k<0: break
            ad={}; a=0x540000+k
            for i in range(t[0],t[-1]+2): ad[i]=a; a+=len(texts[i]) if i<len(texts) else 0
            fix=[(0x540000+4*int(z),ad[i]) for i in t for z in np.nonzero(w==ad[i+1])[0] if i+1<len(texts) and '？' in K[table(nm)[0]][2][i+1]]
            y=np.nonzero(w==ad[t[0]])[0]
            for z in y:
                z=0x540000+4*int(z)
                for q in np.nonzero(w==z)[0]:
                    q=0x540000+4*int(q)-0x5c
                    if r.u32(q)>>16==1: return q,fix,t
def settle(W,v,lim=2.2):
    q0=g0=None; t=time.time()
    while 1:
        g=emu.game()
        if g0 is not None and (r.u32(W)!=v or r.u32(A)&0xffff!=0x601): return g0,float(q0.mean())
        q=np.asarray(g.crop((40,370,784,600)).convert('L'))>170
        if q0 is not None and q.mean()>.002 and (q^q0).mean()<.003 or time.time()-t>lim: return g,float(q.mean())
        q0=q; g0=g; time.sleep(.1)
def save(): json.dump(C,open(J,'w')); json.dump(done,open(DN,'w'))
def play(nm,num):
    """이미 이 스크립트가 불리도록 해 둔 상태에서, 끝나서 위치가 바뀔 때까지 재생"""
    f,texts=table(nm); seg={}
    for i,x in enumerate(texts): seg.setdefault(x,i)
    W=ch=None; shown=None; t0=act=time.time(); chk=0; got=set(); cs=0; i=None; lo=0
    while time.time()-T0<SEC:
        if r.u32(POS)==N and time.time()-t0>1.5: return got
        if r.u32(A)&0xffff==0x601 and seg:
            v=r.u32(W) if W else 0
            i=at(v&0x1ffffff,seg) if 0x640000<v&0x1ffffff<0x1fff000 else None
            if i is None and time.time()-chk>.35: chk=time.time(); W=finder(seg)
            if ch is None and cs<10 and time.time()-t0>1.5+cs*2:
                cs+=1; ch=choice(nm,texts)
                if ch:
                    for c,n in ch[1]: r.w32(c,n)
            if ch and r.u32(ch[0])&0xffff==3:
                time.sleep(.9); emu.game().save(f'{D}/{nm}_선택.png'); ti=ch[2]; C.setdefault(f,{}).update({str(j):[nm+'선택',1] for j in ti}); got|=set(ti); log('선택지',nm,ti,len(ch[1])); ch=None; cs=99
            if i is not None and (i,v)!=shown:
                g,m=settle(W,v); shown=(i,v); p=f'{D}/{nm[:4]}_{i:03d}.jpg'; got.add(i); act=time.time()
                if m>.002 or not os.path.exists(p): g.save(p,quality=88); C.setdefault(f,{})[str(i)]=[nm,round(m,4)]
        if i is not None or time.time()-max(act,lo)>7: lo=time.time(); emu.key('o',.1,.12)
        else: time.sleep(.05)
        if time.time()-act>60: act=time.time(); emu.game().save(f'{D}/멈춤_{nm}_{int(act-T0)}.png'); log('60초 무대사',nm,hex(r.u32(A)),r.u32(POS))
    return None
if not Q: print('남은 것 없음'); sys.exit()
w16(TAB,Q[0][1]); r.w32(POS,N-1); t=time.time()
while r.u32(POS)!=N and time.time()-t<60: emu.key('start',.4,.5); emu.key('o',.1,.3)
for j,(nm,num) in enumerate(Q):
    t=time.time()
    while r.u32(A)&0xffff!=0x601 or r.u32(POS)!=N:
        time.sleep(.2)
        if time.time()-t>40: log('진입 지연',nm,hex(r.u32(A)),r.u32(POS)); break
    if j+1<len(Q): w16(TAB,Q[j+1][1])
    r.w32(POS,N-1); t=time.time(); got=play(nm,num)
    if got is None: log('시간 끝',nm); break
    done.append(nm); save(); log(nm,num,'대사',len(got),round(time.time()-t),'초')
save(); w16(TAB,2791); log('마침',len(done),'/',len(L))
