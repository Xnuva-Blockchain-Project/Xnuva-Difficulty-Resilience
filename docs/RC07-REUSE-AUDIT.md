# RC07 — Existing core reuse audit

Source reviewed: Aurzola c3188c212d59bc2c02d021ee39f39773b6f899a1.
This checkpoint extracts an advisory pure network policy; no source in
Aurzola is changed or removed. No production integration is authorised.

- src/net_processing.cpp: TipMayBeStale uses local time since last tip update
  greater than three target spacings and no blocks in flight. The first call
  initializes its last-update timestamp. CheckForStaleTipAndEvictPeers checks
  loading, network active and automatic outbound mode. Its 10-minute stale
  check and 45-second extra-peer eviction scheduler remain core-owned.
- src/test/denialofservice_tests.cpp already tests stale-tip extra outbound
  discovery and eviction. Reuse these tests in the later integrated build.
- src/net.h owns connection manager and extra outbound controls. Do not
  duplicate or bypass peer limits, eviction, address management or user
  network settings. Fixed-connect nodes need separate operational testing.
- src/validation.cpp owns IBD, validation and fork warnings. Do not move these
  consensus-adjacent responsibilities into the controller.
- src/node/cpu_mining.cpp owns template/seed/target acquisition and proof
  submission. Existing NativeAdapter must be the integration point, not a
  second competing mining engine. Review cs_main/connman lock ordering.
- src/chain_identity_security.h contains exact incident-parent exception;
  retain as coin-owned policy, default-off and separately qualified.
- src/node/miner.cpp owns block assembly and final local gating.

New network_policy.h adapts the inherited Bitcoin Core decision predicates
with MIT attribution and overflow-safe elapsed-time comparison. The adapter
must supply the elapsed local tip-update interval (not header timestamp),
and must preserve first-use initialization and existing scheduler semantics.
The helper is advisory only. It does not independently discover peers,
authorize recovery mining, or guarantee globally consistent chain views.

Source: https://github.com/Xnuva-Blockchain-Project/Aurzola/blob/c3188c212d59bc2c02d021ee39f39773b6f899a1/aurzola-core/src/net_processing.cpp

No full core function is transplanted. Upstream Monero and Bitcoin Cash
research remains a reference, not source adoption. Difficulty changes remain
prohibited. Independent integrated testing remains mandatory.
