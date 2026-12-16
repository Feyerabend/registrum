"""Views: this book's construction, and the only thing here Volume II lacks.

Volume II's Definition 18.2 gives an author's share of the record -- the
entries whose author is a -- and Proposition 18.8 shows that nothing
consults it.  A share is too thin to be a position: Definition 17.3 makes an
uptake by b append an entry authored by *b*, so what b has taken up is
already inside b's share, and a share of the record tells one nothing about
what its author has been told.

What is not already there is the citation.  Definition 1.1 fixes it: an act
cites what it was performed on.  Definition 17.3 records an uptake "with
that authority as any crossing is recorded with what it was made on", so
every uptake entry names the entry that issued the authority it rests on,
and a retraction names the undertaking it retracts.  Close a share under
that naming and one gets a *view*:

    view(a) = the least set of entries containing every entry authored by a
              and closed under: if e is in it and e cites e', so is e'.

Three things follow at once, and they are why the construction is worth the
chapter.

  1. A view is a subsequence of one total order.  So it has a latest entry
     whenever it is non-empty, and Proposition 17.1 -- two records leave no
     latest entry -- does not recur.  Nobody was given a second record; each
     author was given a restricted read of the one record.

  2. A view is strictly wider than a share exactly when its author has taken
     something up.  Scheele's undertaking lies outside Priestley's view
     because Priestley cited nothing of Scheele's, which is the sentence
     Chapter 12 complains it cannot say.

  3. A view is not a register.  rho is still one relation; rho_view is a
     *read* of it through Gamma, and adds no component.  Which is why the
     price Proposition 17.2 names -- that `registered` should mean one thing
     in the closure assumption and another in Definition 5.1 -- is payable
     here and is not payable there.  It is paid in the open by `SPLIT`
     below, and `UNIFORM` is kept alongside it so that the cost of not
     paying it can be run.
"""

from __future__ import annotations

from typing import Optional

from .acts import Act, performable
from .liveness import live
from .licence import Closure, Licence
from .state import NIL, Entry, State

#: The three readings of a view, of which the machine refutes two.
#:
#: GUARDED   -- the positive direction of Definition 5.1's second clause is
#:              read over the view; the negative direction over rho; the
#:              licences a state is given with over the whole record; the
#:              issued ones over the view.  This is the reading Volume III
#:              takes, and the reading `performable_for_implies_performable`
#:              is a theorem about.
#:
#: NAIVE     -- both directions of the second clause read over the view,
#:              the closure assumptions still global.  This is what anybody
#:              writing the definition quickly produces, and Chapter 5 sec.5.2
#:              says so in advance: "the second direction is the one that
#:              would be left out by anyone writing the definition quickly."
#:              It manufactures entitlements.  See check_three.py.
#:
#: UNIFORM   -- everything read over the view, the closure assumption about
#:              rho included.  This is the reading Proposition 17.2's second
#:              horn is about, and the machine reproduces the horn.
GUARDED = "guarded"
NAIVE = "naive"
UNIFORM = "uniform"

READINGS = (GUARDED, NAIVE, UNIFORM)


def share(state: State, a: str) -> frozenset[int]:
    """Definition 18.2.  Gamma_S^a: the entries of Gamma whose author is a."""
    return frozenset(e.idx for e in state.gamma if e.author == a)


def view(state: State, a: str) -> frozenset[int]:
    """The cited-ancestry closure of a's share."""
    seen = set(share(state, a))
    frontier = list(seen)
    while frontier:
        i = frontier.pop()
        for j in state.gamma[i].cites:
            if j not in seen:
                seen.add(j)
                frontier.append(j)
    return frozenset(seen)


def latest(state: State, window: frozenset[int]) -> Optional[Entry]:
    """A subsequence of a total order has a latest entry.  This function is
    the whole of the answer to Proposition 17.1."""
    if not window:
        return None
    return state.gamma[max(window)]


def rho_view(state: State, a: str) -> frozenset[tuple[str, str]]:
    """The pairs deposited by entries of a's view and not since given up.

    At a state that is not *kept* this is not rho restricted to anything:
    Proposition 18.8's second half observes that at a state whose record is
    empty it is empty for every author, whatever rho holds.  `State.kept` is
    the hypothesis that makes it a restriction, and every result below that
    compares it with rho assumes it.
    """
    return state.rho_from_record([state.gamma[i] for i in sorted(view(state, a))])


