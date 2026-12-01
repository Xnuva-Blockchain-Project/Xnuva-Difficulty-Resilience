# RC05 — Pinned shared engine qualification

Mining module 57fbf4ad24149f08f6ff51f7052c195653aabc1f; RandomX foundation
908a466710c252cc7f19563018d0924f24658d5c; underlying Xnuva RandomX
853a3171ece198f60b5125a16dca83d68a8f53c3. These are the Phoenix development pins.

Isolated CMake build uses the actual engine and local OpenSSL Scrypt and
RandomX V2 light-mode hashes. Synthetic permissive targets are fixture-only.
The adapter exercises disconnect/wait/reconnect, independent local proof
recheck, contradictory evidence before submission, engine fault followed by
explicit restart, and cooperative preparation cancellation. Existing pinned
engine and RandomX full-memory/cancellation/vector tests run separately within
the same CTest inventory. No network traffic or coin daemon is involved.

This does NOT qualify production full-memory cancellation with the resilience
adapter, automatic restart orchestration, actual blockchain forks or chainwork,
or an Aurzola node adapter. No network target, wallet, consensus or deployment
change. CI results must be verified before describing this batch as passed.
