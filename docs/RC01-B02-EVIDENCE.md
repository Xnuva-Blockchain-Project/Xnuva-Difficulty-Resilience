# RC01 B02 — Qualification evidence, 1 December 2026

Priority: critical Phoenix release gate. No change to difficulty algorithm or
consensus authorised. Module qualification precedes integration.

Candidate b086ef6f892939a4c7f1718ad55f028eff756b6a.
[GitHub Actions run 17](https://github.com/Xnuva-Blockchain-Project/Xnuva-Difficulty-Resilience/actions/runs/46656286585): all eight jobs passed (GCC/Clang release, debug and UBSan; Python 3.10 and 3.12). Python 3.12 log confirms nine tests passed.

## Liveness measurements (not release qualification)

32 deterministic seeds per scenario, seven-day horizon, legacy target reference,
synthetic relative hash rates, exponential work budgets. Results from Python
3.12 job 142673531761:

| Scenario | Observed gap >24h | Pending gap >24h at horizon |
|---|---:|---:|
| Steady | 0/32 | 0/32 |
| Single surge and withdrawal | 32/32 | 30/32 |
| Repeated surge and withdrawal | 32/32 | 32/32 |
| Intermittent | 0/32 | 0/32 |
| Zero hash power | 32/32 | 32/32 |

No block-cap termination. Repeated-surge maximum observed gap 601159.695 seconds
(censored at horizon); maximum required relative difficulty 96149.129.
These are synthetic scenarios, not forecasts or evidence of attacker identity.

Green CI verifies test execution, not acceptable chain liveness. This evidence
demonstrates a material limitation of the unchanged legacy target rule under
the model. A readiness controller cannot remove the required proof-of-work.
Do not represent the current module as resolving this limitation or as fully
qualified. Production HOLD remains in force. Alternative difficulty rules are
offline research only; any change requires separate explicit approval.

Next: implement and qualify actual worker lifecycle, bounded backoff, stale-work
invalidation, trusted snapshot adapter and network partition/reorg behavior.
Review measured honest hash capacity and practical liveness requirements;
do not silently weaken release gates. No live nodes involved.
