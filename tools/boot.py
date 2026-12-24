"""한글판을 켜고 하데스 12궁 모드의 이야기 선택까지: python tools/boot.py [메뉴 키...]  (클리어 표시 4개를 켬)"""
import sys,os,time,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
import emu,pine
def lum(): 
    try: return np.asarray(emu.game().resize((64,48)).convert('RGB')).astype(int)
    except Exception: return None
emu.start('Saint Seiya - Meiou Hades Juunikyuu-hen (Korean).iso'); t=time.time(); ok=0
while time.time()-t<100:
    time.sleep(1)
    try: p=pine.P(); p.write(0x540bfc,b'\1\1\1\1'); p.k.close()
    except Exception: continue
    g=lum()
    if g is None: continue
    # 메인 메뉴: 오른쪽 위 원형 창의 짙은 파랑 + 아래 보라 꽃밭
    a=g[8:18,48:56].mean((0,1)); b=g[33:38,50:62].mean((0,1))
    if a[2]>60 and a[0]<60 and b[0]>50 and b[2]>90 and b[1]<b[0]: ok+=1
    else: ok=0
    if ok>=2: break
    if not ok: emu.key(('start','o')[int(time.time())%2],.2,.5)
print('메뉴' if ok else '시간초과',round(time.time()-t)); 
for k in sys.argv[1:]: emu.key(k,.2,3)
emu.game().save(os.environ.get('S','.')+'/a.jpg')
