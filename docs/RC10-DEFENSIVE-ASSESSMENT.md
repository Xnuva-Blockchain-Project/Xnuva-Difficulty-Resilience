# RC10 — Unified defensive assessment (prototype)

Additive composition of the existing mining controller, inherited advisory
network policy and RC09 power signals. Mining decisions are exactly those
returned by RC01. Power signals cannot grant or revoke permission to hash,
override a stop, bypass identity or evidence gates, issue recovery permission,
or reject a valid block. Network discovery is advisory and independent of
whether local mining is enabled. The existing peer manager remains responsible
for execution, scheduling, address management and connection limits.

The RC09 Python prototype is not connected to this C++ interface. Its signal
vocabulary is represented explicitly. An eventual adapter must derive signals
from validated observations, bind freshness to the current observation
session and chain, invalidate on reorg or discontinuity and preserve
authoritative core locking and validation. The boolean freshness field is
an adapter contract, not independently authenticated evidence.

RC08 remains a separate offline circuit-breaker experiment. Its results
may inform future research but there is deliberately no callable pause,
block-admission, target change or consensus mechanism here. Noncooperation
results show significant limitations even with small residual competing
power, so a deployable global circuit breaker is not established.

Qualification matrix: 3,072 existing controller combinations crossed with
eight power signals, two freshness states and two discovery states (98,304
checks), plus eight advisory mapping checks. All must preserve the existing
mining policy exactly. No core or live node changed. Real network baseline,
actual signal adapter, integrated regression and sustained operation remain
separate gates.

## Mandatory escalation order — owner directive, 1 December 2026

The circuit breaker is a last resort, additional to all ordinary resilience
methods. Prioritize existing core validation and chain selection, peer
discovery and corroboration, safe template refresh, cooperative worker
recovery, bounded stale-tip recovery where permitted, and adaptive anomaly
assessment. Assess remaining liveness risk and CPU accessibility after
applicable ordinary measures have been attempted or ruled out, using
recorded evidence rather than a single hash-rate threshold.

A high-power observation alone, genuine adoption, or an unverified hardware
or ownership inference must never authorize a pause. Do not delay mandatory
validation, user stop, or other existing safety interlocks while assessing
escalation. The assessment is advisory; no automatic circuit-breaker
execution is authorized. Exhaustion of ordinary measures is necessary but
not sufficient for a network-wide intervention: separately approved and
qualified deterministic consensus rules, bounded interruption, automatic
reset, repeat-trigger abuse resistance, and private-chain analysis would
also be required. If no safe design exists, leave the breaker disabled.
No changes to historical difficulty or live networks.
