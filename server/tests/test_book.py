"""The prototype against the books' own witnesses and propositions.

Run:  python3 tests/test_book.py
Each check names the result it reproduces. A failure here means the
prototype has drifted from the books, and the books win.
"""

from __future__ import annotations

import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from registrum.core import DEAD, DEPENDS_V, LIVE, REG, RESIDUE, UNDECIDED, UNREG, Record  # noqa: E402
from registrum.service import Service, build  # noqa: E402
from registrum.orc import acts as OA  # noqa: E402
from registrum.orc.licence import CLO_RHO, CLO_W  # noqa: E402
from registrum.orc.liveness import live  # noqa: E402
from registrum.orc.state import Model, State  # noqa: E402

FAILS = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def do(svc, kind, **kw):
    r = svc.act({"kind": kind, **kw})
    assert r.get("recorded"), (kind, kw, r)
    return r["entry"]["entry"]


ALL = lambda s: range(len(s.rec.items))  # noqa: E731


def witness_7_3():
    """Vol. IV Witness 7.3, 'a residue seen whole'."""
    s = Service()
    e0 = do(s, "register", author="A", object="x", content="p")  # counterexample to CLO[W]
    e1 = do(s, "reestablish", author="C", licence="CLO[W]")
    do(s, "attend", author="B", entry=e0)
    do(s, "attend", author="B", entry=e1)
    check("W7.3 A's registration bears a counterexample to CLO[W] (Vol. II Prop. 10.8)",
          any(l == CLO_W for l, _ in s.rec.items[e0].bears))
    check("W7.3 CLO[W] undecided over the whole record (Thm 4.4)",
          s.rec.licence_verdict(CLO_W, ALL(s)) == UNDECIDED)
    check("W7.3 B's past holds the whole record, and the verdict there is still undecided (Cor. 7.2)",
          s.rec.past_of("B") == frozenset(ALL(s)) and s.rec.licence_verdict(CLO_W, s.rec.past_of("B")) == UNDECIDED)
    check("W7.3 CLO[rho], underwritten by CLO[W], is undecided too",
          s.rec.licence_verdict(CLO_RHO, ALL(s)) == UNDECIDED)
    # Prop. 7.1 (3): a withdrawal above every restoring maximum settles it, dead.
    s.act({"kind": "withdraw", "author": "B", "licence": "CLO[W]"})
    check("P7.1(3) B withdraws above the restoring maximum: settled, dead",
          s.rec.licence_verdict(CLO_W, ALL(s)) == DEAD)


def pair_residue():
    """Vol. IV Prop. 7.1 (1), Cor. 7.2, Prop. 7.4 on a pair."""
    def base():
        s = Service()
        e0 = do(s, "register", author="A", object="x", content="p")
        do(s, "attend", author="B", entry=e0)
        do(s, "attend", author="C", entry=e0)
        g = do(s, "give_up", author="B", object="x", content="p")
        r = do(s, "register", author="C", object="x", content="p")
        return s, g, r
    s, g, r = base()
    kept, _ = s.rec.effective()
    check("pair residue: B's give-up and C's re-registration are both kept", {g, r} <= kept)
    check("pair residue: x⟨p⟩ is a residue over the effective record (Thm 5.11 (1))",
          s.rec.pair_verdict(("x", "p"), kept) == RESIDUE)
    do(s, "attend", author="D", entry=g)
    do(s, "attend", author="D", entry=r)
    check("Cor. 7.2: D has attended to both sides and the pair is still a residue",
          s.rec.pair_verdict(("x", "p"), ALL(s)) == RESIDUE)
    dry = s.act({"kind": "give_up", "author": "D", "object": "x", "content": "p"}, dry_run=True)
    check("Prop. 7.4 (1): a give-up above a residue that holds a give-up cannot be performed or is unstable",
          dry.get("would_record") is not True or dry.get("stable") is False, str(dry))
    do(s, "register", author="D", object="x", content="p")
    check("Prop. 7.1 (1) / 7.4 (2): a registration above both maxima settles it, registered",
          s.rec.pair_verdict(("x", "p"), ALL(s)) == REG)

    s, g, r = base()
    do(s, "attend", author="D", entry=r)
    do(s, "register", author="D", object="x", content="p")
    check("Prop. 7.1 (1): a registration above the side it joins only does not settle it",
          s.rec.pair_verdict(("x", "p"), ALL(s)) == RESIDUE)


