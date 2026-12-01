# Xnuva-Difficulty-Resilience
Shared decentralised difficulty adjustment and network resilience framework for the XNUVA Blockchain Project. Designed to withstand extreme hash-power fluctuations, hash hopping, timestamp manipulation and prolonged blockchain inactivity while preserving permissionless mining and historical consensus integrity.

## Research status — 1 December 2026

**Experimental, offline research only. Not production consensus.** Adopted engineering requirements: [GS-MIN-001](https://github.com/Xnuva-Blockchain-Project/Golden-Standard-Modernisation/blob/main/standards/MINING_NETWORK_RESILIENCE.md).

Aurzola is the first intended reference integration. Independent adapters and qualification are required for Denzuve, Duprezo, Sestovi, Asveru and prospective Numoneta. No changes to any live network, PoW algorithm, block history, monetary policy or activation schedule are authorised.

### R01 — Initial research foundation

- `resilience/targets.py`: compact target conversion, Europa legacy two-block retarget reference and parameterised integer ASERT candidate.
- `tests/test_targets.py`: arithmetic boundaries, monotonicity, signed division and reported historical incident retarget replay.
- `resilience/simulate.py`: elapsed-time hash-power burst/withdrawal comparison, expected-work approximation, multiple ASERT half-lives.
- `.github/workflows/research.yml`: automatic Python 3.10/3.12 test and simulation runs.

Run from the repository root:

```sh
python -m unittest discover -s tests -v
python -m resilience.simulate
```

The 65,536-fold difficulty trajectory reported in Q08C/Q08D motivates the research. It is a difficulty ratio, not a measured hash-power ratio; the simulator's 65,536x hash-rate scenario is a synthetic stress input. The historical retarget fixture is operator-reported, not an independently sourced full blockchain fixture.

The ASERT integer formulation follows the [Bitcoin Cash November 2020 specification](https://upgradespecs.bitcoincashnode.org/2020-11-15-asert/), with explicit spacing, half-life and target limit inputs. Neither BCH parameters nor its activation method are selected for project currencies. No floating point in target arithmetic; floating point is used only in the exploratory expected-work simulator. ASERT adjusts using the parent, so it cannot itself remove the cost of the first proof following a complete halt.

### Subsequent research gates

| Stage | Work | Status |
|---|---|---|
| R01 | Reference arithmetic, incident fixture, initial simulation, CI | Committed; execution evidence pending |
| R02 | Independent upstream vectors, stochastic repeated/time-varying hash traces, timestamp bounds, competing chains and work | Open |
| R03 | Comparative ASERT/LWMA/DGW study; predeclared quantitative selection criteria | Open |
| R04 | Separate stale-tip recovery and long-halt protocol analysis, including timestamp abuse | Open |
| R05 | Portable C++ consensus arithmetic, independent parity, per-coin adapters and activation specification | Open |
| R06 | Shared monitoring and treasury health integration under GS-MIN-001 | Open |
| R07 | Adversarial regression, independent legacy parity before activation, release gates and coordinated approval | Open |

No algorithm, parameter set, emergency difficulty rule, production integration or activation is approved. The current simulator does not enforce consensus timestamp rules, model reorgs, sample Poisson arrivals or establish security. A production module must use deterministic checked arithmetic, independently verified vectors and per-currency consensus qualification. Hybrid chains require separate PoS analysis.

Permissionless mining; no operator/IP/address limits, privileged miners or confiscation of valid rewards.

## Phoenix operational resilience — RC01

Owner decision: preserve the original difficulty algorithm and parameters. Try
consensus-neutral operational resilience before considering any more radical
consensus changes. No alternative target rule may be integrated into Phoenix.
The research roadmap above is offline only.

[RC01 controller contract](docs/RC01-CONTROLLER.md) introduces a C++17 local
decision policy and exhaustive 3,072 input-combination test plus transition
checks. The controller defaults to stopped or fail-closed; it cannot manufacture
a recovery permission, choose a chain or alter target/consensus. Explicit user
mining intent is mandatory. Stale-tip recovery requires corroborated current-parent
evidence and a separately qualified recovery permission. Runtime integration and
execution qualification remain open. No public network is changed.
