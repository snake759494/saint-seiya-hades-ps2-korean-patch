"""img.pkl 그림 접촉 시트: python tools/mont.py 이름정규식 출력접두 [최대변] [시트높이] ; 번호는 목록 출력"""
import sys,os,re,pickle;sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw
from dumpall import Pack
import imgedit as ie,ftim,tim
def main(pat,out,mx=256,SH=1500,W=1500,q=False):
    D=pickle.load(open('work/img.pkl','rb')); P=Pack(); L=[]
    for k,(w,h,l) in D.items():
        r=[x for x in l if re.search(pat,x[1])]
        if r: L.append((r[0],k,w,h,len(l)))
    L.sort(key=lambda x:(x[0][1],x[0][2],x[0][3])); c=None; n=0;x=y=rh=0;cache={}
    def save():
        nonlocal n
        if c: c.crop((0,0,W,min(SH,y+rh+12))).save(f'{out}{n}.png'); n+=1
    for (i,nm,p,j),k,w,h,u in L:
        if i not in cache: cache.clear(); cache[i]=P.get(i)
        t=ie.get(cache[i],p); im=Image.fromarray(ftim.decode(t,tim.pics(t)[j]),'RGBA')
        s=min(1,mx/max(w,h)); im=im.resize((max(1,int(w*s)),max(1,int(h*s)))) if s<1 else im
        cw=max(im.width+4,64)
        if x+cw>W: x=0;y+=rh+12;rh=0
        if c is None or y+im.height+12>SH: save(); c=Image.new('RGB',(W,SH),(0,0,0)); dr=ImageDraw.Draw(c); x=y=rh=0
        b=Image.new('RGBA',im.size,(50,50,110,255)); b.alpha_composite(im); c.paste(b.convert('RGB'),(x,y+11))
        lab=nm.split('.')[0].replace('_jp','')[-9:]+':'+'.'.join(map(str,p))+(f'/{j}' if j else '')
        dr.text((x,y),lab[-(cw//6):],fill=(255,255,0)); x+=cw; rh=max(rh,im.height)
    save(); print(len(L),n,'sheets')
if __name__=='__main__': main(sys.argv[1],sys.argv[2],*map(int,sys.argv[3:]))
