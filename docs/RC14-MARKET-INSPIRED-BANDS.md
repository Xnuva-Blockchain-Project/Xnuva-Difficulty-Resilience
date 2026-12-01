# RC14 — Market-inspired mining volatility bands

Research references: https://www.nyse.com/trade/trading-information
and https://www.luldplan.com/. Borrow graduated thresholds, moving
reference bands and persistence, not exchange authority or trading hours.

Two references: preceding short-term observations and preceding stable
regime. Reciprocal bands 2x/4x/8x and 1/2,1/4,1/8 classify deviations.
The short reference detects immediate deviations; the stable reference
requires three disjoint consecutive windows. All RC11 conditions still
apply to emergency review; downside warnings prioritize ordinary recovery.
A band alone never triggers suspension. RC12 is unchanged.

Compare hypothetical symmetric 7/13/20 percent bands (not exact exchange
rules) and reciprocal bands in 1,920 synthetic three-window trials:
five scenarios, three observation sizes, 128 paired seeds. Gamma noise
models independent proof arrivals at fixed work per observation, with
known reference rates. This optimistic model excludes actual retarget
feedback, clock/propagation uncertainty, private work and baseline error.
It cannot distinguish sustained legitimate adoption from concentrated
power at identical aggregate rates. RC09 adaptive baseline is not wired
to this prototype; adapter must establish preceding reference provenance,
freshness and reset on reorg. No production thresholds selected.

RC13 run 46671052658: 62 Python tests passed on 3.12; both research jobs
and all six compiler jobs passed. Local deadline model disagreed in six
of nine receipt cases; parent-time gate stalled indefinitely in fixture;
candidate timestamp could not establish when work was done. No global
enforcement candidate approved. No changes to difficulty, consensus,
live nodes or earlier independent resilience gates.
