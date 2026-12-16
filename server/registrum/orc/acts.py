"""Acts, performability, effect.

Definition 5.1 (Performable).  alpha is performable at S when S affords what
alpha requires: every licence alpha's crossings rest on is live at S, and the
register is as alpha's description presupposes -- whatever that description
takes to be registered is registered in S, and whatever it takes to be
unregistered is unregistered.  The second clause runs in both directions.

Definition 4.2 (Effect, confined).  An effect moves nothing the act's
description does not mention: S' differs from S in the pairs the description
says it deposits or gives up, and in the entries Gamma receives -- one to a
crossing, and an act may make more than one; one to an act which crosses
nothing and is recorded all the same -- and in nothing else.  No act
performed at all leaves Gamma as it found it.

An assertion rests on no licence at all, so its first clause is satisfied
vacuously, and it is performable wherever its second clause is.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Optional

from .licence import (
    CLO_RHO,
    CLO_W,
    SEMANTIC,
    Authority,
    Licence,
)
from .liveness import live
from .state import (
    COUNTEREXAMPLE,
    NIL,
    REESTABLISH,
    WITHDRAW,
    Crossing,
    Entry,
    State,
)


class NotPerformable(Exception):
    pass


@dataclass(frozen=True)
class Act:
    """The description of an act.  Everything the effect may move is here."""

    kind: str
    author: Optional[str] = None
    deposits: tuple[tuple[str, str], ...] = ()
    gives_up: tuple[tuple[str, str], ...] = ()
    crossings: tuple[Crossing, ...] = ()
    undertakes: Optional[tuple[str, str]] = None
    retracts: Optional[int] = None
    presupposes_registered: tuple[tuple[str, str], ...] = ()
    presupposes_unregistered: tuple[tuple[str, str], ...] = ()
    bears: tuple[tuple[Licence, str], ...] = ()
    cites: tuple[int, ...] = ()

    def __str__(self) -> str:
        who = f"{self.author}: " if self.author else ""
        return f"{who}{self.kind}"


# ------------------------------------------------------------ the acts
#
# Part One's acts, then Chapter 17's.  Each is a description and nothing
# more; what it does is read off the description by `effect`.


def register(a: str, x: str, phi: str) -> Act:
    """To come to represent x under phi: a pair into rho, no step between
    the coordinates at all.  It presupposes nothing -- which is why
    Priestley's act moves nothing when the pair is there already."""
    return Act("register", a, deposits=((x, phi),))


def report(a: str, x: str, phi: str) -> Act:
    """A report deposits a pair and undertakes nothing."""
    return Act("report", a, deposits=((x, phi),))


def eliminate(a: str, phi: str) -> Act:
    """To register 0<phi>: something is held about what turns out not to be
    there.  Purely additive (Proposition 10.6)."""
    return Act("eliminate", a, deposits=((NIL, phi),))


def give_up(a: str, x: str, phi: str) -> Act:
    """Definition 10.1.  A registration goes by being given up."""
    return Act("give up", a, gives_up=((x, phi),), presupposes_registered=((x, phi),))


def assert_(a: str, x: str, phi: str) -> Act:
    """An assertion crosses the boundary and nothing licensed it.  One is
    simply made, and what the record holds is that it was."""
    return Act("assert", a, undertakes=(x, phi))


def retract(a: str, entry_idx: int) -> Act:
    """An undertaking has no licence to lose and goes, if it goes at all, by
    being retracted.

    It cites what it retracts.  A retraction names an entry -- `retracts`
    holds its index -- and a view closed under citation would otherwise be
    able to hold an entry naming an entry outside it, which is true of no
    other act in the calculus: an uptake's authority is cited, an attending's
    target is cited, and a retraction's target was, until this book made the
    field, the one thing named and not cited.  See Definition 1.1.

    For the retractor the citation is idle -- one retracts one's own word, so
    the target is in his share already.  It bites where somebody else's entry
    reaches the retraction, and then the whole of what was taken back comes
    with it instead of an index pointing out of the view.
    """
    return Act("retract", a, retracts=entry_idx, cites=(entry_idx,))