# ---------------------------------------------- the relativised assumption


def relativised_counterexamples(
    state: State, a: str, component: str
) -> list[Entry]:
    """The entries of Gamma that exhibit a counterexample to the closure
    assumption about `component` *as a's view reads it*.

    This follows Proposition 17.2's proof and not a shortcut through V.  The
    counterexample is relative to a's collection -- a's read of the register
    lacks a pair that is true -- while the *entry* exhibiting it is an entry
    of Gamma, which is one record and everybody's: "the pair was deposited
    by an act of the outside author, and by Definition 4.2 no act leaves
    Gamma as it found it, so the record received the entry recording that
    act".

    Relativising the *window* instead would be worse than the horn, not
    better: a would never see the withdrawing entry, and his entitlement to
    infer from absence would stay live over a register missing true things,
    with nothing on the record to say so.  The horn at least announces
    itself.
    """
    mine = rho_view(state, a)
    out = []
    if component == "rho":
        for e in state.gamma:
            for (w, c) in e.deposits:
                if w != NIL and w in state.val(c) and (w, c) not in mine:
                    out.append(e)
                    break
    elif component == "W":
        reached_by_me = frozenset(w for (w, _) in mine if w != NIL)
        for e in state.gamma:
            for (w, _) in e.deposits:
                if w != NIL and w in state.W and w not in reached_by_me:
                    out.append(e)
                    break
    return out


def relativised_counterexamples_at_origin(
    state: State, a: str, component: str
) -> list[Entry]:
    """The entries that exhibited a counterexample *when they were made*.

    The same question as `relativised_counterexamples`, asked at each entry's
    own state instead of at S.  W, C and V are fixed across every effect, so
    what is true does not move; the only thing that moves is a's read of the
    register, which grows as a acts.  So an entry may exhibit a counterexample
    when it is made and exhibit none at S, a having since registered the pair
    himself -- and that is the whole difference between this and the reading
    above.
    """
    out = []
    for k, e in enumerate(state.gamma):
        prefix = State(state.model, state.gamma[: k + 1])
        mine = rho_view(prefix, a)
        for (w, c) in e.deposits:
            if w == NIL:
                continue
            if component == "rho":
                if w in state.val(c) and (w, c) not in mine:
                    out.append(e)
                    break
            elif component == "W":
                reached = frozenset(x for (x, _) in mine if x != NIL)
                if w in state.W and w not in reached:
                    out.append(e)
                    break
    return out


def live_for_dated_throughout(state: State, a: str, lic: Licence) -> bool:
    """The second rival: dated in its bearing *and* at its source.

    Counterexample-hood is settled when the entry is made and never re-asked;
    the bearing is dated, so a later entry of a's view re-establishing the
    assumption wins.  This is the reading a reader gets from the words "an
    entry that exhibited a counterexample", and it is the reason the bullet in
    sec.3.4 does not use them.

    Unlike `live_for_dated` this one is not free: substituting it for the
    standing reading changes an answer the suite checks, and the check it
    changes is named on the page.
    """
    from .state import COUNTEREXAMPLE, WITHDRAWING
    from .liveness import bearing_entries

    if not (isinstance(lic, Closure) and lic.component in ("rho", "W")):
        return live_for(state, a, lic, UNIFORM)
    for u in lic.underwriters():
        if not live_for_dated_throughout(state, a, u):
            return False
    v = view(state, a)
    borne = [(e.idx, COUNTEREXAMPLE)
             for e in relativised_counterexamples_at_origin(state, a, lic.component)]
    borne += [(e.idx, mode) for (e, mode) in bearing_entries(state, lic, v)]
    if not borne:
        return True
    last = max(i for i, _ in borne)
    return not any(m in WITHDRAWING for i, m in borne if i == last)


