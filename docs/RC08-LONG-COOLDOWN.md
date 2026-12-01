# RC08 extension — Multi-day cooling-off sensitivity

Investigate the user's proposal that a predictable temporary interruption
could be preferable to an uncontrolled weeks/months-long mining stall.

Compare 30 minutes, 24h, 48h, 72h and seven days against unrestricted
mining. Five scenarios, eleven configurations, 32 seeds, 30-day horizon
(1,760 trials). Report actual CPU blocks, reward share, peak required
difficulty, total interruption exposure, and right-censored gaps.
Retain all existing resilience layers.

Assume competing miners leave after 180 seconds, one day or three days,
or never leave. These are exogenous sensitivity assumptions, not measured
miner behaviour or a model of economic deterrence. The all-miner pause
assumes perfect compliance and no private work. The CPU-only pause leaves
the competitor unrestricted. Neither demonstrates enforceable global
cooling-off. Persistent power is a mandatory negative control. No change
to original retarget arithmetic or live code.

A timed pause cannot lower the already required next-block target;
difficulty changes only under existing block-dependent rules. An
independent stale-tip admission gate may also block otherwise valid local
mining. Do not confuse those two causes.

Even a favourable outcome is research only. A network-enforced pause
requires explicit consensus design, deterministic timing and adversarial
private-chain analysis; local clock-based rejection can split the chain.
Reject designs that allow unbounded denial of service, repeated coercive
pauses, or merely assume an attacker becomes discouraged. Multi-day
planned inactivity itself has wallet, payment and availability costs.

No selection of production cooldown, no deployment, no consensus change.
