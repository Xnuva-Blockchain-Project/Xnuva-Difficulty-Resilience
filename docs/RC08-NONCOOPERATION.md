# RC08 extension — Partial compliance and recurring protection

2,688 additional 30-day simulation trials: four high-power scenarios,
21 configurations (unrestricted baseline plus four cooldowns at each
of five noncompliance fractions), 32 paired seeds. During a pause,
participating CPU miners stop and the competing cohort retains 0%, 1%,
10%, 50% or 100% of its modeled rate on the public chain. At expiry,
all modeled rates revert to the scenario schedule. Persistent power
therefore tests an immediate return after every reset.

Zero noncompliance reproduces the optimistic all-miner halt; full
noncompliance reproduces the CPU-only pause. Both equivalences are
regression tested. Partial compliance is a sensitivity assumption, not
an enforceable policy. These experiments do not simulate private-chain
work or a new block-admission rule. Existing consensus remains unchanged.

Measure absolute CPU rewards, competing rewards, pause burden, repeated
activation, difficulty and long gaps. Do not infer attacker intent or
economic deterrence from exogenous departure times. No parameter is
approved for production. No deployment, network operations, changes
to historical difficulty or changes to the existing resilience layers.

A credible future network-wide rule would require separately authorized
consensus design and proof that the mechanism cannot be used to impose
unbounded outages or divergent clock-dependent validation. If these
requirements cannot be met, reject network-wide enforcement.
