"""본편 스토리 위치 보기/건너뛰기: python tools/story.py [번호]
스크립트 표 0x417250(본편), 8바이트씩: 종류(1 이벤트·2 전투·3 로딩·4 저장·0 끝), 표시(0x80=이어서 시작점), 번호.
진행 위치는 세이브 0x540bfa(u16)와 스토리 관리 객체 +0x84(표 주소는 +0x88). 저장 창에서 건너뛰면 다음 항목부터 시작."""
import sys,os,struct;sys.path.insert(0,os.path.dirname(__file__))
import pine
def obj(p,tab=None):
    b=p.read(0x540000,0x1ac0000)
    for t in ([tab] if tab else (0x417250,0x417580,0x4175b0,0x4175e0,0x416f30,0x416f80)):
        k=-1
        while 1:
            k=b.find(struct.pack('<I',t),k+1)
            if k<0: break
            a=0x540000+k-0x88
            if k%4==0 and struct.unpack_from('<I',b,k-4)[0]<200 and struct.unpack_from('<I',b,k-8)[0]<8: return a,t,struct.unpack_from('<I',b,k-4)[0],struct.unpack_from('<H',b,k-0x88)[0]
if __name__=='__main__':
    p=pine.P(); o=obj(p); print('객체',o and [hex(x) for x in o],'위치',o and o[2],'저장된 위치',struct.unpack('<H',p.read(0x540bfa,8)[:2])[0])
    if len(sys.argv)>1:
        n=int(sys.argv[1]); p.write(0x540bfa,struct.pack('<H',n))
        if o: p.write(o[0]+0x84,struct.pack('<I',n))
