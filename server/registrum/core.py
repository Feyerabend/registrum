"""A partially ordered record, read as Volume IV reads it.

Everything an act *is* and *does* comes from the books' own engine, orc
(Volumes II and III), unchanged: the act descriptions, Definition 5.1
(performable), Definition 3.1 with 4.1-4.2 (effect), Definition 2.2 (live).
This module adds only what Volume IV adds, and nothing Volume IV does not:

  causal order    Vol. IV Ch. 1: the transitive closure of an author's own
                  earlier entries and what an entry cites.
  (L)             Vol. IV Ch. 2: an entry's bearing is computed by the
                  second volume's effect from the replay of its causal past,
                  is what it bears after *every* linearisation of that past,
                  and is fixed in the entry when it is written.
  settled         Vol. IV Ch. 4: Lemma 4.1, Cor. 4.2 (pairs), Thm 4.4
                  (closure licences), Cor. 4.3 (authorities).
  stable          Vol. IV Def. 4.5, decided by Thm 4.6.
  attack          Vol. IV Def. 3.1.
  effective rec.  Vol. IV Def. 5.2 (rejection with cascade).
  residue         Vol. IV Thm 5.11.

No consequence relation is computed anywhere. What is computed is whether
an act can be performed, whether a quantity is settled, and what is kept.

THE WORLD. A server holds the register and the record. It does not hold W or
V. W is taken to be the object terms the record names (every registration
presupposes its object is in W, and the server cannot check it); authors are
objects too, since a peopled state's authors are members of W (Vol. II Def.
17.1). V is not known. One computation of Volume II reads V: giving up a pair
whose object is in V(content) exhibits a counterexample to the closure
assumption about rho (Vol. II Prop. 10.3). Without a declared V that bearing
is unknowable here, and it is carried as a *possible* bearing: every verdict
that turns on it is reported as depending on V. With a declared model (used
for the books' worked examples) it is computed exactly.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field, replace
from typing import Iterable, Optional

from . import content as ct
from .orc import acts as A  # noqa: E402
from .orc.licence import CLO_C, CLO_RHO, CLO_V, CLO_W, Authority, Closure, Licence, Semantic  # noqa: E402
from .orc.state import COUNTEREXAMPLE, NIL, WITHDRAWING, Crossing, Model, State  # noqa: E402

LICENCES = {"CLO[W]": CLO_W, "CLO[rho]": CLO_RHO, "CLO[C]": CLO_C, "CLO[V]": CLO_V}
CAP_V = 10  # possible bearings enumerated before giving up and saying "depends on V"

LIVE, DEAD, UNDECIDED, DEPENDS_V = "live", "dead", "undecided", "depends on V"
REG, UNREG, RESIDUE = "registered", "unregistered", "residue"


class Refused(Exception):
    """The act cannot be performed: it is not recorded."""


FROM_ABSENCE = "eliminate from absence"


def eliminate_from_absence(a: str, phi: str) -> A.Act:
    """Vol. II Ch. 21, "answers no": register ∅⟨phi⟩, the crossing made on the closure
    assumption about rho. It presupposes that no object bears phi (Prop. 21.1 (i)) and nothing
    else. The engine's descriptions name pairs, and this one speaks of every object, so the
    pairs are filled in from the record each time they are read (`Record.described`)."""
    return A.Act(FROM_ABSENCE, a, deposits=((NIL, phi),), crossings=(Crossing(f"nothing is <{phi}>", CLO_RHO),))


@dataclass
class Item:
    idx: int
    act: A.Act
    spec: dict
    down: frozenset[int]
    bears: tuple = ()
    maybe: tuple = ()  # bearings that turn on V, which the server cannot see


@dataclass
class Record:
    W: Optional[frozenset] = None  # declared model, for worked examples only
    V: Optional[dict] = None
    items: list[Item] = field(default_factory=list)

    # ------------------------------------------------------------ order

    def share(self, a: str) -> list[int]:
        return [i.idx for i in self.items if i.act.author == a]

    def past_of(self, author: str, cites: Iterable[int] = ()) -> frozenset[int]:
        """The causal past of a new entry by `author` citing `cites`."""
        out: set[int] = set()
        for j in list(self.share(author)) + list(cites):
            out.add(j)
            out |= self.items[j].down
        return frozenset(out)

    def less(self, i: int, j: int) -> bool:
        return i in self.items[j].down

    def concurrent(self, i: int, j: int) -> bool:
        return i != j and not self.less(i, j) and not self.less(j, i)

    def maximal(self, S: Iterable[int]) -> list[int]:
        S = list(S)
        return [x for x in S if not any(self.less(x, y) for y in S)]

    # ------------------------------------------------------------ the model

    def model(self, extra: Optional[A.Act] = None) -> Model:
        objs, cons = set(), set()
        acts = [i.act for i in self.items] + ([extra] if extra else [])
        for a in acts:
            if a.author:
                objs.add(a.author)
            for (w, c) in a.deposits + a.gives_up + a.presupposes_registered + a.presupposes_unregistered:
                if w != NIL:
                    objs.add(w)
                cons.add(c)
            if a.undertakes:
                objs.add(a.undertakes[0])
                cons.add(a.undertakes[1])
            for x in a.crossings:
                if isinstance(x.licence, Authority):
                    objs.add(x.licence.author)
                    objs.add(x.licence.obj)
                    cons.add(x.licence.content)
        V = {}
        if self.W is not None:
            objs |= set(self.W)
        if self.V is not None:
            for c, ext in self.V.items():
                cons.add(c)
                objs |= set(ext)
            V = {c: frozenset(ext) for c, ext in self.V.items()}
        return Model(frozenset(objs), frozenset(cons), frozenset(), V)

    def described(self, act: A.Act) -> A.Act:
        """The act with "no object bears phi" spelt out over every object any entry registers
        under phi. A pair nobody has written over a past is unregistered there, so naming the
        whole record's pairs adds nothing to what is read over that past."""
        if act.kind != FROM_ABSENCE:
            return act
        phi = act.deposits[0][1]
        return replace(act, presupposes_unregistered=tuple(
            sorted(p for p in self.pairs() if p[1] == phi and p[0] != NIL)))

    # ------------------------------------------------------------ replay

    @staticmethod
    def _remap(act: A.Act, pos: dict) -> A.Act:
        if act.retracts is not None and act.retracts not in pos:
            return replace(act, retracts=None, cites=())
        return replace(
            act,
            retracts=None if act.retracts is None else pos[act.retracts],
            cites=tuple(pos[c] for c in act.cites if c in pos),
        )

    def replay(self, order: Iterable[int], model: Model) -> tuple[State, dict]:
        """Replay entries in `order` with Volume II's effect. Each entry keeps
        the bearing (L) fixed for it when it was written."""
        st, pos = State(model), {}
        for o in order:
            st = A.effect(self._remap(self.items[o].act, pos), st, check=False)
            last = replace(st.gamma[-1], bears=self.items[o].bears)
            st = State(st.model, st.gamma[:-1] + (last,))
            pos[o] = len(st.gamma) - 1
        return st, pos

    def _open_pair(self, D: Iterable[int]) -> bool:
        return any(self.pair_verdict(p, D) == RESIDUE for p in self.pairs(D))

    def _listings_by_rho(self, D: Iterable[int]) -> list[list[int]]:
        """One linearisation of D for each register a linearisation can end
        in (the DP of Vol. IV's lbear_check)."""
        D = sorted(D)
        k_of = {e: k for k, e in enumerate(D)}
        pred = [sum(1 << k_of[j] for j in D if self.less(j, e)) for e in D]
        layer = {0: {frozenset(): ()}}
        for _ in range(len(D)):
            nxt: dict = {}
            for S, m in layer.items():
                for k, e in enumerate(D):
                    if S >> k & 1 or pred[k] & ~S:
                        continue
                    a = self.items[e].act
                    for rho, order in m.items():
                        r = (set(rho) - set(a.gives_up)) | set(a.deposits)
                        nxt.setdefault(S | 1 << k, {}).setdefault(frozenset(r), order + (e,))
            layer = nxt
        return [list(o) for m in layer.values() for o in m.values()]

    # ------------------------------------------------------------ writing

    def assess(self, act: A.Act) -> dict:
        """Everything about a proposed act, without writing it."""
        if act.retracts is not None:
            if not (0 <= act.retracts < len(self.items)):
                raise Refused(f"no entry {act.retracts}")
            tgt = self.items[act.retracts].act
            if not (tgt.undertakes and tgt.retracts is None and tgt.author == act.author):
                raise Refused("one retracts one's own undertaking and nothing else (Vol. II Def. 17.2)")
        for c in act.cites:
            if not (0 <= c < len(self.items)):
                raise Refused(f"cites entry {c}, which is not in the record")
        down = self.past_of(act.author, act.cites)
        model = self.model(act)

        # Thm 4.6 (1): performable after its past in the order of transcription.
        st, pos = self.replay(sorted(down), model)
        ra = self._remap(self.described(act), pos)
        if not A.performable(ra, st):
            raise Refused("not performable over its own past: " + "; ".join(A.why_not(ra, st)))

        # (L): what it bears after every linearisation of its past.
        orders = self._listings_by_rho(down) if self._open_pair(down) else [sorted(down)]
        keep = None
        for order in orders:
            st, pos = self.replay(order, model)
            b = set(A.effect(self._remap(act, pos), st, check=False).gamma[-1].bears)
            keep = b if keep is None else keep & b
        base = A.effect(ra, self.replay(sorted(down), model)[0], check=False).gamma[-1].bears
        bears = tuple(x for x in base if x in keep)

        maybe = ()
        if self.V is None:
            for (w, _c) in act.gives_up:
                if w != NIL:
                    maybe = ((CLO_RHO, COUNTEREXAMPLE),)
        return {"down": down, "bears": bears, "maybe": maybe}

    def append(self, act: A.Act, spec: dict) -> Item:
        a = self.assess(act)
        it = Item(len(self.items), act, spec, a["down"], a["bears"], a["maybe"])
        self.items.append(it)
        return it

    # ------------------------------------------------------------ quantities

    def pairs(self, Q: Optional[Iterable[int]] = None) -> set:
        Q = range(len(self.items)) if Q is None else Q
        return {p for i in Q for p in self.items[i].act.deposits + self.items[i].act.gives_up}

    def pair_verdict(self, p, Q: Iterable[int]) -> str:
        """Vol. IV Cor. 4.2 under (W): settled just when the maximal writers agree.
        An entry that both gives up and deposits counts as depositing."""
        X = {}
        for i in Q:
            a = self.items[i].act
            if p in a.deposits:
                X[i] = REG
            elif p in a.gives_up:
                X[i] = UNREG
        if not X:
            return UNREG  # the record is begun on an empty register
        kinds = {X[m] for m in self.maximal(X)}
        return kinds.pop() if len(kinds) == 1 else RESIDUE

    def _bearers(self, lic, Q, extra_on=frozenset()):
        B = {}
        for i in Q:
            for l2, mode in self.items[i].bears:
                if l2 == lic:
                    B[i] = mode
            for l2, mode in self.items[i].maybe:
                if l2 == lic and i in extra_on:
                    B[i] = mode
        return B

    def _exact_given(self, lic: Closure, Q, extra_on) -> Optional[bool]:
        """Vol. IV Thm 4.4 (the machine's A*)."""
        chain = list(lic.underwriters()) + [lic]
        Bs = [self._bearers(l, Q, extra_on) for l in chain]
        can_die = any(any(B[m] in WITHDRAWING for m in self.maximal(B)) for B in Bs)
        choices = []
        for B in Bs:
            choices.append([None] if not B else [m for m in self.maximal(B) if B[m] not in WITHDRAWING])
        le = lambda a, b: a == b or self.less(a, b)  # noqa: E731
        can_live = False
        for pick in itertools.product(*choices):
            ok = True
            for i, mi in enumerate(pick):
                for j, mj in enumerate(pick):
                    if i >= j or mi is None or mj is None:
                        continue
                    if any(le(mi, b) for b in Bs[j] if b != mj) and any(le(mj, b) for b in Bs[i] if b != mi):
                        ok = False
            if ok:
                can_live = True
                break
        if can_live and can_die:
            return None
        return can_live

    def licence_verdict(self, lic: Licence, Q: Iterable[int]) -> str:
        Q = list(Q)
        if isinstance(lic, Semantic):
            return LIVE  # nothing bears on V itself
        if isinstance(lic, Authority):
            return self._authority(lic, Q)
        chain = list(lic.underwriters()) + [lic]
        maybes = [i for i in Q if any(l2 in chain for l2, _ in self.items[i].maybe)]
        if len(maybes) > CAP_V:
            return DEPENDS_V
        seen = set()
        for k in range(len(maybes) + 1):
            for on in itertools.combinations(maybes, k):
                seen.add(self._exact_given(lic, Q, frozenset(on)))
        if len(seen) > 1:
            return DEPENDS_V
        v = seen.pop()
        return LIVE if v is True else DEAD if v is False else UNDECIDED

    def _authority(self, lic: Authority, Q) -> str:
        """Vol. II Def. 17.2 over a partial order (the machine's exact_authority)."""
        its = self.items
        U = [i for i in Q if its[i].act.author == lic.author and its[i].act.undertakes == (lic.obj, lic.content)
             and its[i].act.retracts is None]
        R = [i for i in Q if its[i].act.retracts is not None and its[i].act.author == lic.author
             and its[its[i].act.retracts].act.undertakes == (lic.obj, lic.content)]
        if not U:
            return DEAD
        pols = {m in R for m in self.maximal(U + R)}
        return (LIVE if not pols.pop() else DEAD) if len(pols) == 1 else UNDECIDED

    def authorities(self) -> set:
        return {Authority(i.act.author, *i.act.undertakes) for i in self.items
                if i.act.undertakes and i.act.retracts is None}

    # ------------------------------------------------------------ failing

    def reads(self, act: A.Act) -> list:
        act = self.described(act)
        out = [("pair", p, REG) for p in act.presupposes_registered]
        out += [("pair", p, UNREG) for p in act.presupposes_unregistered]
        out += [("licence", x.licence, LIVE) for x in act.crossings]
        return out

    def can_fail(self, act: A.Act, Q: Iterable[int]) -> tuple[str, list]:
        """Does `act` fail after some linearisation of Q?  By (P), (W), (L), (A)
        and Lemma 4.1 this is read quantity by quantity off the maxima.
        Returns ("no" | "yes" | "V", reasons)."""
        Q = set(Q)
        worst, why = "no", []
        for c in act.cites:
            if c not in Q:
                worst = "yes"
                why.append(f"cites entry {c}, which is not there")
        for kind, q, want in self.reads(act):
            v = self.pair_verdict(q, Q) if kind == "pair" else self.licence_verdict(q, Q)
            if v == want:
                continue
            if v == DEPENDS_V:
                worst = worst if worst == "yes" else "V"
                why.append(f"{fmt_q(kind, q)} {DEPENDS_V}, which the server cannot see")
            else:
                worst = "yes"
                why.append(f"{fmt_q(kind, q)} is {v} where it must be {want}")
        return worst, why

    def stable(self, f: int) -> tuple[str, list]:
        """Def. 4.5 by Thm 4.6."""
        return self.can_fail(self.items[f].act, self.items[f].down)

    def attackers(self, f: int) -> list[tuple[int, str, list]]:
        """Def. 3.1: e attacks f when e || f and f fails after some
        linearisation of K(e,f) = down f u down e u {e}."""
        out = []
        it = self.items[f]
        for e in range(len(self.items)):
            if not self.concurrent(e, f):
                continue
            K = it.down | self.items[e].down | {e}
            r, why = self.can_fail(it.act, K)
            if r != "no":
                out.append((e, r, why))
        return out

    def attackers_of_new(self, act: A.Act, down: frozenset) -> list[tuple[int, str, list]]:
        """The same, for an act not yet written: every entry outside its past
        is concurrent with it (nothing lies above a new entry)."""
        out = []
        for e in range(len(self.items)):
            if e in down:
                continue
            r, why = self.can_fail(act, down | self.items[e].down | {e})
            if r != "no":
                out.append((e, r, why))
        return out

    def effective(self) -> tuple[set, dict]:
        """Def. 5.2, rejection with cascade. Returns the kept set and, for each
        struck entry, why."""
        why: dict = {}
        A0 = []
        for f in range(len(self.items)):
            r, w = self.stable(f)
            if r != "no":
                why[f] = ("not stable" if r == "yes" else "stability depends on V") + ": " + "; ".join(w)
                continue
            att = self.attackers(f)
            if att:
                why[f] = "attacked by " + ", ".join(
                    f"[{e}]" + (" (depends on V)" if r == "V" else "") for e, r, _ in att)
                same = [e for e, _, _ in att
                        if set(self.items[e].act.gives_up) & set(self.items[f].act.gives_up)]
                if same:
                    why[f] += ("; " + ", ".join(f"[{e}]" for e in same)
                               + " gives up the same pair without having seen this entry. Each give-up "
                               "presupposes the pair registered, so two concurrent give-ups of one pair "
                               "cannot both be performed, and each attacks the other though their authors "
                               "agree (Def. 3.1). Both stay struck; an act whose past holds both settles the pair")
                continue
            A0.append(f)
        kept: set = set()
        for f in A0:  # the order of transcription is a linearisation (Thm 5.5)
            Q = self.items[f].down & kept
            r, w = self.can_fail(self.items[f].act, Q)
            if r == "no":
                kept.add(f)
            else:
                why[f] = "struck in the cascade: " + "; ".join(w)
        return kept, why

    def residue(self, Q: Iterable[int], name=str) -> list[str]:
        """Thm 5.11: what is left unsettled over Q. `name` says how an entry is written."""
        Q = list(Q)
        out = []
        for p in sorted(self.pairs(Q)):
            if self.pair_verdict(p, Q) == RESIDUE:
                X = [i for i in Q if p in self.items[i].act.deposits + self.items[i].act.gives_up]
                out.append(f"pair {fmt_pair(p)}: maximal writers [{', '.join(str(name(i)) for i in sorted(self.maximal(X)))}] disagree")
        for name, lic in LICENCES.items():
            v = self.licence_verdict(lic, Q)
            if v in (UNDECIDED, DEPENDS_V):
                out.append(f"{name}: {v}")
        return out


def fmt_pair(p) -> str:
    w, c = p
    return f"{'∅' if w == NIL else w}⟨{c}⟩"


def fmt_q(kind, q) -> str:
    return f"pair {fmt_pair(q)}" if kind == "pair" else f"licence {q}"
