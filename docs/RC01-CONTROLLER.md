# RC01 — Consensus-neutral resilience controller

Phoenix preserves historical difficulty rules and parameters. This module is a local
mining decision policy, not a consensus implementation. The existing research
arithmetic and simulations remain offline only.

The wallet or headless miner owns user intent. Explicit Stop always wins. The
coin adapter owns the snapshot, obtains coherent chain state under appropriate
locks, and supplies independently corroborated exact-parent/chainwork evidence.
Unknown and conflicting evidence are distinct. Mere peer count, elapsed time,
or advertised height cannot prove corroboration. Peers may collude; corroboration
is a local safety signal, not proof of global chain uniqueness.

A recovery permission is coin-owned, bounded, current-parent-specific and
separately qualified. The controller cannot create a permission, modify IBD,
change nBits, choose a chain, bypass validation, or switch PoW. The current
Aurzola incident candidate has an explicit default-off recovery option; this
controller does not silently enable it.

The adapter must re-read the snapshot before template acquisition, after lengthy
preparation, before submission and on tip/network changes. A stale template is
discarded. Ordinary consensus validation and highest-valid-work chain selection
remain authoritative. Recovery permissions must expire or become inapplicable
when the parent changes. No fixed timeout or retry can guarantee proof discovery.

RC01 is a header-only C++17 prototype and exhaustive policy truth-table test.
It does not yet connect to the wallet, capture peer evidence, manage threads,
cancel hashing, implement retry backoff or reconcile rewards. These are RC02+
integration gates. Tests of input combinations do not prove real peer evidence,
network convergence, race freedom or mainnet recovery.

Build locally (no node or chain required):

    c++ -std=c++17 -Wall -Wextra -Werror -Iinclude tests/controller_test.cpp -o /tmp/resilience-controller-test
    /tmp/resilience-controller-test

Next: implement trusted-input adapter and cancellation/retry lifecycle on a
separate development branch, test independently on disposable networks with
partitions, higher-work announcements, competing blocks, changing parent,
worker failures and reconnects. No consensus or live deployment change.
