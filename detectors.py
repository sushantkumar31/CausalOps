"""Bounded online latency monitors. Scores use only earlier observations."""
from collections import deque
from statistics import mean, median, pstdev
import math


class Monitor:
    def __init__(self, floor=100, window=30, alpha=.2, sustain=2):
        if not (0 < floor <= 10000 and 8 <= window <= 300 and 0 < alpha <= 1 and 1 <= sustain <= 10):
            raise ValueError("Invalid monitor settings")
        self.floor, self.alpha, self.sustain = floor, alpha, sustain
        self.samples = deque(maxlen=window)
        self.ewma = None
        self.streak = 0
        self.latest = {}

    def update(self, ms, status=200):
        if status == 0:
            self.streak = 0
            self.latest = dict(missing=True, alert=False, samples=len(self.samples))
            return self.latest
        if not math.isfinite(ms) or ms < 0:
            raise ValueError("Invalid latency")
        history = self.samples
        warm = len(history) >= 8
        base = mean(history) if warm else 0
        center = median(history) if warm else 0
        mad = median(abs(x-center) for x in history) if warm else 0
        spread = max(self.floor*.05, pstdev(history) if warm else 0)
        margin = self.floor*.25
        limits = dict(static=self.floor, moving=base+margin,
                      zscore=base+3*spread, mad=center+max(6*1.4826*mad,margin),
                      ewma=(self.ewma or 0)+max(margin,2*spread))
        if not warm:
            limits = dict.fromkeys(limits,self.floor)
        flags = {k:status!=200 or ms>v for k,v in limits.items()}
        vote = sum(flags.values()) >= 3
        self.streak = min(self.sustain,self.streak+1) if vote else 0
        alert = status!=200 or self.streak>=self.sustain or ms>2*self.floor
        # Follow slow change, but keep hard failures out of the baseline.
        if status==200 and ms<=self.floor and not vote:
            history.append(ms)
            self.ewma = ms if self.ewma is None else self.ewma+self.alpha*(ms-self.ewma)
        self.latest = dict(missing=False, alert=alert, warm=warm, flags=flags,
                           limits=limits, ewma=self.ewma, samples=len(history),
                           streak=self.streak, baseline_ms=base if warm else None)
        return self.latest


def rss_bytes():
    """Resident working set of this process on Windows or Linux."""
    import os
    if os.name=="nt":
        import ctypes as c
        class Counters(c.Structure):
            _fields_=[("size",c.c_uint32),("faults",c.c_uint32),("peak",c.c_size_t),
                      ("working",c.c_size_t),("other",c.c_size_t*6)]
        counters=Counters()
        counters.size=c.sizeof(counters)
        if c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1),c.byref(counters),counters.size):
            return counters.working
    else:
        try:
            with open("/proc/self/statm") as file:
                return int(file.read().split()[1])*os.sysconf("SC_PAGE_SIZE")
        except OSError:
            pass
    return None
