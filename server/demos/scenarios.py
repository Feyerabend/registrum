"""The six demonstrations, as runnable scenarios with their claims checked.

Run:  python3 demos/scenarios.py          (checks every claim)
      python3 demos/scenarios.py --json   (dumps the records for the Hasse diagrams)

Each scenario is a list of tool calls, exactly as a client would send them,
and a list of claims about the result. DEMO.md is the manuscript built on
these; if a claim fails here, the manuscript is wrong.
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from registrum.core import CLO_RHO, CLO_W, DEAD, LIVE, REG, RESIDUE, UNDECIDED  # noqa: E402
from registrum.service import Service, build  # noqa: E402
from registrum.orc import acts as OA  # noqa: E402


def run(calls):
    s = Service()
    out = []
    for tool, args in calls:
        out.append(s.act({"kind": tool, **args}))
    return s, out


ALL = lambda s: range(len(s.rec.items))  # noqa: E731


def bears(s, i, lic):
    return any(l == lic for l, _ in s.rec.items[i].bears)


# ------------------------------------------------------------------ 1

WHALE = [
    ("register", dict(author="Linnaeus", object="whale", content="mammal")),
    ("register", dict(author="Fisher", object="whale", content="fish")),
]


def whale():
    s, _ = run(WHALE)
    d = s.diverge("Linnaeus", "Fisher")
    c = s.contents_of("whale")
    return s, [
        ("both pairs are kept: nothing conflicts", s.rec.effective()[0] == {0, 1}),
        ("contents_of(whale) holds both contents (failure of functionality)", c["contents"] == ["fish", "mammal"]),
        ("diverge finds the pasts part on both pairs, and the whole record settles each",
         len(d["parts"]) == 2 and all(r["how"].startswith("the pasts part") for r in d["parts"])),
        ("the two pasts are incomparable: neither author has seen the other", d["pasts_comparable"] is False),
    ]


# ------------------------------------------------------------------ 2

BOHR = [
    ("register", dict(author="Bohr", object="electron", content="(radiates & ~radiates)")),
    ("register", dict(author="Bohr", object="electron", content="stationary")),
    ("notice", dict(author="Bohr", object="electron", content="(radiates & ~radiates)")),
]


def bohr():
    s, out = run(BOHR)
    loc = s.locate()
    return s, [
        ("the inconsistent content is registered: nothing refuses it", out[0]["recorded"]),
        ("work goes on: a further registration and a notice are performable after it",
         out[1]["recorded"] and out[2]["recorded"]),
        ("locate puts the contradiction inside one content, in the right place",
         len(loc["contradiction_inside_a_content"]) == 1
         and loc["contradiction_inside_a_content"][0]["place"] == "right (cognitive)"),
        ("all three entries are kept", s.rec.effective()[0] == {0, 1, 2}),
    ]


# ------------------------------------------------------------------ 3

OXYGEN = [
    ("register", dict(author="Scheele", object="gas", content="fire_air")),
    ("register", dict(author="Priestley", object="gas", content="dephlogisticated_air")),
]


def oxygen():
    s, _ = run(OXYGEN)
    st, _ = s.rec.replay([0], s.rec.model())
    prefix = OA.effect(build(s.rec.items[1].spec), st, check=False).gamma[-1].bears
    return s, [
        ("Scheele's registration bears a counterexample to CLO[W]: a discovery", bears(s, 0, CLO_W)),
        ("so does Priestley's, under (L): his own past did not reach the gas", bears(s, 1, CLO_W)),
        ("read off the order of transcription instead, Priestley's would bear nothing (the second volume's verdict)",
         not any(l == CLO_W for l, _ in prefix)),
        ("the two are concurrent", s.rec.concurrent(0, 1)),
    ]


# ------------------------------------------------------------------ 4

NEPTUNE = [
    ("register", dict(author="Herschel", object="uranus", content="planet")),
    ("attend", dict(author="Airy", entry=0)),
    ("reestablish", dict(author="Airy", licence="CLO[W]")),
    ("infer_from_absence", dict(author="Airy", object="eighth", content="planet")),
    ("register", dict(author="Galle", object="eighth", content="planet")),
]


def neptune():
    s0, _ = run(NEPTUNE[:1])
    closed_after_first = s0.rec.licence_verdict(CLO_RHO, ALL(s0))
    s, out = run(NEPTUNE[:3])
    asked_before = s.ask("Airy", "eighth", "planet")
    s, out = run(NEPTUNE)
    kept, why = s.rec.effective()
    return s, [
        ("Herschel's discovery alone kills CLO[rho]: no 'no' is open on a fresh register",
         closed_after_first == DEAD),
        ("after attending and re-establishing CLO[W], Airy's 'no' is performable and recorded", out[3]["recorded"]),
        ("Galle's concurrent registration of the eighth planet attacks Airy's 'no'",
         any(e == 4 for e, _, _ in s.rec.attackers(3))),
        ("Airy's 'no' is struck from the effective record and stays in the record, marked",
         3 not in kept and 3 in why and len(s.rec.items) == 5),
        ("Airy's re-establishment and Galle's discovery are concurrent: CLO[W] is itself a residue (Thm 5.11 (2))",
         s.rec.licence_verdict(CLO_W, kept) == UNDECIDED),
        ("before Airy's 'no', ask says it is open and that nothing yet threatens it",
         asked_before["answer"].startswith("'no' is open") and "no_would_be_attacked_by" not in asked_before),
    ]


# ------------------------------------------------------------------ 5

RESIDUE_CALLS = [
    ("register", dict(author="Berkeley", object="e105", content="hahnium")),
    ("attend", dict(author="Dubna", entry=0)),
    ("give_up", dict(author="Dubna", object="e105", content="hahnium")),
    ("attend", dict(author="Ghiorso", entry=0)),
    ("register", dict(author="Ghiorso", object="e105", content="hahnium")),
    ("attend", dict(author="Commission", entry=2)),
    ("attend", dict(author="Commission", entry=4)),
]


def residue():
    s, _ = run(RESIDUE_CALLS)
    n = ALL(s)
    seen_all = s.rec.pair_verdict(("e105", "hahnium"), n)
    dry_give = s.act({"kind": "give_up", "author": "Commission", "object": "e105", "content": "hahnium"}, dry_run=True)
    s.act({"kind": "register", "author": "Commission", "object": "e105", "content": "hahnium"})
    after = s.rec.pair_verdict(("e105", "hahnium"), ALL(s))
    return s, [
        ("Dubna's give-up and Ghiorso's re-registration are concurrent, with opposite polarity: a residue",
         s.rec.concurrent(2, 4) and seen_all == RESIDUE),
        ("the Commission has attended to both sides, and the pair is still undecided (Cor. 7.2)",
         seen_all == RESIDUE and {2, 4} <= s.rec.past_of("Commission")),
        ("a give-up by the Commission would not be stable (Prop. 7.4)", dry_give.get("stable") is False),
        ("a registration above both sides settles it, toward registration (Prop. 7.1, 7.4)", after == REG),
    ]


# ------------------------------------------------------------------ 6

FICTION = [
    ("eliminate", dict(author="Reader", content="winged_horse")),
    ("undertake", dict(author="LeVerrier", object="vulcan", content="planet")),
]


def fiction():
    s, out = run(FICTION)
    ou = s.objects_under("winged_horse")
    items = s.rec.items
    return s, [
        ("fic: ∅⟨winged_horse⟩ is in the register, deposited by elimination", ou["terms"] == ["∅ (fic: eliminated)"]),
        ("the undertaking deposits no pair: it issues an authority instead",
         items[1].act.deposits == () and items[1].act.undertakes == ("vulcan", "planet")),
        ("the two acts leave different traces: one in the register, one an authority on the record",
         s.status()["authorities_over_effective_record"] != {}),
        ("unc is nothing at all: no act, no entry (Vol. I Ch. 10)", len(items) == 2),
    ]


POINTS = {
    "1": "The disagreement can be stated: two contents for one object, two authors who have not seen each other, and nothing to settle, since that would read V.",
    "2": "The contradiction has an address in the right-hand place, and work goes on: nothing escapes into the world.",
    "3": "Under (L) both registrations are discoveries over their own pasts. Read off the order of transcription, Priestley's would bear nothing.",
    "4": "The first discovery kills the closed world. Airy's 'no', made after re-establishing it, is attacked by a discovery Airy never saw, and is struck.",
    "5": "Learning does not settle. Only an act above the side it overrules settles a residue, and only toward registration.",
    "6": "fic deposits ∅⟨φ⟩ in the register; an undertaking issues an authority on the record; unc leaves no trace at all.",
}

SCENARIOS = [
    ("1", "The whale", WHALE, whale),
    ("2", "Bohr's atom", BOHR, bohr),
    ("3", "Scheele and Priestley", OXYGEN, oxygen),
    ("4", "Neptune and the closed world", NEPTUNE, neptune),
    ("5", "A residue, and what settles it", RESIDUE_CALLS + [
        ("register", dict(author="Commission", object="e105", content="hahnium"))], residue),
    ("6", "Fiction and commitment", FICTION, fiction),
]


def dump(s: Service) -> dict:
    kept, why = s.rec.effective()
    its = s.rec.items
    n = len(its)
    cover = [(i, j) for j in range(n) for i in its[j].down
             if not any(i in its[k].down for k in its[j].down)]
    return {
        "entries": [{
            "idx": it.idx, "author": it.act.author, "kind": it.act.kind,
            "label": label(it), "bears": [f"{m} {l}" for l, m in it.bears],
            "kept": it.idx in kept, "struck": why.get(it.idx),
        } for it in its],
        "edges": cover,
        "residue": s.rec.residue(kept),
        "licences": {k: v["over the effective record"] for k, v in s.status()["licences"].items()},
    }


def label(it) -> str:
    sp = it.spec
    k = sp["kind"]
    if "licence" in sp:
        return f"{k} {sp['licence']}"
    if k == "eliminate":
        return f"eliminate ∅⟨{sp['content']}⟩"
    if k in ("attend", "retract"):
        return f"{k} [{sp['entry']}]"
    return f"{k} {sp['object']}⟨{sp['content']}⟩"


if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps([{"n": n, "title": t, "record": dump(f()[0])} for n, t, _, f in SCENARIOS],
                         ensure_ascii=False, indent=1))
        sys.exit(0)
    bad = 0
    for n, title, _, f in SCENARIOS:
        print(f"{n}. {title}")
        _, claims = f()
        for text, ok in claims:
            print(("   ok   " if ok else "   FAIL ") + text)
            bad += not ok
    print("\nall claims hold" if not bad else f"\n{bad} claims fail")
    sys.exit(1 if bad else 0)