def truth(a: str, x: str, phi: str) -> Act:
    """A crossing made by T(): the clause sends a content to a set of objects
    and asks whether a given object is in it.  Licensed by V itself."""
    return Act(
        "T-crossing",
        a,
        crossings=(Crossing(f"T({x}<{phi}>)", SEMANTIC),),
        presupposes_registered=((x, phi),),
    )


def infer_from_absence(a: str, x: str, phi: str) -> Act:
    """From a fact about the register -- that no act reaches x under phi --
    to a claim about the object.  Licensed by the closure assumption about
    rho, which is underwritten by the one about W."""
    return Act(
        "infer from absence",
        a,
        crossings=(Crossing(f"not {x}<{phi}>", CLO_RHO),),
        presupposes_unregistered=((x, phi),),
    )


def notice(a: str, x: str, phi: str) -> Act:
    """Chapter 7.  The step from holding something to having one's holding
    in view is an act with an effect; it deposits a pair at the next tier."""
    return Act(
        "notice",
        a,
        deposits=((x, f"<{phi}>"),),
        presupposes_registered=((x, phi),),
    )


def uptake(b: str, a: str, x: str, phi: str, issuing_entry: int) -> Act:
    """Definition 17.3.  An uptake by b of x<phi> from a: one crossing,
    resting on a's authority, whose effect appends an undertaking of x<phi>
    authored by b, recorded with that authority.

    Two authors are required.  One author taking his own word is not an act:
    his own authority is live at every state at which he has undertaken and
    not taken back, so an uptake from himself would be performable
    throughout, and the record would hold a man's word supported by his word
    -- the shape Chapter 2 rules out when it says that nothing underwrites
    itself.

    `issuing_entry` is the index of the entry that issued the authority.  It
    is recorded in `cites`, and it is this book's one addition to an entry.
    """
    if a == b:
        raise ValueError("an uptake from oneself is not an act (Definition 17.3)")
    auth = Authority(a, x, phi)
    return Act(
        "uptake",
        b,
        crossings=(Crossing(f"uptake of {x}<{phi}> from {a}", auth),),
        undertakes=(x, phi),
        cites=(issuing_entry,),
    )


def withdraw(a: str, lic: Licence) -> Act:
    """A withdrawal is a further entry, not a deletion."""
    return Act("withdraw", a, bears=((lic, WITHDRAW),))


def reestablish(a: str, lic: Licence) -> Act:
    """The provision Chapter 2 makes and Part One never exercises."""
    return Act("re-establish", a, bears=((lic, REESTABLISH),))


# ------------------------------------------------------------ performable


def performable(
    act: Act,
    state: State,
    window: Optional[frozenset[int]] = None,
    authority_window: Optional[frozenset[int]] = None,
    register: Optional[frozenset[tuple[str, str]]] = None,
    register_neg: Optional[frozenset[tuple[str, str]]] = None,
) -> bool:
    """Definition 5.1.

    `window` / `authority_window` choose which entries liveness consults.
    `register` is read for the positive direction of the second clause and
    `register_neg` for the negative one; where `register_neg` is not given
    it is `register`.  Volume II passes none of them, and the two directions
    are then one register, as Definition 5.1 has it.

    The parameters are two and not one because Volume III's whole safety
    result turns on their being allowed to differ: see views.py.
    """
    rho_pos = state.rho if register is None else register
    rho_neg = rho_pos if register_neg is None else register_neg

    for x in act.crossings:
        if not live(state, x.licence, window, authority_window):
            return False
    for p in act.presupposes_registered:
        if p not in rho_pos:
            return False
    for p in act.presupposes_unregistered:
        if p in rho_neg:
            return False
    return True


def why_not(act: Act, state: State, **kw) -> list[str]:
    """The reasons performability fails, for the log and the REPL."""
    rho = state.rho if kw.get("register") is None else kw["register"]
    out = []
    for x in act.crossings:
        if not live(state, x.licence, kw.get("window"), kw.get("authority_window")):
            out.append(f"the licence {x.licence} is not live")
    for p in act.presupposes_registered:
        if p not in rho:
            out.append(f"{p} is not registered")
    for p in act.presupposes_unregistered:
        if p in rho:
            out.append(f"{p} is registered")
    return out


