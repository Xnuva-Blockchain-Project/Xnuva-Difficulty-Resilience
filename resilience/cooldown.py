"""RC12 offline schedule model. Never connected to node/miner control."""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from resilience.last_resort import Evidence, Status, assess
from resilience.targets import decode

DAY=86400
REARM=7*DAY
MAX_PAUSE=3*DAY

class State(str, Enum):
    AVAILABLE="available"
    MODEL_PAUSE="model_pause"
    REARM_WAIT="rearm_wait"

@dataclass(frozen=True)
class Schedule:
    start: int
    end: int

class Cooldown:
    """One in-memory simulated clock/session. No consensus authority.

    Cap a simulated pause at 72h, followed by seven full days without
    a pause. This conservatively bounds any rolling seven-day exposure
    to 72h, irrespective of how often review is requested.
    """
    def __init__(self):
        self.last_time=None
        self.schedule=None

    def state(self, now: int) -> State:
        if type(now) is not int or now<0 or (
                self.last_time is not None and now<self.last_time):
            raise ValueError("invalid simulated monotonic time")
        self.last_time=now
        if self.schedule is None:
            return State.AVAILABLE
        if now<self.schedule.end:
            return State.MODEL_PAUSE
        if now<self.schedule.end+REARM:
            return State.REARM_WAIT
        return State.AVAILABLE

    def consider(self, e: Evidence) -> Schedule | None:
        now=e.current_time
        if self.state(now)!=State.AVAILABLE or assess(e)!=Status.REVIEW:
            return None
        if self.schedule is not None and e.windows[0].start<self.schedule.end+REARM:
            return None
        wait=Fraction(1<<256,decode(e.required_bits)+1)/e.stable_rate
        duration=1800 if wait<=7*DAY else DAY if wait<=30*DAY else MAX_PAUSE
        self.schedule=Schedule(now,now+duration)
        return self.schedule
