"""이벤트마다 앞부분만 보며 훑기: python tools/tour.py 접두 이벤트당초 번호,번호,... (본편 이벤트 재생 중에 실행)"""
import sys,os,time,struct;sys.path.insert(0,os.path.dirname(__file__))
import emu,pine,story,numpy as np
from PIL import Image,ImageDraw
pre,sec,L=sys.argv[1],float(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')]
p=pine.P(); a,tab,_,_=story.obj(p); r=lambda x: struct.unpack('<I',p.read(x,8)[:4])[0]; D=[]
def save():
    if not D: return
    I=Image.new('RGB',(1680,130*-(-len(D)//4)))
    for i,x in enumerate(D): I.paste(x,(i%4*420,i//4*130))
    I.save(pre+'.jpg')
for n in L:
    p.write(a+0x84,struct.pack('<I',n-1)); t=time.time()
    while r(a+0x84)!=n and time.time()-t<25: emu.key('start',.4,1)
    ok=r(a+0x84)==n; t=time.time(); Q=None; c=0
    while time.time()-t<sec+6 and c<8:
        g=emu.game(); b=g.crop((40,370,784,600)).resize((420,130)); q=np.asarray(b.convert('L')).astype(int)>170
        if .003<q.mean()<.2 and (Q is None or (q^Q).mean()>.006): Q=q; ImageDraw.Draw(b).text((2,2),f'{n}{"" if ok else "?"}',fill=(255,255,0)); D.append(b); c+=1
        emu.key('o',.12,.5)
        if r(a+0x84)!=n: break
    save()
print('위치',r(a+0x84),hex(r(a)&0xffff),'대사창',len(D))
