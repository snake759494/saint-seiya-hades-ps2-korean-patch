"""그림 글자 한글화. apply(mods,P). 같은 그림이 여러 파일에 있으면 모두 바꾼다. 원본 팔레트 유지."""
import sys,os,pickle,re;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import imgedit as ie,ftim,tim,imglib as L,fit as FT
NEW=True; R=ie.R; CAP='세인트 세이야 명왕 하데스 12궁편'
CUR=[None]
def enc_keep(tb,img,pi=0):
    """바뀐 픽셀만 원본 CLUT의 가장 가까운 색으로"""
    h=tim.pics(tb)[pi]; old=ftim.decode(tb,h).astype(int); new=np.array(img.convert('RGBA')).astype(int)
    ch=(old!=new).any(2)&((old[...,3]>0)|(new[...,3]>0)); q=ftim.clut(tb,h).astype(float); n=len(q)
    pm=lambda c: np.concatenate([c[...,:3]*c[...,3:]/255,c[...,3:]*1.2],-1)
    v=pm(new[ch].astype(float)); Q=pm(q); idx=np.empty(len(v),np.uint8)
    for a in range(0,len(v),4096): idx[a:a+4096]=((v[a:a+4096,None]-Q[None])**2).sum(2).argmin(1)
    out=bytearray(tb); o=h['o']+h['hs']; N=h['w']*h['h']
    if h['it']==5: ix=np.frombuffer(tb,np.uint8,N,o).reshape(ch.shape).copy(); ix[ch]=idx; out[o:o+N]=ix.tobytes()
    else:
        r=np.frombuffer(tb,np.uint8,(N+1)//2,o); ix=np.stack([r&15,r>>4],1).ravel()[:N].reshape(ch.shape).copy(); ix[ch]=idx
        f=ix.ravel(); out[o:o+(N+1)//2]=(f[0::2]|(f[1::2]<<4)).tobytes()
    return bytes(out)
ie.encode=enc_keep
def dec(tb): return Image.fromarray(ftim.decode(tb,tim.pics(tb)[0]).copy(),'RGBA')
F=lambda n,s: ImageFont.truetype(os.path.join(R,n),s)
def lab(t,font='gothic',shear=0.0,box=None,**k): return lambda tb: L.relabel(tb,[(box,t,False)],font=font,shear=shear,**k)[0]
def multi(regs,font='gothic',shear=0.0): return lambda tb: L.relabel(tb,[(b,t,False) for b,t in regs],font=font,shear=shear)[0]
def ink(a,box,thr=100):
    x0,y0,x1,y1=box; ys,xs=np.nonzero(a[y0:y1,x0:x1,3]>thr); return (x0+xs.min(),y0+ys.min(),x0+xs.max()+1,y0+ys.max()+1)
def gl(regs,font,shear,grad,oc=(0,0,0),ow=1,inner=None,glow=None):
    """위→아래 그라데이션 글자. glow=(색,반경,세기). 그린 결과를 다시 재어 원본 잉크 상자와 같아질 때까지 보정"""
    def f(tb):
        im=dec(tb); W,H=im.size; a=np.array(im); fg=Image.new('RGBA',(W,H))
        for (x0,y0,x1,y1),t in regs:
            tg=ink(a,(x0,y0,x1,y1)); a[y0:y1,x0:x1]=0; k=ow+(int(glow[1]) if glow else 0); bb=[tg[0]+k,tg[1]+k,tg[2]-k,tg[3]-k]; best=None
            for _ in range(8):
                C=np.zeros((H,W,3),np.float32)
                for y in range(H): C[y]=[np.interp((y-bb[1])/(bb[3]-bb[1]),np.linspace(0,1,len(grad)),[g[c] for g in grad]) for c in range(3)]
                pc=FT.place(ie.text_mask(t,font,bb[3]-bb[1],shear=shear),bb,0.8,1.35,lim=(x0+1,x1-1)); res,_=FT.paint((W,H),[pc],C,oc,ow,inner=inner,glow=glow)
                if H<=16: res[...,3]=np.where(res[...,3]<110,0,res[...,3])   # 작은 그림은 팔레트에 옅은 알파가 없어 번짐
                g=FT.to_img(res)
                n=ink(np.array(g),(0,0,W,H)); d=[tg[i]-n[i] for i in range(4)]; e=abs(d[1])+abs(d[3])+abs(d[0]+d[2])/2+max(0,-(d[2]-d[0]))
                if best is None or e<best[0]: best=(e,g)
                if e<=.5: break
                bb[1]+=d[1]; bb[3]+=d[3]; c=(d[0]+d[2])/2; sh=min(0,(d[2]-d[0]))/2; bb[0]+=round(c-sh); bb[2]+=round(c+sh)
                if bb[3]-bb[1]<6: break
            fg.alpha_composite(best[1])
        o=Image.fromarray(a,'RGBA'); o.alpha_composite(fg); return enc_keep(tb,o)
    return f
GOLD=[(255,250,190),(250,210,60),(225,130,10)]; CY=((0,170,200),3,0.85)
def plate(t,box,thr=110):
    """짙은 판 위 금색 글자"""
    def f(tb):
        im=dec(tb); a=np.array(im); W,H=im.size; x0,y0,x1,y1=box; m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=L.lum(a)[y0:y1,x0:x1]>thr
        bb=FT.ink_box(m,box,gap=30); C=ie.color_field(im,m); er=cv2.dilate(m.astype(np.uint8)*255,np.ones((7,7),np.uint8))
        a[...,:3]=cv2.inpaint(np.ascontiguousarray(a[...,:3]),er,4,cv2.INPAINT_TELEA)
        mk=ie.text_mask(t,'serif',bb[3]-bb[1],shear=0.22); pc=FT.place(mk,bb,0.8,1.1,lim=(x0,x1)); res,_=FT.paint((W,H),[pc],C,(6,14,10),1)
        o=Image.fromarray(a,'RGBA'); o.alpha_composite(FT.to_img(res)); return enc_keep(tb,o)
    return f
def small(regs,fill,oc,font='Galmuri11-Bold.ttf',sz=12):
    """작은 글자(갈무리). regs=[(지울 상자,문구)]"""
    def f(tb):
        im=dec(tb); a=np.array(im); f_=F(font,sz)
        for (x0,y0,x1,y1),t in regs: a[y0:y1,x0:x1]=0
        im=Image.fromarray(a,'RGBA'); d=ImageDraw.Draw(im); d.fontmode='1'
        for (x0,y0,x1,y1),t in regs:
            b=d.textbbox((0,0),t,font=f_); w,h=b[2]-b[0],b[3]-b[1]; x=x0+(x1-x0-w)//2-b[0]; y=y0+(y1-y0-h)//2-b[1]
            for dx in(-1,0,1):
                for dy in(-1,0,1): d.text((x+dx,y+dy),t,font=f_,fill=oc)
            d.text((x,y),t,font=f_,fill=fill)
        return enc_keep(tb,im)
    return f
def caption(cx,top,sz):
    """원본 로고는 두고 아래에 작은 한글 제목"""
    def f(tb):
        im=dec(tb); fo=F('NanumSquareNeo-dEb.ttf',sz*4); x0,y0,x1,y1=fo.getbbox(CAP,stroke_width=8); w,h=x1-x0+16,y1-y0+16
        c=Image.new('RGBA',(w,h),(70,20,60,0)); ImageDraw.Draw(c).text((8-x0,8-y0),CAP,font=fo,fill=(255,250,235,255),stroke_width=8,stroke_fill=(50,18,60,255))
        c=c.resize((w//4,h//4),Image.LANCZOS); im.alpha_composite(c,(int(cx-c.width/2),top)); return enc_keep(tb,im)
    return f
def lines(items,font='NanumSquareNeo-cBd.ttf'):
    """검은 화면 안내문. items=[(원본 줄의 상자 y0,y1, 문구, 정렬)] 상자 안 글자의 잉크를 재어 같은 높이·같은 시작점(가운데)으로"""
    def f(tb):
        im=dec(tb); a=np.array(im); b=a[2,2].copy(); L_=L.lum(a); W=im.width; o=a.copy(); o[:]=b; o=Image.fromarray(o,'RGBA'); fo=F(font,120)
        for y0,y1,t,al in items:
            ys,xs=np.nonzero(L_[y0:y1]>110); bx=(xs.min(),y0+ys.min(),xs.max()+1,y0+ys.max()+1); h=bx[3]-bx[1]
            bb=fo.getbbox(t); m=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1])); ImageDraw.Draw(m).text((-bb[0],-bb[1]),t,font=fo,fill=255)
            w=m.width*h/m.height*0.95; w=int(min(w,max(bx[2]-bx[0],340)))
            m=m.resize((w,h),Image.LANCZOS); c=Image.new('RGBA',m.size,(255,255,255,255)); c.putalpha(m)
            o.alpha_composite(c,(int((bx[0]+bx[2]-w)/2) if al=='c' else int(bx[0]),int(bx[1])))
        q=np.array(o); q[...,3]=b[3]; return enc_keep(tb,Image.fromarray(q,'RGBA'))
    return f
LOAD7=[(68,50,134,64,'코스모 연소'),(34,77,158,91,'방향키：'),(34,91,158,105,'캐릭터 이동'),(34,131,158,145,'왼쪽 스틱：'),(34,145,158,159,'캐릭터 이동'),
       (438,50,480,64,'가드'),(360,78,480,91,'스페셜 어택'),(437,96,480,110,'강공격'),(437,116,480,130,'중공격'),(437,137,480,151,'약공격'),(370,157,480,170,'※초기 설정 기준')]
LOAD8=[(46,48,140,64,'같은 방향으로 2회'),(200,48,262,64,'대시'),(46,64,345,80,'상대 공격에 맞춰 가드： 센싱 닷지'),
       (46,81,88,95,'앞 방향'),(46,95,88,109,'앞 방향'),(46,109,88,123,'앞 방향'),(139,81,220,95,'특수 약공격'),(139,95,220,109,'특수 중공격'),(139,109,220,123,'특수 강공격'),
       (206,124,240,138,'잡기'),(124,140,194,154,'코스모 폭발'),(332,81,466,95,'빅뱅 어택 1'),(332,95,466,109,'빅뱅 어택 2'),(332,109,466,123,'빅뱅 어택 3'),
       (332,122,466,136,'세인트 스매시'),(332,140,466,154,'세븐센시즈 각성'),(370,157,480,170,'※초기 설정 기준')]
def loadcard(P,mods,n,regs):
    """좌우 두 장(256+256)으로 나뉜 조작 설명"""
    ia,ib=P.name[f'loading_{n}a.tm2'],P.name[f'loading_{n}b.tm2']; ta,tb=P.get(ia),P.get(ib)
    im=Image.new('RGBA',(512,256)); im.paste(dec(ta),(0,0)); im.paste(dec(tb),(256,0)); a=np.array(im)
    bg=tuple(int(v) for v in np.median(a[60:160,20:30].reshape(-1,4),0)); 
    for x0,y0,x1,y1,t in regs: a[y0:y1,x0:x1+(2 if x1<440 else 0)]=bg
    # 제목
    ttl=a[24:46,206:306].copy(); m=np.zeros(a.shape[:2],bool); m[24:46,206:306]=L.lum(a)[24:46,206:306]>70; a2=Image.fromarray(a,'RGBA')
    C=ie.color_field(a2,m); bb=FT.ink_box(m,(206,24,306,46),gap=40)
    for y in range(24,46): a[y,206:306]=(0,0,0,255) if y<39 else bg
    im=Image.fromarray(a,'RGBA'); W,H=im.size; glow=Image.new('RGBA',(W,H)); txt=Image.new('RGBA',(W,H)); fo=F('NanumSquareNeo-cBd.ttf',12*4)
    pc=FT.place(ie.text_mask('조작 설명','gothicb',bb[3]-bb[1]),bb,0.9,1.3); res,_=FT.paint((W,H),[pc],C,(30,14,4),1); im.alpha_composite(FT.to_img(res))
    for x0,y0,x1,y1,t in regs:
        w=fo.getlength(t); m=Image.new('L',(int(w)+8,72)); ImageDraw.Draw(m).text((4,52),t,font=fo,fill=255,anchor='ls'); tw=min(int((w+8)/4*1.12),x1-x0-2)
        m=m.resize((tw,18),Image.LANCZOS); x=x0+1 if '※' not in t else x1-1-tw
        wi=Image.new('RGBA',m.size,(255,255,255,255)); wi.putalpha(m); txt.alpha_composite(wi,(x,(y0+y1)//2-9)); 
    al=np.array(txt)[...,3].astype(np.float32); g=np.clip(cv2.GaussianBlur(cv2.dilate(al,np.ones((2,2))),(0,0),1.2)*1.1,0,255)
    ga=np.zeros((H,W,4),np.uint8); ga[...,:3]=(20,120,230); ga[...,3]=g; im.alpha_composite(Image.fromarray(ga,'RGBA')); im.alpha_composite(txt)
    mods[ia]=enc_keep(ta,im.crop((0,0,256,256))); mods[ib]=enc_keep(tb,im.crop((256,0,512,256)))
def ranks(tb):
    a=ftim.decode(tb,tim.pics(tb)[0]); m=a[...,3]>100; T=iter(['신들','골드 세인트','실버 세인트','브론즈 세인트','잡병','타츠미']); g=[]
    for y0,y1 in FT.segs(m.any(1),4)[:3]:
        for x0,x1 in FT.segs(m[y0:y1].any(0),8): g.append(((max(0,x0-2),max(0,y0-2),x1+2,y1+2),next(T)))
    return multi(g)(tb)
G=(20,120,60,255)
SM=[('추','격'),('광','탄'),('대','기'),('반','격'),('회','피'),('방','어')]
J=[]
def add(f,p,fn): J.append((f,p,fn))
for k,t in enumerate(['명왕 하데스 12궁','천일전쟁','세인트 신화','영원의 전장','광속의 사투','세이야의 휴일','옵션']): add('mainmenu_jp.fjf',(14+k,),lab(t,'serif'))
add('modeinfo_jp.fjf',(91,),gl([((0,0,136,40),'세인트 신화')],'gothic',0.2,GOLD,glow=CY)); add('modeinfo_jp.fjf',(92,),gl([((0,0,136,40),'광속의 사투')],'gothic',0.2,GOLD,glow=CY)); add('modeinfo_jp.fjf',(107,),gl([((0,0,80,32),'격파 수')],'gothic',0.2,[(255,255,255),(170,180,190)],glow=CY))
add('moderanking_jp.fjf',(97,),gl([((0,0,136,40),'영원의 전장')],'gothic',0.2,GOLD,glow=CY))
for k,t in enumerate(['공격','방어','용기','계급','타임']): add('result_jp.tpl',(k,),gl([((0,0,40 if k==4 else 32,16),t)],'gothicb',0.1,[(255,255,255),(200,235,235)],(16,50,60),1))
for k,t in enumerate(['골드 세인트','실버 세인트','브론즈 세인트','잡병','타츠미','신들']): add('result_jp.tpl',(5+k,),lab(t))
for k,t in enumerate(['백양궁 앞','백양궁','쌍아궁','처녀궁','사라쌍수 정원','아테나 신전','하데스 성','명계','주데카','탄식의 벽','랜덤']): add('stagesel_jp.fjf',(4+k,),lab(t,'serif',shear=0.2,pct=82,ow_=1))
for k,t in enumerate(['캐릭터','세인트 클로스 신화','스토리','타이틀']): add('holiday_jp.fjf',(3+k,),plate(t,(16,8,178,40)))
add('holiday_jp.fjf',(19,),small([((0,0,40,16),'획득률')],(255,255,0,255),(20,20,20,255),font='Galmuri11.ttf'))
add('holiday_jp.fjf',(20,),lab('세이야의 휴일','serif',shear=0.25))
add('holi_character_jp.fjf',(44,),gl([((26,2,60,22),'회전'),((90,2,124,22),'원근'),((153,2,215,22),'초기 위치')],'gothicb',0,[(10,10,10)]*2,(210,210,210),1))
add('fightsignal_jp.tpl',(0,),gl([((0,178,50,256),'명'),((64,176,215,256),'격파!!')],'serif',0.2,[(60,130,150),(130,190,205),(225,250,250)],(15,45,60),3,inner=(245,255,255)))
add('saintsmash_jp.fjf',(0,),gl([((x,24*r,x+28,24*r+24),SM[r][c%2]) for r in range(6) for c,x in enumerate((21,57,123,160))],'gothicb',0.0,[(255,255,255),(225,225,250)],(35,10,110),1,glow=((35,10,110),1,0.95)))
add('spriteblur.bin',(0,),ranks); add('intercept.tm2',(),lab('실패',box=(0,64,135,130),ow_=0))
add('vsdemo.bin',(19,),gl([((0,0,56,16),'노멀')],'gothicb',0.2,[(255,255,255),(170,170,170)],(15,15,15),1)); add('vsdemo.bin',(20,),gl([((0,0,56,16),'커스텀')],'gothicb',0.2,[(255,215,110),(205,125,45)],(20,10,5),1))
add('title_00_jp.fjf',(14,),caption(164,234,14)); add('resident_jp.tpl',(0,),caption(104,137,9))
add('title_00_jp.fjf',(15,),lab('©쿠루마다 마사미/슈에이샤·토에이 애니메이션','gothicb',box=(0,0,232,20)))
add('logo_jp.fjf',(2,),lines([(97,126,'플레이할 때는 방을 밝게 하고','l'),(153,182,'TV에서 되도록 떨어져서 즐겨줘!','l'),(265,294,'건강을 위해','l'),(321,350,'1시간마다 15분씩 쉬는 거다!','l')],'NanumSquareNeo-bRg.ttf'))
add('endroll_jp.bin',(33,),lines([(18,49,'너는 코스모를 느껴본 적이 있는가!!','c')])); add('endroll_jp.bin',(34,),lines([(18,49,'너는 지금, 전설 속에 있다……!!','c')]))
def taiken(tb):
    """체험판 안내(흐린 배경 위 흰 글자+검은 테두리): 줄 띠를 메우고 같은 줄에"""
    im=dec(tb); a=np.array(im); lm=L.lum(a); rows=[(134,153),(174,193),(254,273),(294,313)]
    T=['이 소프트웨어는 현재 개발 중이므로 정상적으로 작동하지','않는 등 예기치 못한 문제가 발생할 수 있습니다.','만일 오작동 등이 발생하더라도 디스크를 교환해 드릴 수','없으니 양해해 주시기 바랍니다.']
    m=np.zeros(lm.shape,np.uint8)
    for y0,y1 in rows: q=(lm[y0:y1,44:468]>235).astype(np.uint8); m[y0-5:y1+5,44:468]=cv2.dilate(np.pad(q,((5,5),(0,0))),np.ones((9,9),np.uint8))
    a[...,:3]=cv2.GaussianBlur(cv2.inpaint(np.ascontiguousarray(a[...,:3]),m,7,cv2.INPAINT_TELEA),(0,0),2)*(m[...,None]>0)+a[...,:3]*(m[...,None]==0)
    o=Image.fromarray(a,'RGBA'); fo=F('NanumSquareNeo-dEb.ttf',76)
    for (y0,y1),t in zip(rows,T):
        bb=fo.getbbox(t,stroke_width=8); q=Image.new('RGBA',(bb[2]-bb[0],bb[3]-bb[1]),(0,0,0,0)); ImageDraw.Draw(q).text((-bb[0],-bb[1]),t,font=fo,fill=(255,255,255,255),stroke_width=8,stroke_fill=(0,0,0,255))
        h=y1-y0+4; q=q.resize((min(416,int(q.width*h/q.height*.97)),h),Image.LANCZOS); o.alpha_composite(q,(48,y0-2))
    q=np.array(o); q[...,3]=np.array(im)[...,3]; return enc_keep(tb,Image.fromarray(q,'RGBA'))
add('logo_taiken_jp.fjf',(2,),taiken)
add('selectlanguage.tpl',(0,),lab('일본어','gothicb',box=(110,8,200,48))); add('selectlanguage.tpl',(7,),lab('언어','gothicb'))
PAL=['백양궁','금우궁','쌍아궁','거해궁','사자궁','처녀궁','천칭궁','천갈궁','인마궁','마갈궁','보병궁','쌍어궁','교황의 방','명계']
def palaces(P,mods):
    """전작에서 딸려 온 궁 이름: 명판(charselparts 55~70)은 16장의 가운데값으로 글자 없는 판을 만들고, 원본 글자 상자에 맞춰 새로 그림"""
    f='charselparts_jp.tpl'; i=P.name[f]; b0=P.get(i); ts=[ie.get(b0,(k,)) for k in range(55,71)]; A=np.stack([np.array(dec(t)) for t in ts])
    dark=np.sort(A.astype(int),0); lo=dark[0]*.6+dark[1]*.4; med=np.median(A,0); H,W=med.shape[:2]
    clean=np.where((np.ptp(A[...,:3].astype(int),0).max(-1)>24)[...,None],lo,med).astype(np.uint8); clean[...,3]=med[...,3].astype(np.uint8)
    for k,t in enumerate(ts):
        a=A[k]; x0,x1=(48,128) if k<12 else (12,164); y0,y1=19,55
        d=(L.lum(a)-L.lum(clean))[y0:y1,x0:x1]>70; d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
        ys,xs=np.nonzero(d); bb=[x0+xs.min(),y0+ys.min(),x0+xs.max()+1,y0+ys.max()+1]
        o=a.copy(); o[y0:y1,x0:x1]=clean[y0:y1,x0:x1]
        g=[(250,248,245),(238,222,210),(205,150,105)]; C=np.zeros((H,W,3),np.float32)
        for y in range(H): C[y]=[np.interp((y-bb[1])/(bb[3]-bb[1]),[0,.5,1],[q[c] for q in g]) for c in range(3)]
        T=(PAL+['그라드 콜로세움','랜덤'])[k]
        pc=FT.place(ie.text_mask(T,'serif',bb[3]-bb[1]),bb,0.75,1.25,lim=(x0,x1)); res,_=FT.paint((W,H),[pc],C,(8,5,3),1)
        q=Image.fromarray(o,'RGBA'); q.alpha_composite(FT.to_img(res)); n=enc_keep(t,q); mods[i]=ie.put(mods.get(i) or b0,(55+k,),n); PREV.append((dec(t),dec(n)))
    f='popetex_jp.tpl'; i=P.name[f]; b0=P.get(i)
    for k,T in enumerate(PAL):
        t=ie.get(b0,(k,)); im=dec(t); n=gl([((0,0,im.width,im.height),T)],'serif',0,[(255,255,255),(252,236,222),(214,128,60)],(40,18,6),1)(t)
        mods[i]=ie.put(mods.get(i) or b0,(k,),n); PREV.append((dec(t),dec(n)))
PREV=[]
def apply(mods,P,prev=False):
    D=pickle.load(open('work/img.pkl','rb')); pos={}
    for k,(w,h,l) in D.items():
        for x in l: pos[(x[1],x[2])]=l
    for f,p,fn in J:
        for i,nm,q,j in pos[(f,p)]:
            b=mods.get(i) or P.get(i); t=ie.get(b,q); n=fn(t); assert len(n)==len(t)
            mods[i]=ie.put(b,q,n) if q else n
            if prev and (nm,q)==(f,p): PREV.append((dec(t),dec(n)))
    # 전작에서 딸려 온 파일: 전작 한글판의 그림을 그대로 이식(원본 바이트가 같은 것만)
    for (f,p),t in pickle.load(open('trans/port_seiiki.pkl','rb')).items():
        if f in('vsdemo.bin','spriteblur.bin'): continue
        o=ie.get(P.get(f),p)
        for i,nm,q,j in pos.get((f,p),[(P.name[f],f,p,0)]):   # 같은 그림의 사본(vs##a·nametpl 등)까지
            b=mods.get(i) or P.get(i)
            if ie.get(P.get(i),q)==o: mods[i]=ie.put(b,q,t)
            else: print('사본 형식 다름',nm,q)
    palaces(P,mods); loadcard(P,mods,'07',LOAD7); loadcard(P,mods,'08',LOAD8)
if __name__=='__main__':
    from dumpall import Pack
    from views import tile
    m={};P=Pack();apply(m,P,True); S=sys.argv[1]
    v=[]
    for a,b in PREV: 
        k=2 if a.width<=200 else 1; c=Image.new('RGBA',(a.width*2+4,a.height)); c.paste(a,(0,0)); c.paste(b,(a.width+4,0)); v.append(c.resize((c.width*k,c.height*k),0))
    v=[x for x in v if x.height<=130]+[x for x in v if x.height>130]
    tile(v,S+'/p.png',1600)
    for n in('07','08'):
        c=Image.new('RGBA',(512,170)); c.paste(dec(m[P.name[f'loading_{n}a.tm2']]),(0,0)); c.paste(dec(m[P.name[f'loading_{n}b.tm2']]),(256,0)); c.resize((1024,340),0).save(f'{S}/p{n}.png')
