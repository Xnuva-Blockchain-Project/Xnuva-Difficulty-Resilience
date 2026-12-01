# RC13 — Distributed enforcement feasibility (offline)

Owner rule: the circuit breaker is the last resort. Do not change historical
difficulty or existing valid-block admission. RC12's bounded local schedule
is not a distributed consensus protocol.

Model four conceptual approaches: advisory-only, rejection by local receipt
deadline, rejection by frozen parent time, and rejection by candidate time.
Replay clock offsets, trigger receipt delays and a mixed legacy/upgraded
population. The same locally valid candidate can receive different decisions
under receipt-based rules. A parent-time gate can deadlock when no new block
can advance the anchor. Candidate time is not proof of when hash work was
performed; a privately prepared candidate can be indistinguishable from
one prepared after expiry. This is a counterexample model with assumed
otherwise-valid blocks, not actual network partition or private-chain mining.
Legacy mismatches show a compatibility risk, not a measured chain split.

Any rule that rejects previously valid blocks requires separate consensus
review, coordinated forward-only activation and reorg/partition tests.
A local pause cannot prevent an unrestricted external miner from mining.
Peer majority voting does not resolve this in a permissionless network:
peer identities are not independent operators or consensus voting weight.

The only approach in this batch compatible by construction with existing
validity is advisory-only. Do not interpret its pass as prevention of
difficulty escalation. No enforceable global pause selected. No activation.
Keep RC01–RC12 and independent operational recovery intact. For a future
design, require proof of deterministic validation, progress when chain time
stops, private-work resistance, bounded repeat-trigger exposure, mixed-version
activation safety, and sustained CPU accessibility under noncooperation.
If these cannot be demonstrated, keep network-wide suspension disabled.

## Owner priority clarification — 1 December 2026

Reinforce Aurzola Phoenix and the reusable resilience architecture rather
than redesigning obsolete ERA miners or making universal legacy-miner
compliance a prerequisite for advisory research. Continue independent,
consensus-preserving operational and stale-tip recovery during the legacy
Scrypt period. Preserve historical chain continuity and balances, original
difficulty rules and existing validation. The planned RandomX transition
requires its own coordinated activation and qualification; it is not an
assumption that existing Scrypt difficulties will recover automatically.

The circuit breaker remains an additional last-resort mechanism, never
a substitute for ordinary protection or recovery. Legacy noncompliance
is a known limitation of any voluntary pause, not a reason to retrofit
old software. Continue research on the upgraded architecture, but do not
relax deterministic consensus, compatibility or no-unintended-fork gates
for any future enforcement proposal. No production suspension or new
consensus rule authorized by this clarification.
