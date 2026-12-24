"""테스트 에뮬레이터(pcsx2-hades)의 게임 메모리를 프로세스에서 바로 읽고 씀(PINE보다 훨씬 빠름)"""
import ctypes,ctypes.wintypes as W,struct,os,sys;sys.path.insert(0,os.path.dirname(__file__))
import emu
k=ctypes.WinDLL('kernel32',use_last_error=True)
class MBI(ctypes.Structure): _fields_=[('b',ctypes.c_uint64),('ab',ctypes.c_uint64),('ap',W.DWORD),('pid',W.WORD),('sz',ctypes.c_uint64),('st',W.DWORD),('pr',W.DWORD),('ty',W.DWORD)]
k.OpenProcess.restype=W.HANDLE
k.VirtualQueryEx.argtypes=[W.HANDLE,ctypes.c_uint64,ctypes.POINTER(MBI),ctypes.c_size_t]
k.ReadProcessMemory.argtypes=[W.HANDLE,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
k.WriteProcessMemory.argtypes=k.ReadProcessMemory.argtypes
SIG=struct.pack('<BBHIBBHI',1,128,3401,0,1,0,3356,0)
class M:
    def __init__(s):
        s.h=k.OpenProcess(0x438,False,min(emu._mypids())); a=0; m=MBI(); s.b=None
        while k.VirtualQueryEx(s.h,a,ctypes.byref(m),ctypes.sizeof(m)):
            if m.st==0x1000 and not m.b&0xffff:
                if s.raw(m.b+0x417250,16)==SIG: s.b=m.b; break
            a=m.b+m.sz
        assert s.b,'게임 메모리를 못 찾음'
    def raw(s,a,n):
        o=ctypes.create_string_buffer(n); g=ctypes.c_size_t(); k.ReadProcessMemory(s.h,a,o,n,ctypes.byref(g)); return o.raw[:g.value]
    def read(s,a,n): return s.raw(s.b+a,n)
    def u32(s,a): return struct.unpack('<I',s.read(a,4))[0]
    def write(s,a,d): g=ctypes.c_size_t(); return k.WriteProcessMemory(s.h,s.b+a,d,len(d),ctypes.byref(g))
    def w32(s,a,v): return s.write(a,struct.pack('<I',v))
if __name__=='__main__':
    import time;t=time.time();m=M();print(hex(m.b),time.time()-t);b=m.read(0,0x2000000);print(len(b),time.time()-t,m.u32(0x7fe680+0x84))
