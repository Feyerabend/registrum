"""A licence limited to one content: a sketch, tested on small cases.

This is an observation outside the four volumes. It is not part of the server and changes nothing
in it. See limited-licence.md.

  CLO[phi]   whatever phi is true of is registered under phi.

  - It is not given. It is dead until an author claims it (the opposite default to Def. 2.2's, and
    the same as an authority's, Vol. II Def. 17.2).
  - Nothing underwrites it and it underwrites nothing.
  - An entry withdraws it by saying so, by registering an object under phi that was not registered
    so over the entry's own past, or by giving up a pair x<phi> that is true.

Run from registrum/:  python3 observations/limited_licence.py
"""
from __future__ import annotations

import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

NIL = "0"


# ---------------------------------------------------------------- 1. models

def models():
    """All 4,096 models with three objects and two contents: what is true (V), what is registered."""
    W, C = range(3), range(2)
    pairs = [(w, c) for w in W for c in C]
    subsets = [frozenset(p for i, p in enumerate(pairs) if m >> i & 1) for m in range(64)]
    n = Counter()
    for V, reg in itertools.product(subsets, subsets):
        n["models"] += 1
        lim = {c: all((w, c) in reg for w in W if (w, c) in V) for c in C}
        rho = V <= reg
        dom = all(any((w, c) in reg for c in C) for w in W)
        assert rho == all(lim.values())
        for c in C:
            absent = [w for w in W if (w, c) not in reg]
            right = all((w, c) not in V for w in absent)
            assert right == lim[c]              # every 'no' on c is right exactly when CLO[c] is true
            if lim[c]:
                n["(model, content) with the limited licence true"] += 1
                n["  of these, CLO[rho] false"] += not rho
                n["  of these, CLO[W] false"] += not dom
                n["  of these, CLO[rho] or CLO[W] false"] += not (rho and dom)
    return n


# ---------------------------------------------------------------- 2. records

class Rec:
    """Entries (author, kind, x, phi, cites) in a partial order, read as Volume IV reads it."""

    def __init__(self, V):
        self.V, self.E, self.down, self.bear = V, [], [], []

    def past(self, a, cites=()):
        out = set()
        for j in [i for i, e in enumerate(self.E) if e[0] == a] + list(cites):
            out |= {j} | self.down[j]
        return frozenset(out)

    def lins(self, Q):
        Q = sorted(Q)

        def go(done, rest):
            if not rest:
                yield done
            for e in rest:
                if not any(j in self.down[e] for j in rest):
                    yield from go(done + [e], [r for r in rest if r != e])
        return go([], Q)

    def state(self, order):
        reg, lic = set(), {}
        for i in order:
            _, k, x, c, _ = self.E[i]
            if k == "register":
                reg.add((x, c))
            elif k == "give_up":
                reg.discard((x, c))
            elif k == "none":
                reg.add((NIL, c))
            if self.bear[i] is not None:
                lic[c] = self.bear[i]
        return reg, lic

    @staticmethod
    def ok(e, st):
        reg, lic = st
        _, k, x, c, _ = e
        if k == "give_up":
            return (x, c) in reg
        if k == "no":
            return lic.get(c, False) and (x, c) not in reg
        if k == "none":
            return lic.get(c, False) and not any(d == c and w != NIL for w, d in reg)
        return True

    def bearing(self, e, down):
        """Fixed at writing, over the entry's own past, after every linearisation of it (rule (L))."""
        _, k, x, c, _ = e
        if k == "claim":
            return True
        if k == "drop":
            return False
        if k == "register" and all((x, c) not in self.state(L)[0] for L in self.lins(down)):
            return False
        if k == "give_up" and (x, c) in self.V:
            return False
        return None

    def write(self, a, k, x=None, c=None, cites=()):
        e, d = (a, k, x, c, tuple(cites)), self.past(a, cites)
        if not self.ok(e, self.state(sorted(d))):
            return False
        b = self.bearing(e, d)
        self.E.append(e), self.down.append(d), self.bear.append(b)
        return True

    def conc(self, i, j):
        return i != j and i not in self.down[j] and j not in self.down[i]

    # read off the latest writers (Vol. IV Lemma 4.1)
    def fails(self, f, Q):
        Q = [i for i in Q]
        _, k, x, c, _ = self.E[f]
        mx = lambda S: [i for i in S if not any(i in self.down[j] for j in S)]  # noqa: E731
        pair = lambda p: {self.E[m][1] != "give_up" for m in mx(  # noqa: E731
            [i for i in Q if self.E[i][1] in ("register", "give_up") and self.E[i][2:4] == p])}
        if k == "give_up":
            return pair((x, c)) != {True}
        if k in ("no", "none"):
            if {self.bear[m] for m in mx([i for i in Q if self.bear[i] is not None and self.E[i][3] == c])} != {True}:
                return True
            ps = [(x, c)] if k == "no" else {e[2:4] for e in self.E if e[1] == "register" and e[3] == c}
            return any(True in pair(p) for p in ps)
        return False

    def attackers(self, f):
        return [e for e in range(len(self.E)) if self.conc(e, f)
                and self.fails(f, self.down[f] | self.down[e] | {e})]

    def effective(self):
        A0 = [f for f in range(len(self.E)) if not self.fails(f, self.down[f]) and not self.attackers(f)]
        kept = set()
        for f in A0:
            if not self.fails(f, self.down[f] & kept) and all(c in kept for c in self.E[f][4]):
                kept.add(f)
        return kept