def discovery_strikes_unseen_no():
    """Vol. II Prop. 10.8, Vol. III Prop. 3.5, Vol. IV Def. 3.1 and 5.2."""
    s = Service()
    no = do(s, "infer_from_absence", author="A", object="y", content="q")
    disc = do(s, "register", author="B", object="z", content="r")
    kept, why = s.rec.effective()
    check("A's 'no' was stable over A's own past", s.rec.stable(no)[0] == "no")
    check("B's concurrent discovery attacks A's 'no' (Def. 3.1)", any(e == disc for e, _, _ in s.rec.attackers(no)))
    check("the 'no' is struck from the effective record (Def. 5.2) and stays in the record",
          no not in kept and no in why and len(s.rec.items) == 2)
    do(s, "attend", author="A", entry=disc)
    r = s.act({"kind": "infer_from_absence", "author": "A", "object": "y", "content": "q"})
    check("after attending to the discovery, a new 'no' cannot be performed: CLO[rho] is dead",
          r.get("recorded") is False, str(r))


def ask_warns_of_unseen():
    """Vol. III, 'Reading the negative direction over a view manufactures entitlements'."""
    s = Service()
    e0 = do(s, "register", author="b", object="x", content="phi")
    a = s.ask("a", "x", "phi")
    check("ask: over a's past the pair is unregistered, over the effective record it is registered",
          a["over_your_past"] == UNREG and a["over_the_effective_record"] == REG)
    check("ask: the 'no' open to a would be attacked by b's entry",
          any(x["entry"] == e0 for x in a.get("no_would_be_attacked_by", [])), str(a))


def bearing_is_local():
    """Vol. IV Ch. 2, (L): f bears what it bears after every linearisation of its past."""
    s = Service()
    e0 = do(s, "register", author="A", object="x", content="p")
    do(s, "attend", author="B", entry=e0)
    do(s, "attend", author="C", entry=e0)
    r = do(s, "register", author="C", object="x", content="p")   # transcribed first
    g = do(s, "give_up", author="B", object="x", content="p")    # transcribed last: x unreached in this order
    do(s, "attend", author="D", entry=r)
    do(s, "attend", author="D", entry=g)
    f = do(s, "register", author="D", object="x", content="q")
    st, _ = s.rec.replay(range(f), s.rec.model())
    prefix = OA.effect(build(s.rec.items[f].spec), st, check=False).gamma[-1].bears
    check("(L): read off the prefix, D's registration would bear a counterexample to CLO[W]",
          any(l == CLO_W for l, _ in prefix))
    check("(L): over every linearisation of its past it does not, so it bears nothing",
          s.rec.items[f].bears == (), str(s.rec.items[f].bears))


def worldless_and_declared_V():
    """Vol. II Prop. 10.3 reads V. Without V the server says so."""
    s = Service()
    do(s, "register", author="A", object="x", content="p")
    do(s, "register", author="A", object="x", content="q")  # x stays reached: no CLO[W] counterexample
    do(s, "reestablish", author="A", licence="CLO[W]")  # the first discovery killed it (Prop. 10.8)
    do(s, "give_up", author="A", object="x", content="p")
    check("worldless: giving up an object pair makes CLO[rho] depend on V",
          s.rec.licence_verdict(CLO_RHO, ALL(s)) == DEPENDS_V)
    t = Service(W={"x", "w", "A"}, V={"p": ["x"]})
    do(t, "register", author="A", object="x", content="p")
    do(t, "register", author="A", object="x", content="q")
    do(t, "reestablish", author="A", licence="CLO[W]")  # the first discovery killed it (Prop. 10.8)
    do(t, "give_up", author="A", object="x", content="p")
    check("declared V: giving up something true kills CLO[rho] (Prop. 10.3)",
          t.rec.licence_verdict(CLO_RHO, ALL(t)) == DEAD)


