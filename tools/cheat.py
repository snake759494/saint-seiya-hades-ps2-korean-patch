"""PINE으로 전부 해금: python tools/cheat.py  (세이브 블록 0x540ab0: 캐릭터 +0, 의상 +2c, 스테이지 +31, 모드 +3b, 휴일 항목 +3e·+84)"""
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
import pine
def unlock():
    p=pine.P();p.write(0x540ab0,b'\1'*0xe4)
if __name__=='__main__': unlock()
