"""Liveness: Definition 2.2, and Definition 17.2 for the kind a record issues.

Definition 2.2 (Live).  An entry of Gamma bears on a licence in one of three
ways: by withdrawing it; by re-establishing it after a withdrawal; or, where
the licence is one of the closure assumptions, by recording an act which
exhibits a counterexample to it.  The third way counts as a withdrawal.

  A licence a state is *given with* is live at S if every licence
  underwriting it is live at S, and either no entry of Gamma bears on it or
  the latest entry that does is not a withdrawal.

  A crossing recorded in Gamma is live at S if the licence it was made on
  is live at S.

Definition 17.2 states its own condition and does not take that default, an
issued licence not being in force until it is issued.  It inherits the
underwriting requirement and meets it vacuously.

Every function here takes a `window`: the entries consulted.  Passing the
whole of Gamma is Volume II.  Passing a view is Volume III, and the only
reason the parameter exists.
"""

from __future__ import annotations

from typing import Iterable, Optional

from .licence import Authority, Licence
from .state import WITHDRAWING, Crossing, Entry, State


def _entries(state: State, window: Optional[frozenset[int]]) -> list[Entry]:
    if window is None:
        return list(state.gamma)
    return [e for e in state.gamma if e.idx in window]


def bearing_entries(
    state: State, lic: Licence, window: Optional[frozenset[int]] = None
) -> list[tuple[Entry, str]]:
    """The entries of the window that bear on `lic`, in the order of the
    record.  A subsequence of a total order is a total order, so this list
    has a latest member whenever it is non-empty -- which is the whole of
    why Proposition 17.1 does not recur for views."""
    out = []
    for e in _entries(state, window):
        for l2, mode in e.bears:
            if l2 == lic:
                out.append((e, mode))
    return out


def live(
    state: State,
    lic: Licence,
    window: Optional[frozenset[int]] = None,
    authority_window: Optional[frozenset[int]] = None,
) -> bool:
    """Is `lic` live at `state`?

    `window` is consulted for licences the state is given with; if
    `authority_window` is given it is consulted for licences of Definition
    17.2's kind instead.  Passing them apart is the split reading Chapter 17
    §17.2 says a framework may take but may not take silently; passing them
    the same is the uniform reading, whose cost Proposition 17.2 states.
    """
    aw = authority_window if authority_window is not None else window

    # The underwriting requirement is a condition on any licence there is.
    # It stops the recursion: nothing underwrites at two removes.
    for u in lic.underwriters():
        if not live(state, u, window, authority_window):
            return False

    if isinstance(lic, Authority):
        # Definition 17.2, in its own words: Gamma contains an undertaking
        # of w<phi> authored by a, and no entry later than the latest such
        # is a retraction of it by a.
        undertakings = [
            e
            for e in _entries(state, aw)
            if e.is_undertaking()
            and e.author == lic.author
            and e.undertakes == (lic.obj, lic.content)
        ]
        if not undertakings:
            return False
        latest = max(u.idx for u in undertakings)
        for e in _entries(state, aw):
            if e.idx > latest and e.is_retraction() and e.author == lic.author:
                target = state.gamma[e.retracts]
                if target.undertakes == (lic.obj, lic.content):
                    return False
        return True

    # A licence the state is given with: in force until something withdraws it.
    borne = bearing_entries(state, lic, window)
    if not borne:
        return True
    latest_entry, latest_mode = max(borne, key=lambda em: em[0].idx)
    return latest_mode not in WITHDRAWING


def live_crossing(
    state: State,
    crossing: Crossing,
    window: Optional[frozenset[int]] = None,
    authority_window: Optional[frozenset[int]] = None,
) -> bool:
    return live(state, crossing.licence, window, authority_window)


def dead_crossings(
    state: State, window: Optional[frozenset[int]] = None
) -> list[tuple[Entry, Crossing]]:
    """Corollary 6.2.  Every crossing made on a licence that has gone dead
    can be identified, and it remains in the record, marked with the licence
    that has failed."""
    out = []
    for e in _entries(state, window):
        for x in e.crossings:
            if not live_crossing(state, x, window):
                out.append((e, x))
    return out


def live_licences(state: State, window: Optional[frozenset[int]] = None) -> list[Licence]:
    from .licence import GIVEN_WITH_STATE

    return [l for l in GIVEN_WITH_STATE if live(state, l, window)]