def localisation():
    """Vol. I Prop. 10.1 and Vol. II 'Containment': located, never a gate."""
    s = Service()
    do(s, "register", author="Bohr", object="electron", content="(radiates & ~radiates)")
    do(s, "register", author="A", object="light", content="wave")
    e = do(s, "register", author="B", object="light", content="~wave")
    loc = s.locate()
    check("a contradiction inside one content is located in the right place",
          len(loc["contradiction_inside_a_content"]) == 1)
    check("an object under a content and its negation is located, not refused",
          len(loc["object_held_under_a_content_and_its_negation"]) == 1 and e in s.rec.effective()[0])


def total_order_is_volume_two(runs=300, length=10, seed=20261211):
    """Vol. IV: make causal order total and the second volume comes back verbatim.
    One author, random acts; compare with orc run directly."""
    rng = random.Random(seed)
    objs, cons = ["x", "y", "z"], ["p", "q"]
    lics = ["CLO[W]", "CLO[rho]"]
    bad = 0
    for _ in range(runs):
        V = {c: rng.sample(objs, rng.randint(0, 2)) for c in cons}
        s = Service(W=set(objs) | {"A"}, V=V)
        st = State(Model(frozenset(objs) | {"A"}, frozenset(cons), frozenset(), {c: frozenset(e) for c, e in V.items()}))
        for _ in range(length):
            k = rng.choice(["register", "give_up", "withdraw", "reestablish", "infer_from_absence", "eliminate"])
            spec = {"kind": k, "author": "A"}
            if k in ("withdraw", "reestablish"):
                spec["licence"] = rng.choice(lics)
            else:
                spec["content"] = rng.choice(cons)
                if k != "eliminate":
                    spec["object"] = rng.choice(objs)
            act = build(spec)
            ok_orc = OA.performable(act, st)
            r = s.act(spec)
            if bool(r.get("recorded")) != ok_orc:
                bad += 1
                break
            if ok_orc:
                st = OA.effect(act, st)
        n = range(len(s.rec.items))
        for l in (CLO_W, CLO_RHO):
            mine = s.rec.licence_verdict(l, n)
            if mine != (LIVE if live(st, l) else DEAD):
                bad += 1
        if set(s.rec.effective()[0]) != set(n):
            bad += 1
    check(f"total order: {runs} random single-author runs agree with orc (Vol. II verbatim)", bad == 0, f"{bad} mismatches")


def isolation_hides_the_unseen():
    """Isolation (CONFORMANCE §4.9): nothing an author is told depends on entries outside their past."""
    from registrum.core import Refused
    s = Service()
    s.isolated = True
    e0 = do(s, "register", author="b", object="x", content="phi")
    a = s.ask("a", "x", "phi")
    check("isolated ask: only the verdict over a's own past",
          "over_the_effective_record" not in a and "no_would_be_attacked_by" not in a
          and a["over_your_past"] == UNREG, str(a))
    n = s.act({"kind": "infer_from_absence", "author": "a", "object": "x", "content": "phi"})
    check("isolated act: the entry is recorded but not said to be struck",
          n.get("recorded") and "kept" not in n["entry"] and "struck" not in n["entry"], str(n))
    check("isolated: the 'no' is still struck in the record itself (Def. 5.2)",
          n["entry"]["entry"] not in s.rec.effective()[0])
    try:
        s.record()
        ok = False
    except Refused:
        ok = True
    check("isolated: the whole record is refused without an author", ok)
    check("isolated: an author's record does not list the effective record",
          "effective_record" not in s.record("a"))
    mine = s.record("a")["entries"]
    check("isolated: an author's record holds only their own past",
          all(x["entry"] != e0 for x in mine) and all("kept" not in x for x in mine))


def closed_no_is_explained():
    """CLO[W] underwrites CLO[rho] (Vol. II Ch. 2; Vol. IV (U)): a 'no' closed by one's own discovery says why (§4.10)."""
    s = Service()
    d = do(s, "register", author="T", object="uranus", content="planet")
    a = s.ask("T", "tenth", "tenth_planet")
    check("closed 'no': ask says CLO[W] underwrites CLO[rho] and names the discovery",
          "why" in a and "underwrites" in a["why"] and f"{d} (" in a["why"], str(a))
    r = s.act({"kind": "infer_from_absence", "author": "T", "object": "tenth", "content": "tenth_planet"})
    check("closed 'no': a refused infer_from_absence carries the same reason",
          not r.get("recorded") and "underwrites" in r.get("why", ""), str(r))
    do(s, "reestablish", author="T", licence="CLO[W]")
    a = s.ask("T", "tenth", "tenth_planet")
    check("closed 'no': after re-establishing CLO[W] the 'no' is open and nothing is explained",
          "'no' is open" in a["answer"] and "why" not in a, str(a))


