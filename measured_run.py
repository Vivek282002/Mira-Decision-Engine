import sys,json
from pathlib import Path
from engine import main

def peak_mib():
    if sys.platform=='win32':
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
        c=Counters(); c.cb=ctypes.sizeof(c)
        k=ctypes.WinDLL('kernel32'); k.GetCurrentProcess.restype=wintypes.HANDLE
        f=ctypes.WinDLL('psapi').GetProcessMemoryInfo
        f.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]; f.restype=wintypes.BOOL
        if not f(k.GetCurrentProcess(),ctypes.byref(c),c.cb): raise ctypes.WinError()
        return c.PeakWorkingSetSize/1048576
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024)
if __name__=='__main__':
    metric=Path(sys.argv.pop(1)); main(); metric.write_text(json.dumps(peak_mib()),encoding='utf8')
