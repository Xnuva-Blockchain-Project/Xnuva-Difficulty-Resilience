# RC17 — Statistical confidence for advisory warnings

RC16 GitHub run 46674175495: 81 Python tests passed on 3.12, both
Python research jobs and six compiler jobs passed. Short-surge reviews
before burst end 15/32; sudden adoption 9/32 and gradual adoption 2/32
reviewed. Ordinary warning rate 32/32. The earlier peak-before-risk
metric can include pre-event warnings and is not a clean preventive
detection measurement.

RC17 uses a counting-process likelihood ratio under an ideal known
constant baseline, with time-varying predictable exposure integrated
from the unchanged legacy target. Scan 10/30/60/300-second intervals
and four fixed alternative rate multipliers. A finite-horizon union
bound sets an illustrative 1% per-trace family-wise warning budget
under the ideal null. This bound assumes correct intensity, predictable
targets and no adaptive selection outside the declared scan. It does
not apply automatically to estimated baselines, delayed or batched
receipts, mining correlations, or rolling indefinite monitoring.

Six scenarios, 32 paired seeds, 192 six-hour trials. Report pre-event
warnings separately and require strictly post-event observation for
the pre-risk and before-burst-end metrics. Event labels are used
only in reporting. A warning identifies statistical deviation, not
operator intent or hardware. An identical aggregate process remains
indistinguishable regardless of ownership. No new review/activation
path; RC11 remains separate and mandatory. No pause is executed.

The baseline remains a known fixture, not the production adaptive
estimate. The target feedback model uses synthetic accepted work
without full consensus, timing, network delay or private forks.
No changes to live code, difficulty rules or existing independent
resilience gates. Compare false warning counts and timely detections
before selecting any production advisory parameters.
