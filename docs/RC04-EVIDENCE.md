# RC04 — Evidence and recovery permission qualification

Combined batch: evidence freshness, distinct source/group checks, contradictory
observations, disconnects, exact parent and accumulated-work binding, explicit
permission expiry and multiple local mining supervisors.

The adapter must supply canonical block identifiers and accumulated work from
validated local chain state; strings here are opaque tokens, not validators.
It must determine source grouping from authenticated connection context, not
peer-provided names. Group diversity cannot prove honest independence or defeat
an eclipse attack. Two groups is an experimental local threshold, not a new
consensus rule. The most recent observation per source supersedes older data;
equal-time contradictions fail closed. Authoritative node awareness of competing
validated headers must persist independently of peer observation expiry.

Permissions are supplied by a separately qualified coin policy. No automatic
issuance or renewal, no permission across restart or changed parent. Monotonic
expiry is a local constraint, never a change to consensus timestamp rules.
The adapter must revoke permission irreversibly on parent change, including
reorgs returning to the old parent, and invalidate stale observations on
connection/session change. It must supply a coherent fresh snapshot before
acquisition and submission. No changes to difficulty or chain selection.

Tests use synthetic observations and independent supervisors, not actual
networked nodes or PoW. Still required: real engine integration, actual
network partition/reorg tests, lock/race review, peer evidence provenance,
user stop semantics, and liveness measurement. Phoenix integration remains
unapproved until qualification evidence is reviewed. All historical targets
and legitimate rewards remain protected.
