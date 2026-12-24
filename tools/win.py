"""적 체력을 1 미만으로 두고 공격해 이긴 뒤 화면을 이어 찍음: python tools/win.py 출력.png [장수 간격]"""
import sys,os,time;sys.path.insert(0,os.path.dirname(__file__))
import emu,pine,cheathp
from PIL import Image
def main(out,n=12,gap=1.5):
    import struct
    t=time.time(); p=pine.P(); z=None; R=lambda a: struct.unpack('<f',struct.pack('<I',cheathp.r32(p,a)))[0]
    while time.time()-t<45:
        a=cheathp.players(p)
        if not all(0x640000<x<0x1ffffff for x in a): break
        h=R(a[1]+0x87b0)
        if h<=0:
            z=z or time.time()
            if time.time()-z>float(os.environ.get('KO','3.6')): print('끝',round(time.time()-t)); break
            time.sleep(.15); continue
        z=None; cheathp.main_q(p,a)
        emu.key('right',.2,0); emu.key('sq',.06,.05); emu.key('sq',.06,.05); emu.key('tri',.06,.15); emu.key('left',.1,0); emu.key('sq',.06,.05)
    T=[]
    for i in range(n): T.append(emu.shot(None).crop((119,21,943,639)).resize((480,360))); time.sleep(gap)
    c=Image.new('RGB',(1920,360*-(-n//4))); [c.paste(x,(i%4*480,i//4*360)) for i,x in enumerate(T)]; c.save(out)
if __name__=='__main__': main(sys.argv[1],*(int(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else ())
