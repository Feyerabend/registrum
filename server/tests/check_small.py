"""Check the server against the books on many small records.

The server reads stability, attack and the effective record off maxima (Vol. IV Lemma 4.1,
Thm 4.6). Here those readings are compared with the definitions themselves: every linearisation
of the relevant past is replayed with Volume II's effect (the vendored engine) and the act is
tested for performability. On top of that, four results are checked on every record:

  Thm 5.5   the effective record does not depend on the linearisation used in the cascade
  Cor 7.2   an attend changes no residue
  Prop 7.1  an act that removes a residue on a pair has every maximal writer of it in its past
  Prop 7.4  over a past that holds a pair residue with a maximal give-up, a give-up of the pair
            settles nothing: it is refused, or written and struck

Records are built by random walks over three authors, two objects and one content, with a
declared model of the world, so that nothing is left depending on V.  Run from server/:
    python3 tests/check_small.py [records] [length] [seed]
"""
from __future__ import annotations

import copy
import random
import re
import sys
from collections import Counter

sys.path.insert(0, ".")
from registrum.core import FROM_ABSENCE, NIL, Record  # noqa: E402
from registrum.orc import acts as OA  # noqa: E402
from registrum.service import Service, build  # noqa: E402

AUTHORS, OBJS, CONS = ["a", "b", "c"], ["x", "y"], ["p"]
LICS = ["CLO[W]", "CLO[rho]"]
CAP = 3000  # linearisations per check; beyond this the check is skipped and counted


def linearisations(rec: Record, Q):
    """All linear extensions of the causal order restricted to Q (generator)."""
    Q = sorted(Q)
    pred = {e: {j for j in Q if rec.less(j, e)} for e in Q}

    def go(done, rest):
        if not rest:
            yield list(done)
            return
        for e in rest:
            if pred[e] <= set(done):
                yield from go(done + [e], [r for r in rest if r != e])
    return go([], Q)


def performed(act, pos, st):
    """Def. 5.1; for the 'no' about a content, Prop. 21.1 (i) read literally: no object bears it."""
    if act.kind == FROM_ABSENCE and any(c == act.deposits[0][1] and w != NIL for w, c in st.rho):
        return False
    return OA.performable(Record._remap(act, pos), st)


def oracle_fails(rec: Record, act, Q, model, stats):
    """Def. 3.1 / 4.5 read literally: does `act` fail after some linearisation of Q?"""
    if any(c not in Q for c in act.cites):
        return True
    for k, L in enumerate(linearisations(rec, Q)):
        if k >= CAP:
            stats["skipped (too many linearisations)"] += 1
            return None
        st, pos = rec.replay(L, model)
        if not performed(act, pos, st):
            return True
    return False


def random_spec(rng, n):
    a = rng.choice(AUTHORS)
    k = rng.choice(["register", "register", "give_up", "give_up", "infer_from_absence", "eliminate_from_absence",
                    "withdraw", "reestablish", "attend", "attend"])
    if k == "attend":
        return {"kind": "attend", "author": a, "entry": rng.randrange(n)} if n else None
    if k in ("withdraw", "reestablish"):
        return {"kind": k, "author": a, "licence": rng.choice(LICS)}
    if k == "eliminate_from_absence":
        return {"kind": k, "author": a, "content": rng.choice(CONS)}
    return {"kind": k, "author": a, "object": rng.choice(OBJS), "content": rng.choice(CONS)}


def residue_map(svc):
    kept, _ = svc.rec.effective()
    return set(svc.rec.residue(kept)), kept