def dry_run_says_what_it_settles():
    """Only an act above the side it overrules settles it (Vol. IV Prop. 7.1): a dry run says what it would settle (§4.11)."""
    s = Service()
    do(s, "register", author="A", object="x", content="p")
    do(s, "reestablish", author="A", licence="CLO[W]")
    do(s, "register", author="B", object="y", content="p")      # concurrent discovery: CLO[W] undecided
    blind = s.act({"kind": "withdraw", "author": "C", "licence": "CLO[W]"}, dry_run=True)
    check("dry run: an act above neither side is stable and says it settles nothing",
          blind["stable"] and "settles_nothing" in blind and not blind["would_settle"], str(blind))
    do(s, "attend", author="C", entry=1)
    do(s, "attend", author="C", entry=2)
    above = s.act({"kind": "withdraw", "author": "C", "licence": "CLO[W]"}, dry_run=True)
    check("dry run: the same act above both sides settles CLO[W] (Prop. 7.1)",
          any(x.startswith("CLO[W]") for x in above["would_settle"]) and "settles_nothing" not in above, str(above))
    st = s.status()
    check("status: CLO[rho] is said to follow CLO[W], its underwriter",
          any(u.startswith("CLO[rho]") and "CLO[W]" in u for u in st.get("underwriting", [])), str(st.get("underwriting")))
    check("status: the underwriting note reports and does not advise; re-establishing needs a source (§4.11)",
          all("does not advise" in u and "only if your sources" in u and "first" not in u
              for u in st.get("underwriting", [])), str(st.get("underwriting")))


def isolation_hides_numbering():
    """Under isolation entries are named by opaque ids: gaps do not show."""
    from registrum.core import Refused
    s = Service()
    s.isolated, s.salt = True, "test"
    e0 = s.act({"kind": "register", "author": "A", "object": "x", "content": "p"})["entry"]["entry"]
    s.act({"kind": "register", "author": "B", "object": "y", "content": "p"})
    e2 = s.act({"kind": "register", "author": "A", "object": "x", "content": "q"})["entry"]
    check("isolation: entries are named by ids, not numbers",
          isinstance(e0, str) and isinstance(e2["entry"], str) and all(isinstance(c, str) for c in e2["causal_past"]))
    r = s.act({"kind": "attend", "author": "C", "entry": 0})
    check("isolation: attending by number is refused", not r.get("recorded") and "id" in r["refused"], str(r))
    r = s.act({"kind": "attend", "author": "C", "entry": e0})
    check("isolation: attending by id is recorded, and its spec names the id",
          r.get("recorded") and r["entry"]["spec"]["entry"] == e0, str(r))


def isolation_hides_numbers_in_a_residue():
    """What an act would settle or leave names the writers by id under isolation (§4.9, §4.11)."""
    import re
    for isolated in (False, True):
        s = Service()
        s.isolated, s.salt = isolated, "test"
        w = lambda kind, a, **k: s.act({"kind": kind, "author": a, **k})["entry"]["entry"]  # noqa: E731
        e0 = w("register", "A", object="x", content="p")
        w("register", "Z", object="z", content="p")   # nobody attends it
        w("attend", "B", entry=e0)
        w("attend", "C", entry=e0)
        r = w("register", "C", object="x", content="p")
        g = w("give_up", "B", object="x", content="p")
        w("attend", "D", entry=r)
        w("attend", "D", entry=g)
        dry = lambda **k: s.act({"kind": "register", "author": "D", **k}, dry_run=True)  # noqa: E731
        pair = [f"pair x⟨p⟩: maximal writers [{r}, {g}] disagree"]
        settle, leave = dry(object="x", content="p"), dry(object="y", content="p")
        how = "by id under isolation" if isolated else "by number in an open record"
        check(f"residue: would_settle and would_leave name the writers {how}",
              settle["would_settle"] == pair and leave["would_leave"] == pair, str((settle, leave)))
        if isolated:
            told = settle["would_settle"] + settle["would_leave"] + settle["would_open"] + leave["would_leave"]
            check("residue: under isolation no entry is given by number",
                  not re.search(r"[\[ ]\d+[,\]]", " ".join(told)), str(told))


