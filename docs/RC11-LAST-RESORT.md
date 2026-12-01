# RC11 — Last-resort circuit-breaker review

Five AND conditions: >=8x stable hash-power estimate, >=16x stable
required difficulty, conditional mean next-block interval >24h at the
preceding stable rate, three contiguous disjoint elevated-work windows,
and documented exhaustion of applicable ordinary protections. Reject
unverified, stale, future or discontinuous evidence. Three windows and
300s maximum observation age are additional research choices, not
production policy. Sustained growth suppresses review only while that
assessment remains supported by current evidence.

Use target+1 for exact work ratios and rational arithmetic. The wait
estimate assumes independent uniform hashes at a specified rate; it
does not predict when a block will arrive. It is conditional on a
return to baseline, not a claim that power will depart. A review after
difficulty escalation cannot lower an already required target.

All inputs are offline fixtures; the chain-verification, ordinary-measures
and sustained-growth flags are adapter contracts, not independently
validated facts. Observation windows are distinct, not proof of
independent miners. The policy cannot distinguish indistinguishable
aggregate traces. Sudden legitimate adoption can still cause a review
before sustained growth is established. A fully stale chain may not
supply fresh high-work windows, so this is preventative review, not a
replacement for stale-tip recovery. Repeated review calls do not
execute any pause; actual cooldown/rearm and private-chain safety
are unresolved and require separate qualification.

No global pause, mining authority, target modification, consensus
change or live network access. RC01–RC10 remain independent.
