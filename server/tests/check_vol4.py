"""The server's core against Volume IV's own machine, on the book's random pools.

Volume IV's machine checks (concurrent-iv/machine) compute bearing under (L),
stability, attack and the effective record with their own code, over records
drawn from the book's pools.  This script draws records the same way, writes
each into the server's Record, and compares what the two compute:

  causal past        Record.items[f].down       pomset_check.causal_order
  bearing (L)        Record.items[f].bears      lbear_check.local_bears
  stability          Record.stable              stab_check.exact_unstable
  attack             Record.attackers           lbear_check.attackers_of
  effective record   Record.effective           aes_check.cascade over A0

Both sides stand on the same engine: the server's vendored orc is byte for
byte Volume III's (checked below), and it is put under the name `orc` before
the book's modules are imported, so that one set of classes is in play.

Run from server/:  python3 -I tests/check_vol4.py [runs per pool] [seed]
"""

from __future__ import annotations

import hashlib
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(SERVER, "..", ".."))
VOL4 = os.path.join(ROOT, "concurrent-iv", "machine")

if not (os.path.isdir(VOL4) and os.path.isdir(os.path.join(ROOT, "peopled-iii", "machine"))):
    print("skipped: needs the machines of vols III and IV beside this repository")
    raise SystemExit(0)
VOL3 = os.path.join(ROOT, "peopled-iii", "machine", "orc")
sys.path.insert(0, SERVER)

import registrum.orc as ORC  # noqa: E402
from registrum.orc import acts, grammar, licence, liveness, state, views  # noqa: E402,F401

for name, digest in ORC.SHA256.items():
    with open(os.path.join(VOL3, name), "rb") as fh:
        if hashlib.sha256(fh.read()).hexdigest() != digest:
            sys.exit(f"Volume III's orc/{name} differs from the server's copy: compare engines first")
sys.modules["orc"] = ORC
for m in ("acts", "grammar", "licence", "liveness", "state", "views"):
    sys.modules[f"orc.{m}"] = getattr(ORC, m)

sys.path.insert(0, VOL4)
import aes_check as ac  # noqa: E402
import beta_check as bc  # noqa: E402
import bpath_check as b  # noqa: E402
import lbear_check as lb  # noqa: E402
import pomset_check as pc  # noqa: E402
import stab_check as sc  # noqa: E402

from registrum.core import Record, Refused  # noqa: E402

POOLS = ("smal", "smal+attending", "bred+attending",
         # stab_check's pools, where instability occurs (Vol. IV app. A, mc-exact)
         "beta ingen smal+attending", "beta ingen bred+attending")


def generate(rng, pool):
    if pool.startswith("beta "):
        _, mode, name = pool.split(" ")
        s0, A, G, _V = bc.generate_beta(rng, name, 12, mode)
        return s0, A, G
    return b.generate_local(rng, pool, 12)


def server_record(s0, book_acts):
    rec = Record(W=s0.model.W, V=dict(s0.model.V))
    for k, a in enumerate(book_acts):
        try:
            rec.append(a, {"kind": a.kind, "author": a.author})
        except Refused as e:
            return rec, (k, str(e))
    return rec, None


def exhaustive_fails(rec, f, e):
    """Def. 3.1 read literally: does f fail after some linearisation of K?"""
    from registrum.orc import acts as OA
    K = set(rec.items[f].down) | set(rec.items[e].down) | {e}
    model = rec.model()
    idx = sorted(K)

    def ext(done, left):
        if not left:
            yield list(done)
            return
        for x in sorted(left):
            if not any(rec.less(y, x) for y in left if y != x):
                done.append(x)
                yield from ext(done, left - {x})
                done.pop()

    for L in ext([], set(idx)):
        st, pos = rec.replay(L, model)
        if not OA.performable(Record._remap(rec.items[f].act, pos), st):
            return True
    return False


def run(rng, pool, runs, C, ex):
    for _ in range(runs):
        b.LB = None
        sc._cache.clear()
        s0, A, G = generate(rng, pool)
        n = len(A)
        less = pc.causal_order(G)
        down = [{i for i in range(n) if less[i][f]} for f in range(n)]
        LBl = lb.local_bears(s0, A, down)
        b.LB = LBl
        sc._cache.clear()
        att = lb.attackers_of(s0, A, less, down, rng)
        unst = [ac.unstable(s0, A, f, down[f], less) for f in range(n)]
        A0 = {f for f in range(n) if not att[f] and not unst[f]}
        kept_book = ac.cascade(s0, A, less, A0)

        C[pool, "records"] += 1
        C[pool, "entries"] += n
        rec, refused = server_record(s0, A)
        if refused and pool.startswith("beta "):
            # generate_beta draws each act over Volume III's view, not over the causal
            # past (beta_check, an exploration path of Vol. IV): an act performable over
            # the view may not be over the past. Not comparable; counted apart.
            C[pool, "records not comparable (act drawn over Vol. III's view)"] += 1
            continue
        if refused:
            C[pool, "server refused an act the book's generator drew"] += 1
            ex.setdefault((pool, "refused"), (A, refused))
            continue
        for f in range(n):
            it = rec.items[f]
            if set(it.down) != down[f]:
                C[pool, "causal past differs"] += 1
                ex.setdefault((pool, "down"), (A, f, sorted(it.down), sorted(down[f])))
            if set(it.bears) != set(LBl[f]):
                C[pool, "bearing differs"] += 1
                ex.setdefault((pool, "bears"), (A, f, it.bears, LBl[f]))
            s_unst = rec.stable(f)[0] != "no"
            if s_unst != unst[f]:
                C[pool, "stability differs"] += 1
                ex.setdefault((pool, "stable"), (A, f, rec.stable(f), unst[f]))
            s_att = {e for e, _r, _w in rec.attackers(f)}
            if s_att != att[f]:
                # The book's attack test samples linearisations ("en undre skattning av ∃",
                # bpath_check.attacked_somewhere). An attacker it misses is settled here by
                # replaying every linearisation of K = down f ∪ down e ∪ {e} (Def. 3.1).
                extra = s_att - att[f]
                if att[f] <= s_att and all(exhaustive_fails(rec, f, e) for e in extra):
                    C[pool, "attackers the book's sample missed (all confirmed)"] += len(extra)
                else:
                    C[pool, "attackers differ"] += 1
                    ex.setdefault((pool, "attack"), (A, f, sorted(s_att), sorted(att[f])))
            C[pool, "entries compared"] += 1
            C[pool, "attacks (book)"] += len(att[f])
            C[pool, "unstable (book)"] += unst[f]
        kept_server, _ = rec.effective()
        if set(kept_server) != kept_book:
            C[pool, "effective record differs"] += 1
            ex.setdefault((pool, "effective"), (A, sorted(kept_server), sorted(kept_book)))
        C[pool, "struck (book)"] += n - len(kept_book)


def main():
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261215
    rng = random.Random(seed)
    C, ex = Counter(), {}
    for pool in POOLS:
        run(rng, pool, runs, C, ex)
    for pool in POOLS:
        print(f"== {pool}")
        for (p, k), v in sorted(C.items()):
            if p == pool:
                print(f"   {k:55s} {v}")
    for k, v in ex.items():
        print("\nexample", k)
        for x in v:
            print("  ", x)
    bad = [k for (_p, k) in C if "differ" in k or "refused" in k]
    print("\n" + ("all agree" if not bad else "DIFFERENCES: " + ", ".join(sorted(set(bad)))))


if __name__ == "__main__":
    main()
