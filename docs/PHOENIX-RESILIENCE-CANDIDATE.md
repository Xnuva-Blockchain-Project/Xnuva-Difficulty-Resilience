# Phoenix resilience candidate — RC18 selection

Owner decision, 1 December 2026: consolidate the best demonstrated mix
rather than indefinitely tune the emergency breaker. Pareto-inspired
objective: preserve permissionless access for legitimate miners at all
power levels while improving operational reliability and diagnostics.
Do not claim economic Pareto optimality: rewards, participation costs,
and liveness under real adversarial conditions have not been measured.

## Selected architecture

| Component | Candidate treatment |
|---|---|
| RC01–RC04 | Retain independent local readiness, lifecycle, cooperative worker cancellation and corroborated recovery evidence |
| RC05 | Retain pinned engine qualification |
| RC06 | Require independent real-node baseline before integration acceptance |
| RC07 | Retain inherited stale-tip peer discovery; no duplicate peer scheduler |
| RC09/RC09B | Adaptive up/down baseline and advisory regime classification; validate input provenance |
| RC10 | Compose independent assessments without altering mining permissions |
| RC14 | Reciprocal 2x/4x/8x and 1/2,1/4,1/8 bands as descriptive severity, not triggers |
| RC17 | Preferred research warning detector; 10/30/60/300s horizons, known-baseline assumptions |
| RC08, RC11, RC12 | Retain offline emergency review and cooldown research; no executable pause |
| RC13 | Preserve negative enforcement findings; reject unsafe clock and chain-time gates |

Do not combine every historical experimental alarm into a new OR trigger.
RC16's raw 10s work alarm is not selected: 32/32 normal traces warned.
RC17 replaces that raw alarm in the proposed advisory architecture.
Use RC14 bands to contextualize statistically supported warnings;
do not treat a band or statistical deviation as proof of wrongdoing.
RC09 and RC17 are separate research implementations; live C++ signal
integration, adaptive reference calibration and validation are open.
No production warning parameters or claims of independently qualified
combined detection are implied.

## Evidence and tradeoffs

Exact research baseline de4b57ea8c77c860bf449bea95a92ad85743edb2,
GitHub Actions run 46675210242 (#160): all nine jobs successful,
87 Python tests on each of 3.10/3.12, six C++ configurations, pinned
engine job successful. RC17 192 synthetic traces: normal 0/32 warnings;
short and long surges 32/32 each detected before end; earliest warning
10s; zero warnings before the conditional 24h-risk threshold in either
surge scenario. Sudden and gradual adoption 32/32 each warned. These
are advisory observations, not suspensions or demonstrated prevention.
The model cannot distinguish identical aggregate mining histories.

Hard constraints outrank improvements in a simulated warning metric:
no previously valid block rejected, no target changes, no privileged
operators, no identity/address/IP caps, no hardware registration,
no automatic pause, no new consensus. No claim that local recovery
lowers a locked next-block target. Do not retroactively change rewards.

## Integration acceptance (not yet passed)

1. Pin this module candidate and verified dependencies; confirm exact
   Phoenix source and existing mining/validation ownership.
2. Qualify actual independent isolated nodes and coherent chain snapshots,
   lifecycle and evidence freshness; do not duplicate core validation.
3. Implement or qualify advisory adapter separately; use authoritative
   validated chainwork and monotonic receipt observations, invalidate on
   reorg/session discontinuity, explicitly label uncertain baseline.
4. Confirm observational parity and no new restriction on valid mining
   across high/low power, reorg, restart, network faults and legacy Scrypt
   before the planned RandomX activation.
5. Complete full Phoenix regression inventory, real network block and wallet/
   treasury accounting, recovery and 24–48h sustained-operation gates
   under GS-MIN-001 before production. No live rollout by this selection.

Circuit breaker remains last resort, disabled in production. RC13 found
no safe distributed enforcement design. Keep research available but do
not make that unresolved design a reason to retrofit old ERA software
or block work on ordinary operational protections. Any new consensus
mechanism requires separate owner approval and full qualification.

Aurzola first; other project currencies require independently qualified
adapters and their own chain parameters and activation policies.