def refused_give_up_over_residue_is_explained():
    """A give-up cannot settle a residue that holds a give-up (Vol. IV Prop. 7.4 (1)): the refusal says why (§4.12)."""
    s = Service()
    e0 = do(s, "register", author="A", object="x", content="p")
    do(s, "attend", author="B", entry=e0)
    do(s, "attend", author="C", entry=e0)
    r = do(s, "register", author="C", object="x", content="p")   # a re-registration
    g = do(s, "give_up", author="B", object="x", content="p")    # a give-up, transcribed last
    do(s, "attend", author="D", entry=r)
    do(s, "attend", author="D", entry=g)
    res = s.act({"kind": "give_up", "author": "D", "object": "x", "content": "p"})
    check("residue: the give-up is refused and the reason cites Prop. 7.4 and names both writers",
          not res.get("recorded") and "7.4" in res.get("why", "") and str(r) in res["why"] and str(g) in res["why"],
          str(res))
    ok = s.act({"kind": "register", "author": "D", "object": "x", "content": "p"}, dry_run=True)
    check("residue: a registration above both sides would settle it, and carries no such note",
          any("x⟨p⟩" in x for x in ok["would_settle"]) and "why" not in ok, str(ok))


def depends_on_v_names_what_to_reestablish_after():
    """A 'no' whose licence depends on V names the give-ups it turns on, and a re-establishment
    after them fixes it (§4.13). The order of Vulcan run 1: re-establish, then give up, then 'no'."""
    s = Service()
    do(s, "register", author="A", object="v", content="r")    # the prediction, which stays
    e0 = do(s, "register", author="A", object="v", content="p")
    do(s, "attend", author="B", entry=e0)
    do(s, "reestablish", author="B", licence="CLO[W]")
    do(s, "reestablish", author="B", licence="CLO[rho]")
    g = do(s, "give_up", author="B", object="v", content="p")
    res = s.ask("B", "v", "p")
    check("V-note: ask names the give-up after which CLO[rho] must be re-established",
          res.get("no_would_be_stable") == "depends on V" and res.get("reestablish_after", {}).get("CLO[rho]") == [g],
          str(res))
    dry = s.act({"kind": "infer_from_absence", "author": "B", "object": "v", "content": "p"}, dry_run=True)
    check("V-note: the dry run of the 'no' carries the same note", dry.get("reestablish_after", {}).get("CLO[rho]") == [g],
          str(dry))
    do(s, "reestablish", author="B", licence="CLO[rho]")
    res = s.ask("B", "v", "p")
    check("V-note: after re-establishing above the give-up the 'no' is stable and the note is gone",
          res.get("no_would_be_stable") is True and "reestablish_after" not in res, str(res))


def engine_is_the_books_copy():
    """The copied engine is byte for byte what registrum/orc/__init__.py recorded (§1)."""
    import hashlib
    from registrum import orc
    d = os.path.dirname(orc.__file__)
    bad = [f for f, h in orc.SHA256.items()
           if hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest() != h]
    check("engine: the six modules copied from Vol. III are unchanged", not bad and len(orc.SHA256) == 6, str(bad))


def concurrent_give_ups_are_explained():
    """Two give-ups of one pair, neither seeing the other, attack each other (Def. 3.1)."""
    s = Service()
    e0 = do(s, "register", author="A", object="x", content="phi")
    do(s, "attend", author="B", entry=e0)
    g1 = do(s, "give_up", author="B", object="x", content="phi")
    do(s, "attend", author="C", entry=e0)
    g2 = do(s, "give_up", author="C", object="x", content="phi")
    st = s.status()["struck"]
    check("concurrent give-ups: both struck, each report names the other as giving up the same pair",
          all(str(g) in st and "gives up the same pair" in st[str(g)] for g in (g1, g2)), str(st))