def live_for_dated(state: State, a: str, lic: Licence) -> bool:
    """The rival of the standing reading, under UNIFORM, and kept here for
    the reason NAIVE and UNIFORM are kept: so that the cost of the reading
    the book refuses can be run rather than asserted.

    Both readings ask the same question of an entry -- does it exhibit a
    counterexample to the assumption *as a reads the register at S*?  They
    differ over where the answer bears.  Standing: it bears at S, and
    nothing re-establishes an assumption the state it is re-established at
    refutes.  Dated: it bears at the entry's own place, so a later entry of
    a's view re-establishing the assumption wins.

    The two part company wherever an author's view re-establishes an
    assumption his own read of the register still refutes, which is not a
    rare shape.  What is true is that no result of this book distinguishes
    them: substituting this function for the standing reading leaves every
    check in the suite answering as it does.
    """
    from .state import COUNTEREXAMPLE, WITHDRAWING
    from .liveness import bearing_entries

    if not (isinstance(lic, Closure) and lic.component in ("rho", "W")):
        return live_for(state, a, lic, UNIFORM)
    for u in lic.underwriters():
        if not live_for_dated(state, a, u):
            return False
    v = view(state, a)
    borne = [(e.idx, COUNTEREXAMPLE)
             for e in relativised_counterexamples(state, a, lic.component)]
    borne += [(e.idx, mode) for (e, mode) in bearing_entries(state, lic, v)]
    if not borne:
        return True
    last = max(i for i, _ in borne)
    return not any(m in WITHDRAWING for i, m in borne if i == last)


def live_for(state: State, a: str, lic: Licence, reading: str = GUARDED) -> bool:
    """Liveness relativised to an author."""
    v = view(state, a)
    if reading in (GUARDED, NAIVE):
        # The licences a state is given with are the state's, not anybody's:
        # read over the whole record.  Only the issued ones are read over
        # the view.
        return live(state, lic, window=None, authority_window=v)
    if reading == UNIFORM:
        if isinstance(lic, Closure) and lic.component in ("rho", "W"):
            if relativised_counterexamples(state, a, lic.component):
                return False
        for u in lic.underwriters():
            if not live_for(state, a, u, reading):
                return False
        return live(state, lic, window=v, authority_window=v)
    raise ValueError(reading)


def performable_for(state: State, a: str, act: Act, reading: str = GUARDED) -> bool:
    """Definition 5.1 run over a's view.

    Under GUARDED the positive direction of the register clause is read over
    rho_view and the negative direction over rho.  That asymmetry is the
    whole of the chapter: relativising the positive direction can only
    *withhold* -- it makes an act unavailable to somebody whose view is
    short -- while relativising the negative direction would *grant*, since
    an act whose description says nobody has reached the object would be
    afforded by a view that has not reached it and a register that has.
    """
    v = view(state, a)
    mine = rho_view(state, a)
    if reading == GUARDED:
        return performable(
            act, state, window=None, authority_window=v,
            register=mine, register_neg=state.rho,
        )
    if reading == NAIVE:
        return performable(
            act, state, window=None, authority_window=v,
            register=mine, register_neg=mine,
        )
    if reading == UNIFORM:
        for x in act.crossings:
            if not live_for(state, a, x.licence, UNIFORM):
                return False
        return performable(
            act, state, window=v, authority_window=v,
            register=mine, register_neg=mine,
        )
    raise ValueError(reading)


# ------------------------------------------------------- currency


def authorities_in(state: State, a: str) -> set:
    """The authorities a's view *holds*: one for every undertaking in it.

    Not, as I first had it, the authorities some crossing in the view rests
    on.  That reading is too narrow, and it is too narrow in the direction
    that makes the safety theorem look true.  An authority a has not yet
    crossed on is one a can cross on -- a's view holds b's word, and holding
    it is what an uptake needs.  So an author who attends to an undertaking
    and never acts on it has, on the narrow reading, nothing outstanding and
    a view that grants what the state withholds.

    An uptake cites the entry that issued the authority, so every authority
    reachable by the narrow reading is reachable by this one; the two agree
    wherever the view has crossed on everything it holds, and differ exactly
    where somebody has been told something and not yet used it.
    """
    from .licence import Authority

    out = set()
    for i in view(state, a):
        e = state.gamma[i]
        if e.is_undertaking():
            out.add(Authority(e.author, e.undertakes[0], e.undertakes[1]))
        for x in e.crossings:
            if isinstance(x.licence, Authority):
                out.add(x.licence)
    return out


