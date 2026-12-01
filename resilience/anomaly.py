"""RC09 advisory mining-power assessment, offline research only.

Inputs are disjoint, ordered observation windows of validated public-chain
work and local elapsed receipt time. No miner identities or hardware claims.
A production adapter would need reorg/session invalidation and clock review.
"""
from dataclasses import dataclass
from enum import Enum
from collections import deque
import math
from statistics import median

class Signal(str, Enum):
    WARMUP="warmup"
    NORMAL="normal"
    SURGE_UNRESOLVED="surge_unresolved"
    SUSTAINED_INCREASE="sustained_increase"
    POWER_COLLAPSE="power_collapse"
    LOW_POWER="low_power"
    SUSTAINED_DECREASE="sustained_decrease"

@dataclass(frozen=True)
class Assessment:
    signal: Signal
    rate: float
    baseline: float
    ratio: float
    # A warning is NOT a permission to pause or reject valid blocks.
    advisory_only: bool = True

class Detector:
    def __init__(self, history=12, warmup=8, surge_ratio=8.0,
                 collapse_ratio=0.125, persistence=6):
        if not (history >= warmup >= 2 and persistence >= 2 and
                math.isfinite(surge_ratio) and surge_ratio > 1 and
                0 < collapse_ratio < 1):
            raise ValueError("invalid detector settings")
        self.history=history
        self.warmup=warmup
        self.surge_ratio=surge_ratio
        self.collapse_ratio=collapse_ratio
        self.persistence=persistence
        self.reset()

    def reset(self):
        """Call on reorg, observation gap or session/clock discontinuity."""
        self.normal=deque(maxlen=self.history)
        self.high=deque(maxlen=self.persistence)
        self.low=deque(maxlen=self.persistence)
        self.high_peak=None
        self.last_end=None

    def observe(self, *, work, start, end):
        if (not all(math.isfinite(v) for v in (work,start,end)) or
            work < 0 or end <= start or
            (self.last_end is not None and start != self.last_end)):
            raise ValueError("invalid or discontinuous observation")
        rate=work/(end-start)
        if not math.isfinite(rate):
            raise ValueError("rate overflow")
        self.last_end=end
        if len(self.normal)<self.warmup:
            if rate>0:
                self.normal.append(rate)
            base=median(self.normal) if self.normal else 0.0
            return Assessment(Signal.WARMUP,rate,base,rate/base if base else 0.0)
        base=median(self.normal)
        ratio=rate/base
        # A collapse relative to a recent surge is observable whether or
        # not the earlier increase came from legitimate adoption.
        if self.high_peak is not None and rate<=self.high_peak*self.collapse_ratio:
            self.high.clear()
            self.low.clear()
            if rate>0:
                self.low.append(rate)
            self.high_peak=None
            return Assessment(Signal.POWER_COLLAPSE,rate,base,ratio)
        if ratio>=self.surge_ratio:
            self.low.clear()
            self.high.append(rate)
            self.high_peak=max(rate,self.high_peak or rate)
            if len(self.high)>=self.persistence:
                # Adopt the sustained high-rate regime without labeling
                # its owner. Preserve the prior peak for collapse warning.
                self.normal=deque([median(self.high)]*self.warmup,maxlen=self.history)
                self.high.clear()
                return Assessment(Signal.SUSTAINED_INCREASE,rate,base,ratio)
            return Assessment(Signal.SURGE_UNRESOLVED,rate,base,ratio)
        self.high.clear()
        if ratio<=self.collapse_ratio:
            # Do not rebase on zero observed work. A sustained positive
            # lower regime can establish a new baseline without permission
            # to mine, pause or change consensus.
            if rate==0:
                self.low.clear()
            else:
                self.low.append(rate)
                if len(self.low)>=self.persistence:
                    self.normal=deque([median(self.low)]*self.warmup,maxlen=self.history)
                    self.low.clear()
                    self.high_peak=None
                    return Assessment(Signal.SUSTAINED_DECREASE,rate,base,ratio)
            return Assessment(Signal.LOW_POWER,rate,base,ratio)
        self.low.clear()
        # Learn ordinary variation and sustained moderate growth. Freeze
        # the baseline on very low or unresolved high power.
        self.normal.append(rate)
        if self.high_peak is not None:
            self.high_peak=rate if rate>self.high_peak else max(rate,self.high_peak*0.9)
        return Assessment(Signal.NORMAL,rate,base,ratio)