def ask_separates_past_from_record_and_names_negative_content():
    """The 'no' verdict is over the author's own past; a negative content on a source needs no licence."""
    s = Service()
    e0 = do(s, "register", author="b", object="x", content="phi")
    a = s.ask("a", "x", "phi")
    check("ask: stable is said to be over the author's past only",
          "own past only" in a.get("stable_means", "") and "would strike" in a["answer"], str(a))
    check("ask: names the negative content as a registration needing no licence",
          "x⟨~phi⟩" in a.get("negative_content", ""), str(a))


def decided_by_striking_is_reported():
    """Two concurrent give-ups strike each other; the pair stands registered though both authors gave it up."""
    s = Service()
    do(s, "register", author="b", object="x", content="p")
    do(s, "give_up", author="b", object="x", content="p")
    do(s, "register", author="a", object="x", content="p")
    do(s, "give_up", author="a", object="x", content="p")
    d = s.status().get("decided_by_striking", [])
    check("status: a pair decided only by striking is reported",
          len(d) == 1 and "registered in the effective record because writers [1, 3]" in d[0], str(d))
    s2 = Service()
    do(s2, "register", author="b", object="x", content="p")
    check("status: no note when nothing is struck", "decided_by_striking" not in s2.status())
    # A struck act on the same side as the effective verdict does not hide the note.
    s3 = Service()
    do(s3, "register", author="b", object="x", content="p")
    do(s3, "attend", author="c", entry=0)
    do(s3, "notice", author="c", object="x", content="p")
    do(s3, "give_up", author="b", object="x", content="p")
    do(s3, "attend", author="d", entry=2)
    dr = s3.act({"kind": "give_up", "author": "d", "object": "x", "content": "<p>"}, dry_run=True)
    check("dry run: an act over a struck deposit is said to be struck in the cascade",
          dr.get("would_be_kept") is False and "struck entries" in dr.get("would_be_struck_in_the_cascade", ""), str(dr))
    do(s3, "give_up", author="d", object="x", content="<p>")
    d3 = s3.status().get("decided_by_striking", [])
    check("status: a struck act on the same side does not hide a pair decided by striking",
          len(d3) == 1 and "x⟨<p>⟩" in d3[0], str(d3))


def denials_without_a_licence_are_noted():
    """Only a 'no' crosses on CLO[rho]; a denial in another form is kept when CLO[rho] falls, and the answer says so."""
    def base():
        s = Service()
        do(s, "register", author="a", object="x", content="p")
        return s
    s = base()
    do(s, "give_up", author="a", object="x", content="p")
    check("ground note: a give-up carries it", "ground_note" in s.act({"kind": "undertake", "author": "a", "object": "x",
          "content": "~p"}, dry_run=True) and "ground_note" in base().act({"kind": "give_up", "author": "a",
          "object": "x", "content": "p"}))
    s = base()
    r = s.act({"kind": "register", "author": "a", "object": "y", "content": "~p"})
    u = s.act({"kind": "undertake", "author": "a", "object": "y", "content": "~p"})
    check("ground note: a negated content carries it once, not again when its past registers it",
          "ground_note" in r and u["recorded"] and "ground_note" not in u, str((r, u)))
    s = base()
    check("ground note: none on a positive content, a held notice or giving up fic",
          not any("ground_note" in s.act(x) for x in (
              {"kind": "register", "author": "a", "object": "x", "content": "q"},
              {"kind": "undertake", "author": "a", "object": "x", "content": "p"},
              {"kind": "notice", "author": "a", "object": "x", "content": "p"},
              {"kind": "give_up", "author": "a", "object": "x", "content": "<p>"},
              {"kind": "give_up", "author": "a", "object": "0", "content": "q"})))
    s = base()
    e1, e2 = (s.act({"kind": "eliminate", "author": "a", "content": "q"}) for _ in range(2))
    check("ground note: an elimination carries it once, not again when its past holds it",
          e1["recorded"] and "ground_note" in e1 and "ground_note" not in e2, str((e1, e2)))
    # What the note says holds: CLO[rho] falls by an unseen find, the 'no' is struck, the undertaking is kept.
    s = Service()
    n = s.act({"kind": "infer_from_absence", "author": "a", "object": "x", "content": "p"})
    u = s.act({"kind": "undertake", "author": "a", "object": "x", "content": "~p"})
    do(s, "eliminate", author="a", content="p")
    do(s, "register", author="b", object="y", content="q")
    kept, _ = s.rec.effective()
    check("ground note: the 'no' falls with CLO[rho]; the undertaking and the elimination on the same ground are kept",
          n["recorded"] and "ground_note" not in n and 0 not in kept and {1, 2} <= set(kept) and "ground_note" in u,
          str(kept))
    # Same answer whether or not an unseen author has registered the negated content.
    s = base()
    s.isolate(True)
    do(s, "register", author="b", object="x", content="~p")
    check("ground note: says nothing about entries outside the author's past",
          "ground_note" in s.act({"kind": "give_up", "author": "a", "object": "x", "content": "p"}))


