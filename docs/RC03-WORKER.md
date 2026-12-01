# RC03 — Isolated cooperative worker qualification

C++20 jthread ownership prototype, exercised with real threads and mock work,
64 cancellation/restart cycles, duplicate start rejection, injected exception,
completion, changed parent and explicit stop through the lifecycle policy.
No coin daemon, wallet, network connection or hash engine is used.

Owner calls must be serialized. Tasks must honor stop tokens, return within
bounded time, and never call owner methods. Cancellation requests do not
forcibly terminate a noncooperative task; join can block. Actual Scrypt and
RandomX preparation/hash cancellation, resource bounds, race testing and
trusted network snapshot integration are still outstanding. A passing mock
worker test does not prove production worker recovery or network liveness.
No changes to targets, consensus, Phoenix or live nodes.