# ------------------------------------------------------------ effect


def effect(act: Act, state: State, check: bool = True) -> State:
    """Definition 3.1 with Definitions 4.1 and 4.2.  W, C and V do not
    change; only rho and Gamma may differ.  The bearings are computed from
    what the act did, not stipulated -- Propositions 10.3 and 10.8 are the
    two rules."""
    if check and not performable(act, state):
        raise NotPerformable(f"{act} is not performable: {'; '.join(why_not(act, state))}")

    rho = set(state.rho)
    for p in act.gives_up:
        rho.discard(p)
    for p in act.deposits:
        rho.add(p)
    rho_new = frozenset(rho)

    bears = list(act.bears)

    # Proposition 10.8.  Registering a pair whose object was reached by
    # nothing puts on the record a counterexample to the assumption that the
    # objects reached are all there are -- one that was there already.
    reached_before = state.model.reached()
    for (w, _) in act.deposits:
        if w != NIL and w in state.W and w not in reached_before:
            bears.append((CLO_W, COUNTEREXAMPLE))
            break

    # Proposition 10.3.  Giving up something true makes a counterexample to
    # the assumption about rho; giving up the last pair reaching an object
    # makes one to the assumption about W.
    reached_after = frozenset(w for (w, _) in rho_new if w != NIL)
    for (w, c) in act.gives_up:
        if w != NIL and w in state.val(c):
            bears.append((CLO_RHO, COUNTEREXAMPLE))
        if w != NIL and w in state.W and w not in reached_after:
            bears.append((CLO_W, COUNTEREXAMPLE))

    entry = Entry(
        idx=-1,
        kind=act.kind,
        author=act.author,
        deposits=act.deposits,
        gives_up=act.gives_up,
        crossings=act.crossings,
        undertakes=act.undertakes,
        retracts=act.retracts,
        bears=tuple(dict.fromkeys(bears)),
        cites=act.cites,
    )
    return state.append(rho_new, [entry])


def run(state: State, acts: list[Act], check: bool = True) -> State:
    """Definition 11.1.  A run is a finite sequence of acts, each performable
    at the state the last one left."""
    for a in acts:
        state = effect(a, state, check=check)
    return state


def notice_latest(a: str, x: str, state: State) -> Act:
    """Proposition 5.2's second act: reflecting on *the latest content
    registered of x* -- forming the cognitive term of it and registering x
    under that.  The description names the state, which is why the act has
    to be built at one."""
    registered = [
        (e.idx, c) for e in state.gamma for (w, c) in e.deposits if w == x
    ]
    if not registered:
        raise ValueError(f"nothing is registered of {x}")
    _, phi = max(registered)
    return replace(
        notice(a, x, phi), kind=f"notice latest of {x} (={phi})"
    )


def attend(b: str, entry_idx: int) -> Act:
    """Volume III's one new act, and the dual of Definition 17.3.

    An uptake brings another author's *word* into the taker's view.  Nothing
    in Volume II brings the *taking-back* into it, and Proposition 17.7 is
    the reason the gap is not visible there: that proposition settles where a
    retraction stops *in the record*, and the record is one and everybody's,
    so the question of whose view it has reached does not arise.  It arises
    as soon as there are views.

    An attending makes no crossing, deposits nothing and gives up nothing.
    It appends an entry authored by b citing the entry attended to, and that
    is the whole of it.  It adds no production to the grammar; it is an act,
    and acts are metalanguage.

    What it is for: a view can only be brought up to date by an act, because
    that is this calculus's standing refusal of a free step -- "to reach
    anyone further somebody has to do something" (sec.17.6).
    """
    return Act("attend", b, cites=(entry_idx,))


def come_upon(a: str, x: str, phi: str, contents) -> Act:
    """Chapter 5 sec.5.2's own example of the negative direction: "to come upon
    an object nobody has reached is to do something whose description says
    that nobody has reached it, and a state in which somebody had is not a
    state at which that act can be performed."

    It rests on no licence, so it isolates the second clause of Definition
    5.1 from the first.
    """
    return Act(
        "come upon",
        a,
        deposits=((x, phi),),
        presupposes_unregistered=tuple((x, c) for c in sorted(contents)),
    )