def a_no_about_a_content():
    """Vol. II Ch. 21: 'no' about a content registers the mark under it, crossing on CLO[rho]."""
    no = {"kind": "eliminate_from_absence", "author": "a", "content": "p"}
    s = Service()
    do(s, "register", author="a", object="x", content="q")
    do(s, "reestablish", author="a", licence="CLO[W]")
    r = s.act(dict(no))
    it = s.rec.items[-1]
    check("Prop 21.1: performable when no object bears the content; deposits the mark; one crossing, on CLO[rho]",
          r["recorded"] and it.act.deposits == (("0", "p"),) and [str(c.licence) for c in it.act.crossings] == ["CLO[rho]"]
          and "ground_note" not in r, str(r))
    check("Prop 21.1: asks nothing of the mark's own pair", s.act(dict(no))["recorded"])
    s = Service()
    do(s, "register", author="a", object="x", content="p")
    do(s, "reestablish", author="a", licence="CLO[W]")
    r = s.act(dict(no))
    check("Prop 21.1: refused while an object bears the content", not r["recorded"] and "'x', 'p'" in r["refused"], str(r))
    s = Service()
    do(s, "register", author="a", object="x", content="q")
    r = s.act(dict(no))
    check("Prop 10.8: refused when a discovery has taken CLO[rho], and the answer says why",
          not r["recorded"] and "CLO[W]" in r.get("why", ""), str(r))
    # Two authors register the same pair, one from a failed search, one from a theory (Ch. 21).
    s = Service()
    do(s, "eliminate_from_absence", author="a", content="p")
    do(s, "eliminate", author="b", content="p")
    do(s, "register", author="c", object="y", content="q")
    kept, why = s.rec.effective()
    check("Ch. 21: an unseen discovery strikes the one made on CLO[rho] and not the one made from a theory",
          0 in why and 1 in kept, str(why))
    # An object reached already, registered under the content by an author unseen: CLO[W] is untouched by it.
    s = Service()
    do(s, "register", author="b", object="x", content="q")
    do(s, "attend", author="a", entry=0)
    do(s, "reestablish", author="a", licence="CLO[W]")
    do(s, "attend", author="b", entry=2)
    do(s, "eliminate_from_absence", author="a", content="p")
    do(s, "register", author="b", object="x", content="p")
    kept, why = s.rec.effective()
    check("Def 3.1: an unseen registration of a known object under the content strikes it, licence or no",
          4 in why and 5 in kept and "[5]" in why[4]
          and s.rec.licence_verdict(CLO_RHO, range(6)) == "live", str(why))


if __name__ == "__main__":
    engine_is_the_books_copy()
    witness_7_3()
    pair_residue()
    discovery_strikes_unseen_no()
    ask_warns_of_unseen()
    bearing_is_local()
    worldless_and_declared_V()
    localisation()
    total_order_is_volume_two()
    isolation_hides_the_unseen()
    closed_no_is_explained()
    dry_run_says_what_it_settles()
    isolation_hides_numbering()
    isolation_hides_numbers_in_a_residue()
    refused_give_up_over_residue_is_explained()
    depends_on_v_names_what_to_reestablish_after()
    concurrent_give_ups_are_explained()
    ask_separates_past_from_record_and_names_negative_content()
    decided_by_striking_is_reported()
    denials_without_a_licence_are_noted()
    a_no_about_a_content()
    print(f"\n{len(FAILS)} failed" if FAILS else "\nall passed")
    sys.exit(1 if FAILS else 0)