def main(records=400, length=7, seed=20261215):
    rng = random.Random(seed)
    stats, fails = Counter(), []

    def fail(name, detail):
        fails.append((name, detail))

    for r in range(records):
        V = {c: rng.sample(OBJS, rng.randint(0, len(OBJS))) for c in CONS}
        svc = Service(W=set(OBJS) | set(AUTHORS), V=V)
        model = svc.rec.model()
        tries = 0
        while len(svc.rec.items) < length and tries < 60:
            tries += 1
            spec = random_spec(rng, len(svc.rec.items))
            if spec is None:
                continue
            before, _ = residue_map(svc)
            act = build(dict(spec))
            # Prop. 7.4, before writing: a give-up over a past holding a pair residue
            # whose maximal writers include a give-up is refused.
            if spec["kind"] == "give_up":
                past = svc.rec.past_of(spec["author"])
                p = (spec["object"], act.gives_up[0][1])
                if svc.rec.pair_verdict(p, past) == "residue":
                    W = [w for w in svc.rec.maximal(i for i in past
                         if p in svc.rec.items[i].act.deposits or p in svc.rec.items[i].act.gives_up)]
                    if any(svc.rec.items[w].act.gives_up for w in W):
                        stats["Prop 7.4 cases"] += 1
            res = svc.act(dict(spec))
            if not res.get("recorded"):
                if spec["kind"] == "give_up" and "residue" in str(res):
                    stats["Prop 7.4 refusals seen"] += 1
                continue
            e = len(svc.rec.items) - 1
            after, _ = residue_map(svc)
            if spec["kind"] == "attend":
                stats["attends"] += 1
                if after - before:
                    fail("Cor 7.2", (r, e, before, after))
            qty = lambda S: {s.split(":")[0]: s for s in S}  # noqa: E731
            qa = qty(after)
            for q, gone in qty(before).items():
                if q in qa:
                    continue
                m = re.search(r"maximal writers \[([\d, ]+)\]", gone)
                if m:
                    stats["residues removed"] += 1
                    W = {int(x) for x in m.group(1).split(",")}
                    pair = None
                    for w in W:
                        a_w = svc.rec.items[w].act
                        pair = (a_w.deposits + a_w.gives_up)[0]
                    d = lambda i: (pair in svc.rec.items[i].act.deposits) - (pair in svc.rec.items[i].act.gives_up)  # noqa: E731
                    # Prop. 7.1: the act stands above the side it overrules
                    overruled = {w for w in W if d(w) != d(e)} if d(e) else W
                    if e not in residue_map(svc)[1]:
                        # the act is itself struck, and takes a writer with it: the residue goes
                        # from the effective record without being settled by a kept act
                        stats["residues removed by a struck act"] += 1
                    elif overruled <= svc.rec.items[e].down:
                        stats["residues settled from above"] += 1
                    else:
                        fail("Prop 7.1", (r, e, gone, sorted(svc.rec.items[e].down)))
        # Prop. 7.4, probed: every author tries a give-up of every pair on a copy.
        for a in AUTHORS:
            past = svc.rec.past_of(a)
            for x in OBJS:
                for c in CONS:
                    p = (x, c)
                    if svc.rec.pair_verdict(p, past) != "residue":
                        continue
                    Ws = svc.rec.maximal(i for i in past if p in svc.rec.items[i].act.deposits
                                         or p in svc.rec.items[i].act.gives_up)
                    if not any(svc.rec.items[w].act.gives_up for w in Ws):
                        continue
                    stats["Prop 7.4 cases"] += 1
                    probe = copy.deepcopy(svc)
                    res = probe.act({"kind": "give_up", "author": a, "object": x, "content": c})
                    if not res.get("recorded"):
                        stats["Prop 7.4: refused"] += 1
                    elif not res["entry"].get("kept"):
                        stats["Prop 7.4: written and struck"] += 1
                    else:
                        fail("Prop 7.4", (r, a, p, Ws))
        rec = svc.rec
        n = len(rec.items)
        stats["entries"] += n
        # Thm 4.6: stability read off maxima equals the definition.
        for f in range(n):
            o = oracle_fails(rec, rec.items[f].act, rec.items[f].down, model, stats)
            s, _ = rec.stable(f)
            stats["stability checks"] += 1
            stats[f"unstable by definition: {o}"] += 1
            if o is not None and (s != "no") != o:
                fail("Thm 4.6", (r, f, s, o))
        # Def. 3.1 by Lemma 4.1: attack read off maxima equals the definition.
        for f in range(n):
            att = {e for e, _, _ in rec.attackers(f)}
            for e in range(n):
                if not rec.concurrent(e, f):
                    continue
                K = rec.items[f].down | rec.items[e].down | {e}
                o = oracle_fails(rec, rec.items[f].act, K, model, stats)
                stats["attack checks"] += 1
                stats[f"attacks by definition: {o}"] += 1
                if o is not None and (e in att) != o:
                    fail("Def 3.1", (r, e, f, e in att, o))
        # Def. 5.2 from the definitions: A0 by the oracle, then the cascade by the oracle.
        kept, _ = rec.effective()
        unst = {f for f in range(n) if oracle_fails(rec, rec.items[f].act, rec.items[f].down, model, stats)}
        attacked = {f for f in range(n) for e in range(n) if rec.concurrent(e, f) and oracle_fails(
            rec, rec.items[f].act, rec.items[f].down | rec.items[e].down | {e}, model, stats)}
        K0: set = set()
        for f in range(n):
            if f in unst or f in attacked:
                continue
            if not oracle_fails(rec, rec.items[f].act, rec.items[f].down & K0, model, stats):
                K0.add(f)
        stats["effective records"] += 1
        if K0 != kept:
            fail("Def 5.2", (r, sorted(kept), sorted(K0)))
        # Thm 5.5: the cascade in another linearisation gives the same kept set.
        A0 = [f for f in range(n) if rec.stable(f)[0] == "no" and not rec.attackers(f)]
        for k, L in enumerate(linearisations(rec, A0)):
            if k >= 50:
                break
            K2: set = set()
            for f in L:
                if rec.can_fail(rec.items[f].act, rec.items[f].down & K2)[0] == "no":
                    K2.add(f)
            stats["cascade orders"] += 1
            if K2 != kept:
                fail("Thm 5.5", (r, L, sorted(kept), sorted(K2)))
                break
        stats["struck"] += n - len(kept)
        stats["residue at end"] += len(residue_map(svc)[0])
    print(dict(stats))
    if fails:
        print(f"{len(fails)} FAILED")
        for name, d in fails[:20]:
            print(" ", name, d)
    else:
        print("all held")
    return 1 if fails else 0


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]]
    sys.exit(main(*a))
