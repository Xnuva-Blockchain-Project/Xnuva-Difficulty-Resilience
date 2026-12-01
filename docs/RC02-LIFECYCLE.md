# RC02 — Local recovery lifecycle prototype

A serialized supervisor extends RC01 with explicit intent, parent/job binding,
cancellation-and-join acknowledgement, a fresh submission gate and bounded
exponential retry delays (1–32 seconds). It never starts mining without user
intent or changes difficulty. The caller must join the old worker before
starting another. A previously offered template may be retried only after
join and fresh validation; the adapter owns unique attempt IDs and filters
late events.

This is a decision layer, not a real asynchronous mining worker implementation.
The adapter must serialize calls, deliver exactly one failure event per failed
attempt, filter stale notifications, provide coherent current snapshots and
unique job IDs, acknowledge join only when the worker is actually stopped,
and enforce the coin's validation rules at submission. The adapter must avoid
unbounded calls or waits; the backoff caps retry frequency, not recovery time.
Retry timers use monotonic time. Freshness of peer evidence and actual
cancellation latency, shutdown, race handling and network convergence remain
unqualified. No changes to Phoenix or production nodes. No release approval.
