"""전투 체력 바꾸기: python tools/cheathp.py 내체력 적체력   (0~100, '-'는 그대로)"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(__file__))
import pine
def r32(p,a): return struct.unpack('<I',p.read(a&~7,8)[a&7:(a&7)+4])[0]
_c=[]; _t=[0]
def players(p):
    """표식으로 선수 객체를 모두 찾아 [나, 살아 있는 상대]를 돌려줌 (모드마다 위치와 수가 다름)"""
    import time
    ok=lambda x: 0x640000<x<0x1ff0000 and r32(p,x+0x97c)==0x4d0234 and r32(p,x+0x9ec)==0x4d0234
    hp=lambda x: struct.unpack('<f',struct.pack('<I',r32(p,x+0x87b0)))[0]
    if time.time()-_t[0]>6 or not _c or not all(map(ok,_c)):
        f=[]; m=struct.pack('<I',0x4d0234)
        for B,n in((0x1000000,0x120000),(0xb00000,0x200000)):   # 주소가 가장 낮은 객체가 '나'
            b=p.read(B,n); k=-1
            while 1:
                k=b.find(m,k+1)
                if k<0: break
                x=B+k-0x97c
                if ok(x) and x not in f: f.append(x)
        _c[:]=sorted(f); _t[0]=time.time()
    if len(_c)<2: return [0,0]
    L=[x for x in _c[1:] if 0<hp(x)<=100]
    return [_c[0],L[0] if L else _c[1]]
def main(v):
    p=pine.P(); o=[]
    for a,x in zip(players(p),v):
        if not 0x640000<a<0x1ffffff: print('전투 중이 아님',hex(a)); return
        o.append((hex(a),struct.unpack('<f',struct.pack('<I',r32(p,a+0x87b0)))[0],struct.unpack('<f',struct.pack('<I',r32(p,a+0x87b4)))[0]))
        if x!='-': p.write(a+0x87b0,struct.pack('<f',float(x)))
    print(o)
def main_q(p,a):
    p.write(a[0]+0x87b0,struct.pack('<f',100.)); p.write(a[1]+0x87b0,struct.pack('<f',.5))
if __name__=='__main__': main(sys.argv[1:3])
