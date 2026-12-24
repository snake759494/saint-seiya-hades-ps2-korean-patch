"""자동 진행: 전투는 즉승, 그 밖에는 키를 눌러 넘기며 달라진 화면만 모음.  python tools/auto.py 접두 초 [키] [간격]"""
import sys,os,time,struct;sys.path.insert(0,os.path.dirname(__file__))
import emu,pine,cheathp,numpy as np
from PIL import Image
def go(pre,sec,k='o',gap=1.2,lose=False):
    p=pine.P(); t=time.time(); T=[];S=[];D=[];Q=[None]
    F=lambda a: struct.unpack('<f',struct.pack('<I',cheathp.r32(p,a)))[0]
    def cap():
        g=emu.game(); b=g.crop((40,370,784,600)).resize((420,130)); q=np.asarray(b.convert('L')).astype(int)>170
        if .004<q.mean()<.12 and (Q[0] is None or (q^Q[0]).mean()>.006): Q[0]=q; D.append(b)
        s=np.asarray(g.resize((52,39)).convert('L')).astype(int)
        if s.mean()<4 or any((abs(s-l)>24).mean()<.12 for l in S): return
        S.append(s); T.append(g.resize((480,360)))
    fight=0
    while time.time()-t<sec:
        a=F(0x7ff1dc); time.sleep(.35); b=F(0x7ff1dc)
        P=cheathp.players(p)
        if '∞' not in sys.argv and 0<a-b<3 and a<1000 and all(0x640000<x<0x1ffffff for x in P):
            if F(P[1]+0x87b0)>0:
                if lose: p.write(P[0]+0x87b0,struct.pack('<f',.3)); time.sleep(.5); continue
                cheathp.main_q(p,P)
                emu.key('right',.2,0); emu.key('sq',.06,.05); emu.key('sq',.06,.05); emu.key('tri',.06,.1); emu.key('left',.1,0)
            fight+=1
            if fight%12==1: cap()
            continue
        if '∞' in sys.argv and all(0x640000<x<0x1ffffff for x in P) and 0<F(P[1]+0x87b0)<=100 and 0<F(P[0]+0x87b0)<=100:
            cheathp.main_q(p,P); emu.key('right',.2,0); emu.key('sq',.06,.05); emu.key('sq',.06,.05); emu.key('tri',.06,.1); emu.key('o',.05,.2)
            fight+=1
            if fight%6==1: cap()
            continue
        fight=0; cap()
        if k!='w':
            if __import__('random').random()<.3: emu.key('up',.05,.35)
            emu.key('start' if __import__('random').random()<float(os.environ.get('SKIP','0')) else k,.05,0)
        time.sleep(gap); cap()
    n=0
    for q in range(0,len(T),16):
        U=T[q:q+16]; c=Image.new('RGB',(1920,360*-(-len(U)//4)))
        for i,x in enumerate(U): c.paste(x,(i%4*480,i//4*360))
        c.save(f'{pre}{n}.jpg'); n+=1
    for j in range(0,len(D),56):
        U=D[j:j+56]; c=Image.new('RGB',(1680,130*-(-len(U)//4)))
        for i,x in enumerate(U): c.paste(x,(i%4*420,i//4*130))
        c.save(f'{pre}t{j//56}.jpg')
    print(len(D),'대사',len(T),'장',n,'묶음')
if __name__=='__main__':
    v=sys.argv; go(v[1],float(v[2]),v[3] if len(v)>3 else 'o',float(v[4]) if len(v)>4 else 1.2,'lose' in v)
