import sys,os;sys.path.insert(0,'tools')
from PIL import Image
from dumpall import Pack
import imgedit as ie,ftim,tim
def pic(P,nm,p,j=0):
    t=ie.get(P.get(nm),p); return Image.fromarray(ftim.decode(t,tim.pics(t)[j]),'RGBA')
def tile(ims,out,W=1500,bg=(50,50,110,255)):
    c=Image.new('RGBA',(W,3000),(0,0,0,255));x=y=rh=0
    for im in ims:
        if x+im.width>W: x=0;y+=rh+6;rh=0
        b=Image.new('RGBA',im.size,bg);b.alpha_composite(im);c.paste(b,(x,y));x+=im.width+6;rh=max(rh,im.height)
    c.crop((0,0,W,y+rh)).convert('RGB').save(out)
