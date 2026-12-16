"""Checks of the proofs in limited-licence-proofs.md.

An observation outside the four volumes; not part of the server. Every claim that the proofs read
off maximal writers is compared here with a replay of every order. The replay does not use maximal
writers: `states(Q)` is the set of all states that some linearisation of Q ends in, built up one
last entry at a time.

The records mix the broad licences (CLO[W] underwriting CLO[rho]) with the limited ones, one for
each content, so that the two are tested together.

Run from registrum/:  python3 observations/limited_licence_proofs.py
"""
from __future__ import annotations

import itertools
import random
from collections import Counter

OBJ, CON = "xy", "pq"
LICS = ("W", "rho") + tuple(CON)          # a content names its own limited licence
READS_BROAD, READS_LIMITED = ("no_broad",), ("no", "none")


class Rec:
    def __init__(self, V, reg0=frozenset(), default=False):
        self.V, self.reg0, self.default = V, frozenset(reg0), default
        self.E, self.down, self.wr, self.memo = [], [], [], {}

    # ---- replay
    def start(self):
        return self.reg0, (None,) * len(LICS)

    def step(self, st, i):
        reg, lic = set(st[0]), list(st[1])
        for q, v in self.wr[i]:
            if isinstance(q, tuple):
                (reg.add if v else reg.discard)(q)
            else:
                lic[LICS.index(q)] = v
        return frozenset(reg), tuple(lic)

    def states(self, Q):
        Q = frozenset(Q)
        if not Q:
            return frozenset([self.start()])
        if Q not in self.memo:
            tops = [e for e in Q if not any(e in self.down[j] for j in Q)]
            self.memo[Q] = frozenset(self.step(s, e) for e in tops for s in self.states(Q - {e}))
        return self.memo[Q]

    def live(self, l, st):
        own = st[1][LICS.index(l)]
        if l in CON:
            return self.default if own is None else own
        return own is not False and (l == "W" or self.live("W", st))

    def ok(self, e, st):
        _, k, x, c, _ = e
        if k == "give_up":
            return (x, c) in st[0]
        if k == "no":
            return self.live(c, st) and (x, c) not in st[0]
        if k == "none":
            return self.live(c, st) and all((w, c) not in st[0] for w in OBJ)
        if k == "no_broad":
            return self.live("rho", st) and (x, c) not in st[0]
        return True

    def ok_after(self, f, Q):
        return all(self.ok(self.E[f], s) for s in self.states(Q))

    # ---- writing
    def past(self, a, cites):
        out = set()
        for j in [i for i, e in enumerate(self.E) if e[0] == a] + list(cites):
            out |= {j} | self.down[j]
        return frozenset(out)

    def bears(self, e, sts):
        """Bearings, if they are the same after every state in sts (rule (L))."""
        _, k, x, c, _ = e
        out = []
        if k in ("claim", "drop"):
            out.append((c, k == "claim"))
        if k == "register":
            if all((x, c) not in r for r, _ in sts):
                out.append((c, False))
            if all(all(p[0] != x for p in r) for r, _ in sts):
                out.append(("W", False))
        if k == "give_up":
            if (x, c) in self.V:
                out += [(c, False), ("rho", False)]
            if all(all(p[0] != x for p in r - {(x, c)}) for r, _ in sts):
                out.append(("W", False))
        return out

    def write(self, a, k, x=None, c=None, cites=()):
        e, d = (a, k, x, c, tuple(cites)), self.past(a, cites)
        if not any(self.ok(e, s) for s in self.states(d)):
            return None                     # an act some order of its past allows may be written
        w = self.bears(e, self.states(d))
        if k in ("register", "give_up"):
            w.append(((x, c), k == "register"))
        self.E.append(e), self.down.append(d), self.wr.append(w)
        return len(self.E) - 1

    def conc(self, i, j):
        return i != j and i not in self.down[j] and j not in self.down[i]

    # ---- Volume IV's definitions, by replay
    def stable(self, f):
        return self.ok_after(f, self.down[f])

    def attackers(self, f):
        return [e for e in range(len(self.E)) if self.conc(e, f)
                and not self.ok_after(f, self.down[f] | self.down[e] | {e})]

    def keepable(self, f, S):
        return all(c in S for c in self.E[f][4]) and self.ok_after(f, self.down[f] & S)

    def effective(self):
        A0 = {f for f in range(len(self.E)) if self.stable(f) and not self.attackers(f)}
        A = frozenset()
        for f in sorted(A0):
            if self.keepable(f, A):
                A |= {f}
        return A0, A

    # ---- what the proofs read off maximal writers
    def maxw(self, q, Q):
        X = {i: v for i in Q for p, v in self.wr[i] if p == q}
        return {i: v for i, v in X.items() if not any(i in self.down[j] for j in X)}

    def values(self, c, Q):
        m = set(self.maxw(c, Q).values())
        return m or {self.default}


