import sys,os,time,struct;sys.path.insert(0,'tools')
import emu,pine,ram,cheathp,numpy as np
r=ram.M();p=pine.P();S=os.environ['S'];SEC=float(sys.argv[1]);t0=time.time()
f=lambda a: struct.unpack('<f',r.read(a,4))[0]
_c=[]
def PL():
    global _c
    ok=lambda x: r.u32(x+0x97c)==0x4d0234 and r.u32(x+0x9ec)==0x4d0234
    if len(_c)<2 or not all(map(ok,_c)):
        w=np.frombuffer(r.read(0x540000,0x1ac0000),'<u4'); _c=[0x540000+4*int(i) for i in np.nonzero((w[0x97c//4:-(0x9ec-0x97c)//4]==0x4d0234)&(w[0x9ec//4:]==0x4d0234))[0]]
    L=[x for x in _c[1:] if 0<f(x+0x87b0)<=100]
    return [_c[0],L[0]] if _c and L else [0,0]
T=[];SET=int(sys.argv[2]) if len(sys.argv)>2 else -1
if SET>=0:
    for q in (0x7fedd2,0x7ff1f6,0x7ff202): r.write(q,struct.pack('<H',SET))
num=0; was=False; dead=0; log=lambda *a: print(round(time.time()-t0),*a,flush=True)
while time.time()-t0<SEC:
    a=f(0x7ff1dc); time.sleep(.25); b=f(0x7ff1dc); P=PL()
    if 0<a-b<3 and a<1000 and all(0x640000<x<0x1ffffff for x in P) and f(P[1]+0x87b0)>0:
        if not was: 
            log('전투',num,b,struct.unpack('<H',r.read(0x7ff202,2))); num+=1
        was=True; (r.write(P[0]+0x87b0,struct.pack('<f',100.)),r.write(P[1]+0x87b0,struct.pack('<f',.5)))
        emu.key('right',.15,0); emu.key('sq',.06,.05); emu.key('sq',.06,.05); emu.key('tri',.06,.1)
    else:
        if was: log('끝',[(hex(x),f(x+0x87b0)) for x in _c])
        was=was and a!=b; 
        emu.key('o',.08,.3)
        g=emu.game().resize((380,285)); q=np.asarray(g.convert('L')).astype(int)
        if q.mean()>4 and (not T or (abs(q-np.asarray(T[-1].convert('L')).astype(int))>25).mean()>.06): T.append(g)
        pass

from PIL import Image
I=Image.new('RGB',(1900,285*-(-len(T)//5)))
for i,g in enumerate(T): I.paste(g,(i%5*380,i//5*285))
I.save(S+'/su.jpg'); print(len(T))