def records(n=1500, length=6, seed=1):
    rng, c = random.Random(seed), Counter()
    for _ in range(n):
        V = {(x, p) for x in "xy" for p in "pq" if rng.random() < .5}
        r = Rec(V)
        for _ in range(40):
            if len(r.E) >= length:
                break
            a = rng.choice("abc")
            k = rng.choice(["register", "register", "give_up", "claim", "claim", "no", "no", "none", "drop", "attend"])
            if k == "attend":
                if r.E:
                    r.write(a, "attend", cites=[rng.randrange(len(r.E))])
            else:
                r.write(a, k, rng.choice("xy") if k in ("register", "give_up", "no") else None, rng.choice("pqq"))
        N = range(len(r.E))
        c["records"] += 1
        c["entries"] += len(r.E)
        # an act is performable after every order the record leaves open, just when it is stable and unattacked
        bad = set()
        for L in r.lins(N):
            for i, f in enumerate(L):
                if f not in bad and not r.ok(r.E[f], r.state(L[:i])):
                    bad.add(f)
        for f in N:
            mine = r.fails(f, r.down[f]) or bool(r.attackers(f))
            c["verdicts compared"] += 1
            c["verdicts that differ"] += mine != (f in bad)
            c["'no's"] += r.E[f][1] in ("no", "none")
            if r.E[f][1] in ("no", "none"):
                own = r.fails(f, r.down[f])  # not settled over its own past: by Def. 3.1 anything unseen attacks it
                for e in r.attackers(f):
                    about = r.E[e][3] == r.E[f][3] or any(r.E[j][3] == r.E[f][3] for j in r.down[e])
                    c["attacks on a 'no'"] += 1
                    c["attacks by an entry with nothing on the content in it or below it"] += not about
                    c["  of these, on a 'no' stable over its own past"] += not about and not own
        kept = r.effective()
        c["struck"] += len(r.E) - len(kept)
        c["effective records with an order in which some act fails"] += any(
            not r.ok(r.E[f], r.state(L[:i])) for L in r.lins(kept) for i, f in enumerate(L))
    return c


# ---------------------------------------------------------------- 3. the saved trials

def trials():
    """Each 'no' of the trials, with the licence it names replaced by one limited to its content,
    claimed by the same author just before. Which unseen entries would strike it?"""
    sys.path.insert(0, str(Path("server").resolve()))
    from registrum.core import REG, UNREG
    from registrum.service import Service
    for f in sorted(Path("trials/records").glob("*.json")):
        S = Service()
        for x in json.loads(f.read_text())["specs"]:
            S.act(dict(x))
        R = S.rec
        kept, _ = R.effective()
        for i, it in enumerate(R.items):
            if it.spec["kind"] != "infer_from_absence":
                continue
            phi = it.act.presupposes_unregistered[0][1]
            lim = [j for j in range(len(R.items)) if R.concurrent(i, j) and any(
                p[1] == phi and p[0] != NIL and R.pair_verdict(p, R.items[j].down) == UNREG for p in R.items[j].act.deposits)]
            giv = [j for j in range(len(R.items)) if R.concurrent(i, j) and any(p[1] == phi for p in R.items[j].act.gives_up)]
            full = [j for j, _, _ in R.attackers(i)]
            print(f"  {f.stem:9} {it.act.author} 'no' to {it.spec['object']}<{phi}>: {'kept' if i in kept else 'struck'}; "
                  f"broad licence: {len(full)} attackers; limited: {[R.items[j].act.author + ' ' + '/'.join('<'.join(p)+'>' for p in R.items[j].act.deposits) for j in lim]}"
                  f"{' ; unseen give-ups under it: ' + str(len(giv)) if giv else ''}")


if __name__ == "__main__":
    for k, v in models().items():
        print(f"{k}: {v}")
    for s, L in ((1, 6), (2, 6), (3, 7), (4, 8)):
        print(f"-- random records, seed {s}, length {L}")
        for k, v in records(seed=s, length=L).items():
            print(f"{k}: {v}")
    print("-- the trials")
    trials()
