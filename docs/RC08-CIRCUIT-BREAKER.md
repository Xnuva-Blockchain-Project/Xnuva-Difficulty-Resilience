# RC08 — Timed circuit breaker (offline research only)

User objective: protect ordinary CPU miners from the post-burst difficulty
cliff without changing the existing legacy difficulty algorithm. This is a
research proposal, not authorisation of any new consensus rules.

## Experiment

Compare unrestricted mining with fixed cooling-off periods of 5, 15, 30
and 60 minutes. Automatically resume on expiry. Use four observed completed
block intervals averaging at most 60 seconds as an illustrative trigger
(one fifth of Aurzola's normal 300-second target); clear the observation
window on triggering and never extend an active pause. No parameter has
been approved for deployment.

Five scenarios, 32 paired seeds per scenario, seven days per run:
ordinary CPU mining, incident-like 180-second surge, repeated surges,
persistent high power, and recurring hourly surges. High rate is 65,536
times baseline aggregate CPU rate. This is a stylized stress input,
not a measured estimate of the incident miner's actual capacity.
Measure CPU block count, CPU share of equal-subsidy rewards, competing
block count, required difficulty, completed/censored gaps, pause count
and time. No fees, maturity, wallet accounting or actual proof computation.

Two interpretations must be evaluated separately:
- CPU-only pause: competing miners are unrestricted. Compatible with
  unchanged consensus but may actively disadvantage ordinary miners.
- Idealized global pause: ALL miners stop and no one mines privately.
  This assumes perfectly coordinated compliance, which is not a property
  of permissionless PoW. It is an optimistic experiment, not a deployable
  design. A real block-admission pause would be a consensus change even
  with identical target arithmetic. Local clocks cannot enforce it safely.

The original legacy retarget function is called unchanged. The already
required target cannot fall solely because a timer expires. Any change in
later targets is due to changed modeled accepted-block timestamps.

## Evaluation and decision gates

Reject a candidate if it harms normal CPU rewards, reduces CPU absolute
block count, increases unacceptable stall exposure, or relies on private
mining being impossible. Reward share alone is not success. Test false
triggers, repeated triggering and persistent domination. The experiment
does not model private branches, forged timestamps, adversarial publication,
network delay or real consensus enforcement. These require a separate
protocol analysis before any candidate could be considered.

No node, core, wallet, live chain, activation or production policy modified.
No operator/IP limits, privileged miners or central pause/resume authority.
Do not integrate the experiment into Phoenix. Report negative outcomes.
