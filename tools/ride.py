"""스토리 이벤트만 연속 재생하며 화면 수집: python tools/ride.py 접두 초 [끝위치]
스토리 관리 객체의 위치(+0x84)를 읽어 전투(2)·저장(4)은 건너뜀. 치트 연타를 하지 않으므로 대사가 멈추지 않음."""
import sys,os,time,struct;sys.path.insert(0,os.path.dirname(__file__))
import emu,pine,story,numpy as np
from PIL import Image,ImageDraw
def go(pre,sec,end=99):
    p=pine.P(); o=story.obj(p); a,tab,_,_=o; r=lambda x: struct.unpack('<I',p.read(x,8)[:4])[0]
    ty=lambda n: p.read(tab+8*n,8)[0]
    t=time.time(); D=[];T=[];Q=None;L=[];same=0
    while time.time()-t<sec:
        n=r(a+0x84); st=r(a)&0xffff
        if n>=end: break
        m=n
        while ty(m+1) in(2,4): m+=1
        if m!=n and st==0x601: p.write(a+0x84,struct.pack('<I',m))
        g=emu.game(); b=g.crop((40,370,784,600)).resize((420,130)); q=np.asarray(b.convert('L')).astype(int)>170; tq=.003<q.mean()<.14
        if tq and (Q is None or (q^Q).mean()>.004): Q=q; ImageDraw.Draw(b).text((2,2),str(n),fill=(255,255,0)); D.append(b); same=0
        else: same+=1
        s=np.asarray(g.resize((52,39)).convert('L')).astype(int)
        if s.mean()>4 and not any((abs(s-l)>24).mean()<.2 for l in L[-40:]): L.append(s); T.append(g.resize((400,300)))
        emu.key('o',.12,.75)
    def sheet(X,w,h,c,k,nm):
        for j in range(0,len(X),k):
            U=X[j:j+k]; I=Image.new('RGB',(w*c,h*-(-len(U)//c)))
            for i,x in enumerate(U): I.paste(x,(i%c*w,i//c*h))
            I.save(f'{pre}{nm}{j//k}.jpg')
    sheet(D,420,130,4,56,'t'); sheet(T,400,300,5,25,'')
    print('위치',r(a+0x84),'대사',len(D),'장면',len(T),round(time.time()-t),'초')
if __name__=='__main__': v=sys.argv; go(v[1],float(v[2]),int(v[3]) if len(v)>3 else 99)
