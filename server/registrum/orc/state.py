"""Models, records, states.

Definition 2.1 (State).  A state is a pair S = (M, Gamma), where
M = (W, C, rho, V) is a model of the standing chapter and Gamma is a
record: finite, ordered, append-only, in which every crossing appears with
the licence it was made on.

The entries of Gamma are not formulae.  They are steps -- and what is
recorded of a step is the step together with the licence it was made on.
Not every act is a crossing, and the record does not hold only crossings:
a registration crosses nothing and is recorded all the same.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Iterable, Optional

from .licence import Licence

# ---------------------------------------------------------------- the model

NIL = "0"  # the object-language constant naming nothing; W+ = W u {0}


@dataclass(frozen=True)
class Model:
    """M = (W, C, rho, V).

    A domain, a domain, a relation and a function.  None of them is a
    history.  W, C and V are fixed by Definition 4.1 and no effect touches
    them; only rho may differ.
    """

    W: frozenset[str]
    C: frozenset[str]
    rho: frozenset[tuple[str, str]]  # subset of (W u {NIL}) x C
    V: dict[str, frozenset[str]]     # C -> P(W)

    def __hash__(self) -> int:
        return hash((self.W, self.C, self.rho, frozenset(self.V.items())))

    def __post_init__(self) -> None:
        if NIL in self.W:
            raise ValueError(
                "the constant naming nothing is an object of W: "
                "0 names nothing, and W is what there is"
            )
        for (w, c) in self.rho:
            if w != NIL and w not in self.W:
                raise ValueError(f"rho holds a pair whose object is not in W: {w}")
            if c not in self.C:
                raise ValueError(f"rho holds a pair whose content is not in C: {c}")
        for c, ext in self.V.items():
            if c not in self.C:
                raise ValueError(f"V is defined at a non-content: {c}")
            if not ext <= self.W:
                raise ValueError(f"V({c}) reaches outside W")

    # -- the two projections of the first book's table -----------------

    def reached(self) -> frozenset[str]:
        """Range of pi_W restricted to objects: the objects some pair reaches."""
        return frozenset(w for (w, _) in self.rho if w != NIL)

    def anchored(self) -> frozenset[str]:
        """Range of pi_C: the contents some pair anchors."""
        return frozenset(c for (_, c) in self.rho)

    def val(self, content: str) -> frozenset[str]:
        return self.V.get(content, frozenset())

    def fourth_cell(self) -> frozenset[str]:
        """Objects that are there and are grasped by nobody."""
        return self.W - self.reached()

    def third_cell(self) -> frozenset[str]:
        """Contents anchored by nothing."""
        return self.C - self.anchored()


# ---------------------------------------------------------------- entries

WITHDRAW = "withdraws"
REESTABLISH = "re-establishes"
COUNTEREXAMPLE = "exhibits a counterexample to"

#: Of the three ways an entry may bear on a licence, the first and the third
#: are withdrawals (Definition 2.2).
WITHDRAWING = (WITHDRAW, COUNTEREXAMPLE)


@dataclass(frozen=True)
class Crossing:
    """A step between the two coordinates, recorded with what it was made on."""

    description: str
    licence: Licence

    def __str__(self) -> str:
        return f"{self.description} on {self.licence}"


@dataclass(frozen=True)
class Entry:
    """One entry of Gamma.

    `kind` is the act's name.  `crossings` are the crossings the act made,
    each with its licence -- an act may make more than one.  An undertaking
    is recorded as an undertaking and not as a crossing made on anything
    (Proposition 6.1 passes over it).

    `bears` records the ways this entry bears on licences, computed by the
    effect and not stipulated: (licence, one of WITHDRAW / REESTABLISH /
    COUNTEREXAMPLE).

    `cites` is this book's addition, and the only field Volume II does not
    have.  Definition 1.1 fixes it: the entries the act was performed *on*.
    Three kinds of act fill it -- an uptake with the entry that issued the
    authority it rests on (Definition 17.3 records an uptake "with that
    authority as any crossing is recorded with what it was made on"), a
    retraction with the undertaking it retracts, an attending with the entry
    attended to -- and every other kind leaves it empty.  No predicate of
    Volume I or II reads it, and deleting the field leaves every result of
    those volumes standing.

    `retracts` and `cites` carry the same index on a retraction, and that is
    not redundancy: `retracts` is what Definition 17.2's last clause reads,
    and `cites` is what a view closes under.  One is the calculus's, the
    other is this book's, and section 14 of check_three.py takes the second
    away to show that the first does not cover it.
    """

    idx: int
    kind: str
    author: Optional[str] = None
    deposits: tuple[tuple[str, str], ...] = ()
    gives_up: tuple[tuple[str, str], ...] = ()
    crossings: tuple[Crossing, ...] = ()
    undertakes: Optional[tuple[str, str]] = None   # (obj, content)
    retracts: Optional[int] = None                 # index of an undertaking
    bears: tuple[tuple[Licence, str], ...] = ()
    cites: tuple[int, ...] = ()

    def is_undertaking(self) -> bool:
        return self.undertakes is not None and self.retracts is None

    def is_retraction(self) -> bool:
        return self.retracts is not None

    def __str__(self) -> str:
        who = f"{self.author}: " if self.author else ""
        bits = [f"[{self.idx}] {who}{self.kind}"]
        if self.deposits:
            bits.append("+" + ",".join(f"({w},{c})" for w, c in self.deposits))
        if self.gives_up:
            bits.append("-" + ",".join(f"({w},{c})" for w, c in self.gives_up))
        for x in self.crossings:
            bits.append(f"<{x}>")
        if self.undertakes and not self.retracts:
            bits.append(f"!{self.undertakes[0]}<{self.undertakes[1]}>")
        for lic, mode in self.bears:
            bits.append(f"{{{mode} {lic}}}")
        if self.cites:
            bits.append("cites " + ",".join(str(i) for i in self.cites))
        return " ".join(bits)


# ---------------------------------------------------------------- states


@dataclass(frozen=True)
class State:
    """S = (M, Gamma).  Gamma is a tuple: finite, ordered, append-only."""

    model: Model
    gamma: tuple[Entry, ...] = ()

    # -- components, for readability at the call sites -----------------

    @property
    def W(self) -> frozenset[str]:
        return self.model.W

    @property
    def C(self) -> frozenset[str]:
        return self.model.C

    @property
    def rho(self) -> frozenset[tuple[str, str]]:
        return self.model.rho

    def val(self, content: str) -> frozenset[str]:
        return self.model.val(content)

    # -- the record ----------------------------------------------------

    def append(
        self,
        rho_new: frozenset[tuple[str, str]],
        entries: Iterable[Entry],
    ) -> "State":
        """Append-only: nothing is erased.  A withdrawal is a further entry."""
        gamma = list(self.gamma)
        for e in entries:
            gamma.append(replace(e, idx=len(gamma)))
        return State(replace(self.model, rho=rho_new), tuple(gamma))

    def peopled(self) -> bool:
        """Definition 17.1.  Every entry of the record carries an author,
        and the author is an object of W."""
        return all(e.author is not None and e.author in self.W for e in self.gamma)

    def kept(self) -> bool:
        """*Kept* -- the property Volume II names once, in passing, after
        Definition 18.2 ("wherever the register is accounted for by the
        record") and never uses.

        A state is kept when every pair of rho was deposited by an entry of
        Gamma and not since given up.  Chapter 2 requires no relation
        between register and record -- a state may be taken up at any point,
        with a register already stocked and a record that has not been kept
        -- so this is a property of a state and not a condition on states.

        It is the hypothesis Proposition 18.8's second half shows to be
        needed: without it an author's share, and so his view, is empty at a
        state whose record is empty, whatever rho holds.
        """
        return self.rho == self.rho_from_record(self.gamma)

    def rho_from_record(self, entries: Iterable[Entry]) -> frozenset[tuple[str, str]]:
        """The pairs deposited by `entries` and not given up by a *later*
        entry of the whole record (Definition 18.2's construction, read over
        an arbitrary subsequence)."""
        entries = sorted(entries, key=lambda e: e.idx)
        held: dict[tuple[str, str], int] = {}
        for e in entries:
            for p in e.deposits:
                held[p] = e.idx
        out = set()
        for p, at in held.items():
            if not any(p in later.gives_up for later in self.gamma if later.idx > at):
                out.add(p)
        return frozenset(out)

    def authors(self) -> frozenset[str]:
        return frozenset(e.author for e in self.gamma if e.author is not None)

    def show(self) -> str:
        lines = [f"rho = {{{', '.join(sorted(f'({w},{c})' for w, c in self.rho))}}}"]
        lines += [str(e) for e in self.gamma]
        return "\n".join(lines)
