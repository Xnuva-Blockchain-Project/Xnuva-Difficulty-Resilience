"""RC11: offline last-resort review policy. No execution authority."""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from resilience.targets import decode

class Status(str, Enum):
    INSUFFICIENT_EVIDENCE="insufficient_evidence"
    MONITOR="monitor"
    ORDINARY_PROTECTIONS_FIRST="ordinary_protections_first"
    REVIEW="last_resort_review"

@dataclass(frozen=True)
class Window:
    start: int
    end: int
    work: int

@dataclass(frozen=True)
class Evidence:
    # Baseline work per second from a preceding stable regime.
    stable_rate: Fraction
    stable_bits: int
    required_bits: int
    windows: tuple[Window, ...]
    current_time: int
    verified_current_chain: bool = False
    ordinary_measures_exhausted: bool = False
    # True if observed sustained growth is still supported by evidence.
    sustained_growth: bool = False

def assess(e: Evidence) -> Status:
    """Three contiguous non-overlapping windows; last <=300s old.
    Conditional next-block expectation at the PRE-SURGE rate, not a
    prediction of actual future hash power. All thresholds research only.
    Caller supplies authoritative evidence; no peer/hardware claims.
    """
    if not e.verified_current_chain or not isinstance(e.stable_rate,Fraction) or e.stable_rate<=0:
        return Status.INSUFFICIENT_EVIDENCE
    try:
        stable,required=decode(e.stable_bits),decode(e.required_bits)
    except (ValueError,TypeError):
        return Status.INSUFFICIENT_EVIDENCE
    w=e.windows
    if (len(w)!=3 or not isinstance(e.current_time,int) or
        any(not all(isinstance(x,int) for x in (v.start,v.end,v.work))
            or v.start>=v.end or v.work<0 for v in w) or
        any(a.end!=b.start for a,b in zip(w,w[1:])) or
        not 0<=e.current_time-w[-1].end<=300):
        return Status.INSUFFICIENT_EVIDENCE
    rates=[Fraction(v.work,v.end-v.start) for v in w]
    ratio=Fraction(stable+1,required+1)
    wait=Fraction(1<<256,required+1)/e.stable_rate
    # All three separate time windows must confirm elevated work.
    # No assumption that distinct windows establish independent operators.
    if (e.sustained_growth or any(rate<8*e.stable_rate for rate in rates)
        or ratio<16 or wait<=86400):
        return Status.MONITOR
    if not e.ordinary_measures_exhausted:
        return Status.ORDINARY_PROTECTIONS_FIRST
    return Status.REVIEW