def outstanding(state: State, a: str) -> list[Entry]:
    """The entries of Gamma that bear on the liveness of an authority a's
    view rests on, and are not in a's view.

    These are the entries a has not heard about.  There are never any of
    them in Volume II, because Volume II has one window and it is Gamma."""
    v = view(state, a)
    out = []
    for lic in authorities_in(state, a):
        for e in state.gamma:
            if e.idx in v:
                continue
            relevant = (
                e.author == lic.author
                and (
                    (e.is_undertaking() and e.undertakes == (lic.obj, lic.content))
                    or (
                        e.is_retraction()
                        and state.gamma[e.retracts].undertakes
                        == (lic.obj, lic.content)
                    )
                )
            )
            if relevant:
                out.append(e)
    return sorted(set(out), key=lambda e: e.idx)


def current(state: State, a: str) -> bool:
    """a's view is current when nothing outstanding bears on what it rests on."""
    return not outstanding(state, a)


def bring_current(state: State, a: str):
    """Attend to everything outstanding, and return the state and the run.

    This terminates: Gamma is finite, an attending appends one entry and
    deposits nothing, and each one strictly enlarges a's view by an entry
    that was already in Gamma.  So the run is no longer than the record.

    That argument is a claim and can be wrong, so the bound it gives is
    asserted rather than trusted.  Without it a repair that failed to
    enlarge the view would not return a wrong answer -- it would not
    return, and a check that never returns cannot fail.
    """
    from .acts import attend, effect

    run = []
    bound = len(state.gamma)
    while True:
        out = outstanding(state, a)
        if not out:
            return state, run
        if len(run) >= bound:
            raise RuntimeError(
                f"the repair outran its bound: {len(run)} attendings at a "
                f"record of {bound} entries, and {len(out)} still outstanding"
            )
        act = attend(a, out[0].idx)
        run.append(act)
        state = effect(act, state)


# ------------------------------------------------------- the collapse


def single_author(state: State) -> bool:
    return len(state.authors()) <= 1


def substantive(e: Entry) -> bool:
    """An entry that some predicate of the calculus consults.

    An attending deposits nothing, gives up nothing, crosses nothing,
    undertakes nothing, retracts nothing and bears on nothing, so no clause
    of Definition 2.2, Definition 5.1 or Definition 17.2 reads it.  Its
    whole effect is on a view -- which is the first act in this calculus of
    which that is true, and could not have been said before there were
    views.

    The retraction clause is not decoration.  A retraction deposits nothing,
    gives up nothing, crosses nothing, undertakes nothing and bears on
    nothing -- it is read through `retracts` alone, by Definition 17.2's
    last clause -- so a reading that listed only the other five called it
    insubstantial, and `shared` was then weaker than the chapter's "every
    entry the predicates read".  Under the weaker one the coincidence
    theorem is false: at a state where everybody has heard everything but
    one retraction, an authority is live for its taker and dead in the
    record, and `collapses` said the state collapsed.  Section 8 of
    check_three.py builds it.
    """
    return bool(
        e.deposits or e.gives_up or e.crossings or e.undertakes or e.bears
        or e.retracts is not None
    )


def shared(state: State) -> bool:
    """Every substantive entry is in every author's view: nobody is behind on
    anything that anything consults.

    It has to be *substantive* and not *every*.  Strict sharedness is not
    reachable in the dynamics: each attending appends an entry which the
    others have not attended to, so somebody is always one entry behind, and
    the last one can never be caught.  Restricting the notion to the entries
    the predicates read is not a convenience -- it is what makes the second
    case of the coincidence theorem a state one can get to rather than a
    state one may be given.
    """
    authors = state.authors()
    if not authors:
        return True
    subst = frozenset(e.idx for e in state.gamma if substantive(e))
    return all(subst <= view(state, a) for a in authors)


def collapses(state: State) -> bool:
    """The hypothesis of the coincidence theorem: kept, and either one
    author or total uptake.  Under it every relativised notion is the
    unrelativised one and every result of Volumes I and II stands verbatim."""
    return state.kept() and (single_author(state) or shared(state))
