"""키를 하나씩 누르며 찍은 화면을 모아 붙임: python tools/play.py 'o:2.5 up o' 출력.png [열수]  (키:대기초, w=대기만)"""
import sys,os,time;sys.path.insert(0,os.path.dirname(__file__))
import emu
from PIL import Image
def run(seq,out,cols=3,sz=(480,360)):
    T=[]
    for s in seq.split():
        k,_,w=s.partition(':'); quiet=k.startswith('-'); k=k.lstrip('-')
        if k!='w': emu.key(k,hold=float(os.environ.get("HOLD","0.05")),gap=0)
        time.sleep(float(w or (0.6 if quiet else 1.5)))
        if not quiet: T.append(emu.game().resize(sz))
    c=Image.new('RGB',(cols*sz[0],-(-len(T)//cols)*sz[1]))
    for i,t in enumerate(T): c.paste(t,(i%cols*sz[0],i//cols*sz[1]))
    c.save(out)
if __name__=='__main__': run(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 3)
