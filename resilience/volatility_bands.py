"""RC14 exchange-inspired advisory bands, not mining/consensus controls."""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from resilience.last_resort import Evidence, Status, assess

class Direction(str, Enum):
    NORMAL="normal"
    UP="up"
    DOWN="down"
    MIXED="mixed"

@dataclass(frozen=True)
class Band:
    direction: Direction
    tier: int

@dataclass(frozen=True)
class Assessment:
    short_band: Band
    stable_band: Band
    review: bool

def band(rate: Fraction, reference: Fraction) -> Band:
    if rate<0 or reference<=0:
        raise ValueError("invalid rate or reference")
    if rate>=2*reference:
        return Band(Direction.UP,sum(rate>=reference*m for m in (2,4,8)))
    if rate*2<=reference:
        return Band(Direction.DOWN,sum(rate*m<=reference for m in (2,4,8)))
    return Band(Direction.NORMAL,0)

def persistent(rates, reference: Fraction) -> Band:
    if len(rates)!=3:
        raise ValueError("three windows required")
    bands=[band(r,reference) for r in rates]
    if len({b.direction for b in bands})!=1:
        return Band(Direction.MIXED,0)
    return Band(bands[0].direction,min(b.tier for b in bands))

def evaluate(e: Evidence, short_reference: Fraction) -> Assessment | None:
    # References must precede candidate observations; adapter owns
    # freshness, chain identity and reset. RC11 remains authoritative.
    status=assess(e)
    if status==Status.INSUFFICIENT_EVIDENCE or not isinstance(short_reference,Fraction) or short_reference<=0:
        return None
    rates=[Fraction(w.work,w.end-w.start) for w in e.windows]
    short=band(rates[-1],short_reference)
    stable=persistent(rates,e.stable_rate)
    return Assessment(short,stable,status==Status.REVIEW and
                      stable==Band(Direction.UP,3))
