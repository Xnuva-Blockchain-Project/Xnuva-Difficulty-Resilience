# RC08 initial results — additive protection research

Evidence: GitHub Actions run 46662825876, Python 3.12 job 142696671753.
18 Python tests passed; 1,440 trials across five scenarios, nine modes and
32 paired seeds, seven simulated days. Legacy retarget unchanged.

| Scenario | Mode | Mean CPU blocks | >24h gap trials | Worst relative required difficulty |
|---|---|---:|---:|---:|
| Single burst | none | 8.78125 | 32/32 | 96149.1293 |
| Single burst | all 300s | 1190.25 | 0/32 | 40.2998 |
| Single burst | all 900s | 1190.03125 | 0/32 | 40.2998 |
| Single burst | all 1800s | 1185.59375 | 0/32 | 40.2998 |
| Single burst | all 3600s | 1174.8125 | 0/32 | 40.2998 |
| Repeated bursts | none | 8.78125 | 32/32 | 96149.1293 |
| Repeated bursts | all 1800s | 1145.8125 | 0/32 | 65.2120 |
| Persistent dominance | none | 8.65625 | 0/32 | 1974246.4326 |
| Persistent dominance | all 1800s | 8.65625 | 0/32 | 1362400.3608 |
| Recurring hourly surges | none | 8.75 | 0/32 | 528386.2293 |
| Recurring hourly surges | all 1800s | 11 | 0/32 | 272662.1548 |

CPU-only pauses leave single-burst CPU block counts and stall exposure
unchanged at every tested duration. Persistent domination remains
unresolved even under ideal global coordination. Frequent surges remain
difficult. Do not treat zero long gaps as adequate CPU reward access.

All global-pause outcomes assume all miners stop and no private work is
performed. No tested mechanism enforces this assumption. No release gate
has passed for a circuit breaker. No production parameter is selected.

## Additive architecture requirement

RC08 is additive to existing readiness, recovery lifecycle, worker
cancellation, peer evidence, inherited stale-tip peer discovery,
resource management and engine compatibility protections. Those controls
remain independent and retain precedence. A circuit breaker must never
override user stop, chain identity, proof checks, validation, evidence
requirements, bounded recovery permission, or existing network settings.
No changes to legacy difficulty, production consensus or live networks
are authorized. A local defensive warning can be researched without
restricting valid block admission. A network-wide pause needs separate
consensus design and explicit approval.

Next research: adversarial noncompliance, variable burst durations,
false triggers, continued power through reset, and compounded repeated
pauses. Simulate persistent noncooperation explicitly; do not interpret
cooperative scenarios as network enforcement. Compare actual CPU rewards
and long gaps to the unchanged baseline. Keep the production resilience
qualification on its separate track.