def grow(rng, n, default=False):
    V = {(x, p) for x in OBJ for p in CON if rng.random() < .5}
    r = Rec(V, [(x, p) for x in OBJ for p in CON if rng.random() < .15], default)
    for _ in range(60):
        if len(r.E) >= n:
            break
        a = rng.choice("abc")
        k = rng.choice("register register give_up give_up claim claim drop no no none no_broad broad attend attend".split())
        if k == "attend":
            if r.E:
                r.write(a, k, cites=[rng.randrange(len(r.E))])
        elif k == "broad":
            e = (a, "broad", None, None, ())
            d = r.past(a, ())
            r.E.append(e), r.down.append(d), r.wr.append([(rng.choice(["W", "rho"]), rng.random() < .8)])
        else:
            r.write(a, k, rng.choice(OBJ), rng.choice("pqq"))
    return r


def prefixes(r):
    N = len(r.E)
    for m in range(1 << N):
        P = frozenset(i for i in range(N) if m >> i & 1)
        if all(r.down[i] <= P for i in P):
            yield P


def check(seed, count, n, default=False, slow=True):
    rng, c = random.Random(seed), Counter()
    for _ in range(count):
        r = grow(rng, n, default)
        N = frozenset(range(len(r.E)))
        c["records"] += 1
        c["entries"] += len(N)
        A0, A = r.effective()
        downs = list(prefixes(r))

        # 1. settled: every value the licence can end with is read off the maximal writers
        for Q in downs + [A]:
            for p in CON:
                got = {r.live(p, s) for s in r.states(Q)}
                c["1 settled: comparisons"] += 1
                c["1 settled: DIFFER"] += got != r.values(p, Q)

        # 2. pairwise attack suffices
        for f in N:
            bad = any(not r.ok_after(f, P) for P in downs if r.down[f] <= P and f not in P and not any(f in r.down[j] for j in P))
            c["2 pairwise: verdicts"] += 1
            c["2 pairwise: acts that fail in some order"] += bad
            c["2 pairwise: DIFFER"] += bad != (f not in A0)

        # 3. every order of the effective record is a history
        for m in range(1 << len(A)):
            P = frozenset(f for i, f in enumerate(sorted(A)) if m >> i & 1)
            if all(r.down[i] & A <= P for i in P):
                for f in A - P:
                    if r.down[f] & A <= P:
                        c["3 history: steps"] += 1
                        c["3 history: FAIL"] += not (r.ok_after(f, P) and all(x in P for x in r.E[f][4]))

        # 4. one set, and only one, answers the condition of Thm 5.5
        if slow:
            hits = 0
            for k in range(len(A0) + 1):
                for S in map(frozenset, itertools.combinations(sorted(A0), k)):
                    hits += all((f in S) == r.keepable(f, S) for f in A0)
            c["4 uniqueness: records"] += 1
            c["4 uniqueness: NOT EXACTLY ONE"] += hits != 1

        # 5. a stable limited 'no' is attacked just when something unseen withdraws CLO[phi]
        #    or deposits a pair it reads
        for f in N:
            a, k, x, p, _ = r.E[f]
            if k in READS_LIMITED and r.stable(f):
                reads = {(x, p)} if k == "no" else {(w, p) for w in OBJ}
                unseen = [z for z in N if r.conc(z, f) and any(
                    (q == p and not v) or (q in reads and v) for q, v in r.wr[z])]
                at = r.attackers(f)
                c["5 locality: stable limited 'no's"] += 1
                c["5 locality: of these attacked"] += bool(at)
                c["5 locality: DIFFER"] += bool(unseen) != bool(at)
                c["5 locality: attacker without such an entry in it or below it: FAIL"] += any(
                    not any(z in r.down[e] | {e} for z in unseen) for e in at)

        # 6. resolution, and 7. who can resolve
        for p in CON:
            if r.values(p, A) != {True, False}:
                continue
            c["6 residues of CLO[phi] over the effective record"] += 1
            mx = r.maxw(p, A)
            for T in itertools.chain.from_iterable(itertools.combinations(sorted(A), k) for k in (1, 2)):
                dn = frozenset(T) | frozenset().union(*(r.down[t] for t in T))
                if not dn <= A:
                    continue
                for v in (True, False):
                    g = len(r.E)
                    r.E.append(("new", "claim" if v else "drop", None, p, ())), r.down.append(dn), r.wr.append([(p, v)])
                    Q = A | {g}
                    above = all(m in dn for m, w in mx.items() if w != v)
                    got = {r.live(p, s) for s in r.states(Q)}
                    c["6 resolution: acts tried"] += 1
                    c["6 resolution: settle"] += got == {v}
                    c["6 resolution: DIFFER"] += (got == {v}) != above or (not above and len(got) != 2)
                    c["7 resolver not kept: FAIL"] += g not in r.effective()[1]
                    r.E.pop(), r.down.pop(), r.wr.pop()
                    r.memo = {k2: s for k2, s in r.memo.items() if g not in k2}

        # 8. the verdicts (L) changes, against bearings read off the prefix
        for p in CON:
            own = r.values(p, N)
            if len(own) == 2:
                continue
            st, last, first = r.start(), None, {}
            for i in sorted(N):
                e = r.E[i]
                w = [v for q, v in (r.bears(e, [st]) if e[1] != "broad" else []) if q == p]
                if w:
                    last = (i, w[0])
                first[i] = bool(w)
                st = r.step(st, i)
            old = default if last is None else last[1]
            new = next(iter(own))
            c["8 decided licences"] += 1
            if old != new:
                mine = {i for i in N if any(q == p for q, _ in r.wr[i])}
                if not new and last is not None:
                    c["8 changed, shape I"] += 1
                    c["8 shape I without a rediscovery above: FAIL"] += not any(
                        i not in first or not first[i] and last[0] in r.down[i] for i in mine)
                elif new and last is not None and last[0] not in mine:
                    c["8 changed, shape III"] += 1
                else:
                    c["8 changed, no such shape"] += 1

        # 9. knowing the verdict over one's past: the gap is covered
        for f in N:
            a, _, _, p, cites = r.E[f]
            D = r.down[f]
            seen, todo = set(), [j for j in D if r.E[j][0] == a]      # own entries, closed under citation
            while todo:
                j = todo.pop()
                if j not in seen:
                    seen.add(j)
                    todo += r.E[j][4]
            seen |= set(cites)                                        # and what f cites (Vol. IV §6.1)
            gap = sorted(D - seen)
            if p is None:
                p = "p"
            if len(gap) > 4 or len(r.values(p, D)) == 2:
                continue
            covered = all(any(g in r.down[s] and any(q == p for q, _ in r.wr[s]) for s in seen) for g in gap)
            save, verdicts = list(r.wr), set()
            for w in itertools.product((None, True, False), repeat=len(gap)):
                for g, v in zip(gap, w):
                    r.wr[g] = [] if v is None else [(p, v)]
                verdicts.add(frozenset(r.values(p, D)))
            r.wr = save
            c["9 knowledge: settled reads"] += 1
            c["9 knowledge: gap not empty"] += bool(gap)
            c["9 knowledge: DIFFER"] += (len(verdicts) == 1) != covered
    return c


