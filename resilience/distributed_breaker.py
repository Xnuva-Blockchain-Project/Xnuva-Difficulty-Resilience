"""RC13 counterexamples for proposed pause enforcement, offline only.

This is a deliberately small state model, not a blockchain implementation.
'valid' means the fixture assumes all existing consensus checks passed.
No network, mining, signature, timestamp-validation or actual fork code.
"""
from dataclasses import dataclass
from enum import Enum
import itertools
import json

DAY=86400

class Rule(str, Enum):
    ADVISORY="advisory"
    LOCAL_DEADLINE="local_deadline"
    PARENT_TIME="parent_time"
    CANDIDATE_TIME="candidate_time"

@dataclass(frozen=True)
class View:
    upgraded: bool=True
    clock_offset: int=0
    observed_trigger_at: int=0
    duration: int=DAY

@dataclass(frozen=True)
class Block:
    parent_time: int
    candidate_time: int
    receipt_time: int
    valid: bool=True

def accepts(rule: Rule, view: View, block: Block) -> bool:
    """Toy admission predicates. Not permissible production rules."""
    if not block.valid:
        return False
    if not view.upgraded or rule==Rule.ADVISORY:
        return True
    if rule==Rule.LOCAL_DEADLINE:
        return block.receipt_time+view.clock_offset >= view.observed_trigger_at+view.duration
    # Common on-chain anchor 0 in the fixture. This is deliberately
    # independent of observed wall clock; candidate timestamp may be
    # chosen by miner subject to existing rules (assumed by fixture).
    if rule==Rule.PARENT_TIME:
        return block.parent_time>=view.duration
    if rule==Rule.CANDIDATE_TIME:
        return block.candidate_time>=view.duration
    raise ValueError("unknown rule")

def report():
    # Same valid candidate, evaluated at same physical receipt time by
    # nodes with different local clock offsets or trigger receipt times.
    views=[View(True,offset,delay) for offset,delay in
           itertools.product((-120,-1,0,1,120),(0,1,60,300))]
    times=(0,DAY-301,DAY-120,DAY-1,DAY,DAY+1,DAY+120,DAY+300,DAY+420)
    out={}
    for rule in Rule:
        divergent=0
        legacy_mismatch=0
        for t in times:
            block=Block(0,t,t)
            results=[accepts(rule,v,block) for v in views]
            divergent+=len(set(results))>1
            legacy_mismatch+=any(x!=accepts(rule,View(False),block) for x in results)
        out[rule.value]={"receipt_cases":len(times),"upgraded_views":len(views),
            "cases_with_upgraded_disagreement":divergent,
            "cases_with_legacy_disagreement":legacy_mismatch}
    # A halted chain has no new parent timestamp; merely waiting does
    # not advance parent-dependent time or height.
    stalled=Block(0,10*DAY,10*DAY)
    out["parent_time_no_progress"]=not accepts(Rule.PARENT_TIME,View(),stalled)
    # A private candidate at/after expiry may be published at expiry;
    # its claimed timestamp does not attest to when hashing began.
    hidden=Block(0,DAY,DAY)
    out["candidate_time_accepts_hidden_work_fixture"]=accepts(Rule.CANDIDATE_TIME,View(),hidden)
    # In the model these independent histories have indistinguishable
    # published fields; one was precomputed, one was produced at expiry.
    out["advisory_preserves_valid_block"]=accepts(Rule.ADVISORY,View(),hidden)
    out["private_work_history_observable"]=False
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2))
