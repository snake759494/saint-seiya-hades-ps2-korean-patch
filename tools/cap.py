"""스토리 스크립트를 재생하며 자막 자리의 글자가 바뀔 때마다 화면 저장(대사 창 객체를 못 찾는 나레이션·회상용): python tools/cap.py 폴더 초 이름[,이름...]
본편 이벤트 재생 중에 실행. 글자가 다 나온 것을 저장한 뒤에만 ○를 누름."""
import sys,os,time,struct,pickle,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
import emu,ram
D=sys.argv[1]; SEC=float(sys.argv[2]); Q=sys.argv[3].split(','); os.makedirs(D,exist_ok=True)
r=ram.M(); T0=time.time(); A=0x7fe680; POS=A+0x84; N=3; TAB=0x417250+8*N+2
num={v[0][6:-7]:k+1 for k,v in pickle.load(open('work/raw.idx','rb')).items() if v[0].startswith('story_') and v[0].endswith('_jp.gsb')}
def log(*a): print(round(time.time()-T0),*a,flush=True)
def w16(a,v): r.write(a,struct.pack('<H',v))
def mask(g):
    q=np.asarray(g.crop((30,380,794,612)).convert('RGB')).astype(int); return (q.min(2)>185)
w16(TAB,num[Q[0]]); r.w32(POS,N-1); t=time.time()
while r.u32(POS)!=N and time.time()-t<60: emu.key('start',.4,.5); emu.key('o',.1,.3)
for j,nm in enumerate(Q):
    t=time.time()
    while (r.u32(A)&0xffff!=0x601 or r.u32(POS)!=N) and time.time()-t<40: time.sleep(.2)
    if j+1<len(Q): w16(TAB,num[Q[j+1]])
    r.w32(POS,N-1); t0=time.time(); last=p=None; n=0; lo=time.time()
    while time.time()-T0<SEC:
        if r.u32(POS)==N and time.time()-t0>1.5: break
        g=emu.game(); q=mask(g); s=q.sum()
        new=last is None or (q^last).sum()>.25*max(s,last.sum(),1)
        if 250<s<30000 and new and p is not None and (q^p).sum()<.04*s:
            g.save(f'{D}/{nm}_{n:03d}.jpg',quality=88); n+=1; last=q; emu.key('o',.08,.02); lo=time.time()
        elif time.time()-lo>4: emu.key('o',.08,.02); lo=time.time()
        p=q; time.sleep(.09)
    else: log('시간 끝',nm,n); break
    log(nm,'화면',n,round(time.time()-t0),'초')
w16(TAB,2791)