def witnesses():
    # shape I: B claims without having seen A's registration; C, above the claim, registers the same
    r = Rec(V={("x", "p")})
    r.write("a", "register", "x", "p")
    b = r.write("b", "claim", c="p")
    r.write("c", "attend", cites=[b])
    r.write("c", "register", "x", "p")
    assert r.values("p", range(4)) == {False}
    # shape III: A registers; B sees it, gives it up (it is false) and claims; A, not seeing, registers again
    s = Rec(V=set())
    a = s.write("a", "register", "x", "p")
    s.write("b", "attend", cites=[a])
    s.write("b", "give_up", "x", "p")
    s.write("b", "claim", c="p")
    s.write("a", "register", "x", "p")
    assert s.values("p", range(5)) == {True}

    # neither licence strikes all that the other strikes
    def both(V, reg0, act):
        r = Rec(V, reg0)
        r.write("a", "claim", c="p")
        l, b = r.write("a", "no", "x", "p"), r.write("a", "no_broad", "x", "p")
        r.write("b", *act)
        _, A = r.effective()
        return l in A, b in A
    assert both({("y", "q")}, [], ("register", "y", "q")) == (True, False)
    assert both({("y", "p")}, [("y", "q")], ("register", "y", "p")) == (False, True)
    print("witnesses: shape I, shape III, and one record each way where only one of the two 'no's falls")


if __name__ == "__main__":
    witnesses()
    for seed, count, n, default, slow in ((1, 3000, 6, False, True), (2, 1500, 8, False, False), (3, 1500, 6, True, False)):
        print(f"-- seed {seed}: {count} records of up to {n} entries; before any claim the licence is {'live' if default else 'dead'}")
        for k, v in sorted(check(seed, count, n, default, slow).items()):
            print(f"{k}: {v}")
