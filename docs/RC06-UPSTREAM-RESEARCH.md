# RC06 — Upstream research and independent network baseline

1 December 2026. Preserve Phoenix difficulty algorithm and parameters.
The following public sources are design/test references, not imported code.

| Source | Applicable finding | Proposed action |
|---|---|---|
| [Bitcoin Core stale-tip peer discovery (0.15.1)](https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-0.15.1.md) | Additional outbound peer when tip appears stale | Audit inherited peer discovery before adding duplicate logic |
| [Bitcoin Core network processing](https://github.com/bitcoin/bitcoin/blob/master/src/net_processing.cpp) | Existing stale-tip/peer eviction logic | Qualify against inactive networks; do not let mere peer count authorize recovery |
| [Bitcoin Core pruning/reorg tests](https://github.com/bitcoin/bitcoin/blob/master/test/functional/feature_pruning.py) | Isolated partitions and repeated reconnect/reorg scenarios | Adapt test methodology using actual Aurzola regtest proofs |
| [Monero miner](https://github.com/monero-project/monero/blob/master/src/cryptonote_basic/miner.cpp) | Template retrieval and miner lifecycle | Study safe retry and cancellation; do not transplant CryptoNote consensus |
| [Bitcoin Cash ASERT specification](https://bitcoin-cash-node.gitlab.io/bchn-sw/bitcoincash-upgrade-specifications/2020-11-15-asert/) and [difficulty comparator](https://github.com/jtoomim/difficulty/tree/comparator) | Difficulty oscillation motivated a consensus upgrade | Offline reference only; no new target rule in Phoenix |
| [DigiByte chain parameters](https://github.com/digibyte/digibyte/blob/master/src/chainparams.cpp) | Multi-algorithm consensus | Offline comparative research only |

Review licence, exact revision, provenance and compatibility before any code
reuse. No upstream source code imported in this checkpoint. No claim that
existing upstream solutions eliminate high-difficulty stalls without changing
consensus.

The pinned Aurzola candidate c3188c212d59bc2c02d021ee39f39773b6f899a1 already
contains inherited feature_maxtipage.py, mining_getblocktemplate_longpoll.py
and rpc_getchaintips.py. The latter includes Bitcoin-specific hand-solved
headers; do not assume they satisfy contextual Scrypt/RandomX proofs.
RC06 baseline instead uses the coin's own regtest generation RPC to produce
valid competing histories, then verifies real P2P convergence and restart.
The resilience module is NOT linked into this baseline; adapter integration
and re-execution against the integrated candidate are separate mandatory gates.
