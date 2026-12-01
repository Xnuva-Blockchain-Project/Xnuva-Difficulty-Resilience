# RC09 — Adaptive mining-power anomaly detection (advisory only)

Protect CPU accessibility without imposing a total network hashrate ceiling.
The same aggregate chainwork/time trace may come from a million independent
CPUs or one industrial operator. No hardware identification, identity counts,
address caps, IP restrictions, privileged miner classes or automatic pauses.

The prototype estimates rate from observed validated chainwork increments
and local elapsed time, not advertised miner rates. A rolling median
baseline adapts to moderate growth. An eightfold deviation is an unresolved
surge; six consecutive high observations are treated as a sustained increase
and rebase the profile. A fall to one eighth of a recent elevated peak warns
of a possible liveness problem. Thresholds and window counts are illustrative
research settings only; persistence in observation count is not elapsed time.
A collapse signal is retrospective and cannot prevent an already incurred
difficulty increase. Low-power baseline adaptation needs further study.

Tests cover gradual and abrupt millionfold growth, indistinguishable
industrial traces, temporary surges, sustained power then departure,
invalid inputs and reset. The seeded experiment uses abstract equal-work
windows with gamma noise; it does not simulate real DAA, network latency,
timestamps, private mining, or hardware ownership. The adapter must use
locally verified chainwork, reject discontinuities, reset on reorg and clock
change, and account for observation delay and stale data. Benchmark CPU
capacity may be used for diagnostics only, not a consensus threshold.

RC09 may inform RC08 research; it never authorizes a circuit breaker,
changes a target, blocks a valid block, overrides user stop or replaces
any existing resilience gate. A real network pause remains unapproved.
No Phoenix or live code modifications. Compare signals and false alerts
before any production integration.
