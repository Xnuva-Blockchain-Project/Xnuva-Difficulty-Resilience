# RC12 — Adaptive cooling-off and repeat-request limits

Offline schedule model driven by RC11 review, not an actual miner pause.
Candidate durations: 30 minutes if conditional baseline wait <=7 days,
24h if <=30 days, 72h otherwise. Each simulated deadline is immutable.
Require seven full days without a modeled pause after expiry, and fresh
RC11 windows entirely after that rearm point before another schedule.
This conservatively bounds any rolling seven-day scheduled exposure
to 72h (in one uninterrupted model session).

Durations and rearm period are research choices, not approved parameters.
Tests cover exact duration boundaries, last-resort precedence, fixed
expiry, fresh evidence, clock regression and repeated requests. Replay
six 30-day traces, including minute-by-minute review requests and
sustained growth. These traces test scheduling bounds only, not chain
liveness or actual CPU rewards. The maximum scheduled exposure is not a
bound on actual blockchain outages: excessive difficulty may remain.
Neither ordinary mining recovery nor the original algorithm changes.

The in-memory model does not address restart persistence, distributed
time agreement, reorgs, malicious private work, global enforcement,
or whether cooling-off discourages a miner. A fresh model instance
must not be treated as a safe way to rearm a production breaker. Local
scheduling does not authorize valid-block rejection. Never wire this
model to the miner or consensus. No live changes; all existing controls
remain independent. If a safe enforceable design cannot be established,
leave the network-wide breaker disabled.
