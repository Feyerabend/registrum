"""A report of one record that can be read on its own: markdown, a diagram, and LaTeX for the PDF.

Everything about the record is computed from it: what each author had seen, what is struck and why,
what stands, what is open. If the record belongs to a case (case.py), the report also gives the
question, the terms, each author's sources and what the authors reported. Without a case it says
only what the record shows.

    python3 -m registrum report NAME [--store-dir DIR] [--cases DIR] [--out DIR]
"""

from __future__ import annotations

import datetime
import json
import os
import re
from typing import Optional

from . import diagram, tex
from .case import Case
from .core import LICENCES
from .orc.state import NIL
from .service import Service

CLAIMS = {"CLO[W]": "the objects reached are all there are",
          "CLO[ρ]": "what is not registered does not hold",
          "CLO[C]": "the contents formed are all the evidence would support",
          "CLO[V]": "what has not been shown to hold of an object is false of it"}
ACTS = {
    "register": "**registers** a claim: enters that the object is held to be so",
    "give_up": "**gives up** a claim: takes it out of the register, whoever entered it. The history keeps it",
    "eliminate": "**eliminates** a content: enters that nothing answers to it",
    "undertake": "**undertakes** a claim: gives their own word for it. Only the same author can take the word back",
    "retract": "**retracts** an undertaking of their own",
    "uptake": "**takes up** a claim on the word of another author, and does not vouch for it personally",
    "notice": "**notices** that the register holds a claim, without making the claim",
    "attend": "**attends to** an entry: reads it, so that it becomes part of what the author has seen. It changes nothing else",
    "infer_from_absence": "**says 'no'**: concludes from absence that something is not so",
    "eliminate_from_absence": "**says 'no' to all**: concludes from absence that nothing answers to a content",
    "withdraw": "**withdraws** a licence (see below)",
    "reestablish": "**re-establishes** a licence (see below)",
}


def nice(t):
    return t.replace("_", " ")


def content(c):
    c = nice(c)
    return c.replace("~", "not ").replace("&", " and ").replace("|", " or ").replace("<", "⟨").replace(">", "⟩").replace("  ", " ")


def pair(p):
    return f"{'∅' if p[0] == NIL else nice(p[0])}⟨{content(str(p[1]))}⟩"


def rho(s):
    return str(s).replace("CLO[rho]", "CLO[ρ]")


def span(ns):
    """[0,1,2,5] -> '0–2, 5'"""
    ns, out = sorted(ns), []
    while ns:
        a = b = ns.pop(0)
        while ns and ns[0] == b + 1:
            b = ns.pop(0)
        out.append(f"{a}" if a == b else f"{a}, {b}" if b == a + 1 else f"{a}–{b}")
    return ", ".join(out)


def ref(ns):
    return f"[{span(ns)}]"


def words(xs, last="and"):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1] if xs else ""


def num(n, one, many=None):
    w = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    return f"{w[n] if n < len(w) else n} {one if n == 1 else many or one + 's'}"


def table(head, rows, widths):
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    return "\n".join([f"<!-- widths: {' '.join(map(str, widths))} -->", "| " + " | ".join(head) + " |",
                      "|" + "---|" * len(head)] + ["| " + " | ".join(map(cell, r)) + " |" for r in rows])


class Run:
    """One record replayed, with what a report asks of it."""

    def __init__(self, name: str, data: dict, case: Optional[Case] = None):
        self.name, self.case = name, case
        self.specs = data["specs"]
        m = data.get("model") or {}
        S = self.S = Service(W=m.get("W"), V=m.get("V"))
        for i, x in enumerate(self.specs):
            r = S.act(dict(x))
            if not r["recorded"]:
                raise ValueError(f"entry {i} of {name} cannot be replayed: {r['refused']}")
        R = self.R = S.rec
        self.kept, self.why = R.effective()
        self.n = len(self.specs)
        self.salt = data.get("salt", "")
        namer = Service()
        namer.isolated, namer.salt = True, self.salt
        self.ids = {namer.eid(i): i for i in range(self.n)} if self.salt else {}
        canon = {x["author"].lower(): x["author"] for x in self.specs}
        # (phase, author, the author's own report); without a case, one turn per author
        self.turns = [(ph, canon.get(a, a.capitalize()), t) for ph, a, t in case.reports()] if case else []
        told = {a for _, a, _ in self.turns}
        for x in self.specs:
            if x["author"] not in told:
                told.add(x["author"])
                self.turns.append((None, x["author"], ""))
        self.authors = list(dict.fromkeys(a for _, a, _ in self.turns))
        self.turn_of = self._turns()
        self.residue = [p for p in sorted(R.pairs(self.kept)) if R.pair_verdict(p, self.kept) == "residue"]
        self.packs = {}
        seen: dict = {}
        for k, (_, a, _) in enumerate(self.turns):
            p = case.packet(a, seen.get(a, 0)) if case else None
            seen[a] = seen.get(a, 0) + 1
            if p and p["title"]:
                self.packs[k] = p

    def au(self, i):
        return self.specs[i]["author"]

    def kind(self, i):
        return self.specs[i]["kind"]

    def _turns(self):
        """Which turn each entry belongs to: an author with two turns starts the later one once
        somebody who only writes in that phase has begun."""
        out = {}
        for i in range(self.n):
            mine = [k for k, (_, a, _) in enumerate(self.turns) if a == self.au(i)]
            k = mine[0]
            for m in mine[1:]:
                ph = self.turns[m][0]
                if ph is not None and any((self.turns[out[j]][0] or 0) >= ph for j in range(i)):
                    k = m
            out[i] = k
        return out

    # ---------------------------------------------------------------- words for entries

    def claim(self, i):
        x = self.specs[i]
        if x["kind"] in ("eliminate", "eliminate_from_absence"):
            return f"∅⟨{content(x['content'])}⟩"
        if "object" in x:
            o = x["object"]
            return f"{'∅' if o in ('0', '∅', NIL) else nice(o)}⟨{content(x['content'])}⟩"
        return rho(x["licence"]) if "licence" in x else f"[{x['entry']}]"

    def does(self, i):
        k, c = self.kind(i), self.claim(i)
        x = self.specs[i]
        return {"register": f"registers {c}", "give_up": f"gives up {c}", "undertake": f"undertakes {c}",
                "eliminate": f"eliminates {c}", "notice": f"notices that {c} is held",
                "attend": f"attends to entry {x.get('entry')}", "retract": f"retracts the undertaking of entry {x.get('entry')}",
                "uptake": f"takes up {c} on {x.get('from_author')}'s word of entry {x.get('issuing_entry')}",
                "infer_from_absence": f"says 'no' to {c}",
                "eliminate_from_absence": f"says 'no': nothing is {content(x.get('content', ''))}",
                "withdraw": f"withdraws {c}", "reestablish": f"re-establishes {c}"}[k]

    def label(self, i):
        """For the diagram."""
        c = self.claim(i)
        return {"register": c, "give_up": f"gives up {c}", "undertake": f"gives word: {c}", "eliminate": f"eliminates {c}",
                "notice": f"notices {c}", "retract": f"retracts {c}", "uptake": f"takes up {c}",
                "infer_from_absence": f"‘no’ to {c}", "eliminate_from_absence": f"‘no’: {c}",
                "withdraw": f"withdraws {c}", "reestablish": f"re-establishes {c}", "attend": ""}[self.kind(i)]

    def effect(self, i):
        out = []
        for lic, m in self.R.items[i].bears:
            if not str(lic).startswith("CLO["):
                continue
            out.append({"withdraws": "withdraws ", "re-establishes": "re-establishes "}.get(str(m), "counts against ") + rho(lic))
        out += [f"counts against {rho(lic)} if the claim was true" for lic, _ in self.R.items[i].maybe]
        return "; ".join(out)

    # ---------------------------------------------------------------- why an entry is struck

    def culprits(self, f):
        """The attackers that attack by themselves, not by what they had seen."""
        att = {e for e, _, _ in self.R.attackers(f)}
        return sorted(e for e in att if not att & set(self.R.items[e].down))

    def need(self, f):
        a, out = self.R.described(self.R.items[f].act), []
        if a.presupposes_registered:
            out.append("that " + words(pair(p) for p in a.presupposes_registered) + " is registered")
        if a.presupposes_unregistered:
            ps = [pair(p) for p in a.presupposes_unregistered]
            out.append("that " + (words(ps) + " is not registered" if len(ps) < 4 else "no object is registered under the content"))
        for x in a.crossings:
            s = str(x.licence)
            out.append(f"that {rho(s)} is in force" if s.startswith("CLO[") else f"that {x.licence.author}'s word for {pair((x.licence.obj, x.licence.content))} stands")
        return words(out)

    def struck(self, f):
        it, me = self.R.items[f], self.au(f)
        st, why = self.R.stable(f)
        head = f"**[{f}] {me} {self.does(f)}.** "
        need = self.need(f)
        if need:
            head += f"The entry needs {need}. "
        if st != "no":
            m = [i for i in self.R.maximal(i for i in it.down if self.R.items[i].maybe)]
            back = [i for i in it.down if self.kind(i) == "reestablish" and "rho" in self.specs[i]["licence"]]
            t = ""
            if m:
                allm = sorted(i for i in it.down if self.R.items[i].maybe and not any(self.R.less(i, b) for b in back))
                t = (f"Earlier, in {ref(allm)}, {words(sorted({self.au(i) for i in allm}))} gave up "
                     f"{num(len(allm), 'claim')}. If any of them was true, the register has stopped holding something that is so, "
                     "and CLO[ρ] has failed. Whether it was true is a question about the world, and the record cannot see that. ")
                if back:
                    t += f"CLO[ρ] had been re-established at {ref(back)}, but before those acts and not after them. "
            return head + t + "So the record cannot tell that the entry could be made, and does not count it."
        cu = self.culprits(f)
        if cu:
            bits, new = [], []
            a = self.R.described(it.act)
            for e in cu:
                x = self.R.items[e]
                said = f"[{e}], where {self.au(e)} {self.does(e)}"
                if set(x.act.gives_up) & set(a.presupposes_registered):
                    same = bool(set(x.act.gives_up) & set(it.act.gives_up))
                    said += (": the same claim, given up twice by authors who had not seen each other. Neither can be done after the other, so both are struck, although the authors agree" if same else
                             ", which takes that claim away")
                elif x.act.retracts is not None:
                    said += ", which takes that word back"
                elif set(x.act.deposits) & set(a.presupposes_unregistered):
                    said += ", which enters just that"
                elif any(str(m).startswith("exhibits") and str(lic) == "CLO[W]" for lic, m in x.bears):
                    new.append(e)
                elif any(str(m) == "withdraws" for lic, m in x.bears):
                    said += ", which takes the licence away"
                elif x.maybe:
                    said += ", which would take CLO[ρ] away if the claim was true"
                bits.append(said)
            others = len(self.R.attackers(f)) - len(cu)
            t = f"{me} had not seen " + words(bits) + "."
            if new:
                what = [f"{nice(self.specs[e]['object'])} to {self.au(e)}" for e in new]
                t += (f" {words(what)} was a new object." if len(new) == 1 else f" Each names an object new to its author: {words(what)}.")
                t += (" A new object shows that the objects reached were not all there are, so CLO[W] falls, and CLO[ρ] with it.")
            if others:
                t += (f" ({num(others, 'other entry', 'other entries').capitalize()}, whose author{'' if others == 1 else 's'} had seen "
                      f"{'that one' if len(cu) == 1 else 'one of these'}, would strike it as well.)")
            return head + t
        gone = [c for c in it.act.cites if c in self.why]
        if gone:
            return head + f"It refers to {ref(gone)}, which is struck, and falls with it."
        w = self.why[f].split(": ", 1)[-1]
        lost = [i for i in it.down if i in self.why and set(self.R.items[i].act.deposits) & set(it.act.presupposes_registered)]
        if lost:
            return head + f"The claim had been entered only at {ref(lost)}, which is struck, so there is nothing left for this entry to act on."
        return head + "With the struck entries gone it could no longer be made (" + rho(w) + ")."

    # ---------------------------------------------------------------- claims

    def writers(self, p):
        its = self.R.items
        reg = [i for i in range(self.n) if p in its[i].act.deposits]
        giv = [i for i in range(self.n) if p in its[i].act.gives_up]
        return reg, giv

    def by(self, ns):
        out = []
        for i in ns:
            out.append(f"{self.au(i)} [{i}]" + (" (struck)" if i in self.why else ""))
        return ", ".join(out) or "–"


def report(run: Run, appendices: bool = True) -> str:
    R, S, C = run.R, run.S, run.case.info if run.case else {}
    made_up, agents = C.get("made_up", False), C.get("agents", "")
    if not run.n:
        return f"# The record {run.name}\n\nThe record is empty.\n"
    st = S.status()
    pairs = sorted(R.pairs(), key=lambda p: (min(sum(run.writers(p), [])), p))
    verdict = {p: R.pair_verdict(p, run.kept) if p in R.pairs(run.kept) else "unregistered" for p in pairs}
    stands = [p for p in pairs if verdict[p] == "registered"]
    gone = [p for p in pairs if verdict[p] == "unregistered"]
    opn = [p for p in pairs if verdict[p] == "residue"]
    lic = {rho(k): v["over the effective record"] for k, v in st["licences"].items()}
    nos = [i for i in range(run.n) if run.kind(i) in ("infer_from_absence", "eliminate_from_absence")]
    commission = bool(C) and "Commission" in run.authors
    who = [a for a in run.authors if a != "Commission"]
    L = []
    P = L.append
    P(f"# {C['title']}: what the record holds" if C else f"# The record {run.name}: what it holds")
    day = datetime.date.today()
    P(f"*Report on {'one run' if C else 'one record'} ({run.name}), made from the stored record on {day.day} {day:%B %Y}.*")

    # ---- 1
    P("## 1. The result in short")
    if C:
        P(C["about"] + (" The case is made up." if made_up else ""))
        P(f"**The question.** {C['ask']}")
    # an author without a packet wrote from outside the case, for instance on the web page
    guests = [a for a in who if run.packs and a not in {run.turns[k][1] for k in run.packs}]
    played = ("" if not (agents and run.packs) else
              f" {'Each' if not guests else 'Each but ' + words(guests)} was played by an AI agent that knew only its own sources and the earlier entries it was given.")
    P(f"**The {'run' if C else 'record'}.** {num(len(who), 'author').capitalize()} wrote to one shared record.{played} " +
      ("A last agent, the Commission, then read the whole record and was asked to settle what could be settled. " if commission else "") +
      f"The record has {num(run.n, 'entry', 'entries')}. " + ("The authors were:" if run.packs else f"The author{' was' if len(who) == 1 else 's were'} {words(who)}."))
    if run.packs:
        P("\n".join(f"- **{a}**" + (f": {own_title(run, k)}" if k in run.packs else "") + ";" for k, (_, a, _) in enumerate(run.turns) if a != "Commission" or not commission)[:-1] + ".")
    P("**At the end:**")
    bl = []
    objs = []
    for p in pairs:
        if p[0] not in objs:
            objs.append(p[0])
    multi = []
    for o in objs:
        s = [content(str(p[1])) for p in stands if p[0] == o]
        if o == NIL:
            if s:
                multi.append("- **nothing** answers to: " + ", ".join(f"*{x}*" for x in s) + ";")
            continue
        if s:
            multi.append(f"- **{nice(o)}**: " + ", ".join(f"*{x}*" for x in s) + ";")
    if multi:
        multi[-1] = multi[-1][:-1] + "."
    bl.append(f"- **{num(len(stands), 'claim').capitalize()} stand{'s' if len(stands) == 1 else ''}**, {num(len(gone), 'has', 'have') if gone else 'none has'} been given up" +
              (f" ({words(pair(p) for p in gone)})" if gone else "") + ".")
    for p in opn:
        reg, giv = run.writers(p)
        mx = R.maximal([i for i in reg + giv if i in run.kept])
        a, b = [i for i in mx if i in reg], [i for i in mx if i in giv]
        bl.append(f"- **Open: {pair(p)}.** {run.by(a)} registers it, {run.by(b)} gives it up, and neither had seen the other.")
    if not opn:
        bl.append("- **No claim is left open** between authors who disagree.")
    for i in nos:
        if i in run.kept:
            bl.append(f"- **A 'no' stands:** {run.au(i)} {run.does(i)} [{i}]. Nothing in the record undercuts it.")
        else:
            cu = run.culprits(i) if R.stable(i)[0] == "no" else []
            first = f"by {words(f'{run.au(e)} [{e}]' for e in cu)}, unseen by {run.au(i)}" if cu else "because the record cannot tell whether its licence held"
            bl.append(f"- **A 'no' is struck:** {run.au(i)} {run.does(i)} [{i}]. It is struck {first}.")
    rest = [f for f in sorted(run.why) if f not in nos]
    if rest:
        bl.append(f"- **{num(len(rest), *(('other entry', 'other entries') if nos else ('entry', 'entries'))).capitalize()} {'is' if len(rest) == 1 else 'are'} struck**: {ref(rest)}. Section {5 if run.packs else 4} says why.")
    if not run.why:
        bl.append("- **Nothing is struck.** Every entry could be made, whatever its author had not seen.")
    if commission:
        did = [i for i in range(run.n) if run.au(i) == "Commission" and run.kind(i) != "attend"]
        att = any(run.au(i) == "Commission" for i in range(run.n))
        bl.append("- **The Commission** " + (words(f"{run.does(i)} [{i}]" + (" (struck)" if i in run.why else "") for i in did) if did else
                  "attended to entries of others and changed nothing" if att else "read the record and wrote nothing") + "." + (" Its reasons are in Appendix B." if appendices and any(a == "Commission" and t for _, a, t in run.turns) else ""))
    P("\n".join(bl))
    P("**What is held of each object at the end,** by the claims that stand:")
    P("\n".join(multi))
    P("The record does not say which of these claims are true. It says who made them, what each author had seen, and what still stands when the entries are put side by side.")

    # ---- 2
    P("## 2. How to read it")
    P("**A claim** is written *object⟨content⟩*. For example, " + pair(stands[0] if stands else pairs[0]) + " says that the object before the brackets is held to be what stands inside them. ∅ in the first place says that there is no such object. The **register** is the set of claims held at a given time.")
    kinds = [k for k in ACTS if any(x["kind"] == k for x in run.specs)]
    P("**An entry** is one act by one author. Entries are numbered in the order they were written down, from 0, and are never changed or removed. A number in square brackets refers to an entry. In this record an author:")
    P("\n".join(f"- {ACTS[k]}{';' if k != kinds[-1] else '.'}" for k in kinds))
    P("**What an author had seen** is that author's own earlier entries, the entries attended to, and everything their authors had seen when they wrote them. If neither of two entries lies in what the other's author had seen, the two are **unseen by each other**, whatever their numbers.")
    P("**A licence** is an assumption that entitles authors to a conclusion. It is in force from the start, and it can be lost and claimed again. "
      "Two matter most here. *CLO[W]* says that the objects reached are all there are. *CLO[ρ]* says that what is not registered does not hold, and it is what any 'no' rests on. CLO[ρ] is worth nothing without CLO[W]. "
      "So when an author registers an object that the author had not met in the record before, CLO[W] is lost, and CLO[ρ] with it." +
      (" Two more concern contents: *CLO[C]* says that the contents formed are all the evidence would support, and *CLO[V]* that what has not been shown to hold of an object is false of it. CLO[V] is worth nothing without CLO[C]." if any(x.get("licence") in ("CLO[C]", "CLO[V]") for x in run.specs) else ""))
    P("**Struck.** An entry is struck when it could not have been made had its author seen an entry that was in fact unseen, or when it relies on something struck. It stays in the record, marked.")
    P("**Open.** A claim is open when the latest authors to write on it disagree and neither had seen the other. No rule closes it, not even that the later wins. It takes a new entry by someone who has seen both.")

    # ---- 3
    no = 2
    if run.packs:
        no += 1
        P(f"## {no}. The starting points")
        P("Each author was given a brief, a list of terms, and the sources below. The brief told it to record what its sources support and nothing else, however well it knew the rest from elsewhere. It could try an act before writing it, and ask whether a 'no' was open to it. " +
          ("The server kept the authors apart: to each it showed only what that author had seen." if run.salt else "The brief also forbade reading what others had written, beyond the entries given.") +
          " The paragraph in italics under each name is what that author was told of its standpoint.")
        lx = lexicon(run)
        if lx:
            P("**The terms.** " + lx)
        for k, (ph, a, _) in enumerate(run.turns):
            p = run.packs.get(k)
            if not p:
                continue
            P(f"### {heading(run, k)}")
            P(f"*{p['standpoint']}*")
            P(p["points"])
            g = given(run, a, ph)
            if g is not None:
                P("**Entries it was given to read:** " + (g or "none. Nobody else had written yet, or nothing that its sources knew of."))
        if commission:
            P("### Commission")
            P("The Commission had no sources. It could read the whole record and every report the server makes, and it was asked to settle what could be settled and to leave the rest. It was not told how disagreements are settled in such a record, only to find out from the tools. It was forbidden to write anything that no source in the record supports.")

    # ---- 4
    happened = no + 1
    P(f"## {no + 1}. What happened")
    P(f"![The whole record of {run.name} as a diagram](hasse.svg)")
    P((CAPTION.format(n=run.n, struck="Dashed boxes are struck. " + ("Boxes with a heavy frame are the entries that struck them. " if any(run.culprits(f) for f in run.why) else "") if run.why else "No entry is struck. ",
                     opn="Grey boxes are the entries that leave a claim open. " if opn else "").rstrip("* ") + "*"))
    last = None
    for k, (ph, a, _) in enumerate(run.turns):
        mine = [i for i in range(run.n) if run.turn_of[i] == k]
        mates = [b for j, (q, b, _) in enumerate(run.turns) if ph is not None and q == ph and j != k]
        t = f"**{a}**" + (f" (at the same time as {words(mates)}, unseen)" if mates else "") + ": "
        if not mine:
            P(t + "wrote nothing.")
            continue
        P(t + narrate(run, mine))
    P(seen_table(run))

    # ---- 5
    P(f"## {no + 2}. The result")
    P("### Every claim and how it ended")
    P(table(["claim", "at the end", "registered by", "given up by"],
            [[pair(p), {"registered": "stands", "unregistered": "given up" if run.writers(p)[1] else "struck", "residue": "**open**"}[verdict[p]], run.by(run.writers(p)[0]), run.by(run.writers(p)[1])] for p in pairs],
            [.32, .13, .28, .27]))
    by_strike = [p for p in pairs if any(pair(p).replace(" ", "") in nice(x).replace("<", "⟨").replace(">", "⟩").replace(" ", "") for x in st.get("decided_by_striking", []))]
    if by_strike:
        P(f"The outcome for {words(pair(p) for p in by_strike)} was reached in an unusual way. No standing entry decides it. It ended as it did only because the entries on the other side were struck.")
    both = S.locate()["object_held_under_a_content_and_its_negation"]
    for b in both:
        P(f"The record holds {nice(b['object'])} both as *{content(b['contents'][0])}* and as *{content(b['contents'][1])}*. It reports this and does nothing about it: these are two claims, and the record draws no conclusions from what claims mean.")
    P("### What is open, and what would close it")
    if opn:
        for p in opn:
            reg, giv = run.writers(p)
            mx = R.maximal([i for i in reg + giv if i in run.kept])
            a, b = [i for i in mx if i in reg], [i for i in mx if i in giv]
            P(f"**{pair(p)}.** {run.by(a)} and {run.by(b)} are the latest to write on it, and neither had seen the other. Giving the claim up once more would not close it, since giving up is already one of the two sides. "
              "It would take a new registration by an author who had seen both, and such an author would need a source for it. After that the claim could be given up again.")
    else:
        P("No claim is open.")
    P(licences(run, lic))
    P("### What was struck, and why")
    P("\n".join("- " + run.struck(f) for f in sorted(run.why)) if run.why else "Nothing was struck.")
    P("### Conclusions from absence")
    el = [i for i in range(run.n) if run.kind(i) == "eliminate"]
    if nos:
        P("\n".join(f"- {run.au(i)} {run.does(i)} [{i}], resting on CLO[ρ]. " + ("It stands." if i in run.kept else "It is struck.") for i in nos))
    else:
        P("No author wrote a 'no' that rests on CLO[ρ].")
    if el:
        P(("In addition, " if nos else "But ") + words(f"{run.au(i)} {run.does(i)} [{i}]" for i in el) + ". Such an entry names no licence. If it rests on a source or a theory, nothing is missing. If it rests on a search that found nothing, the record does not show it.")
    auth = [(i, run.specs[i]) for i in range(run.n) if run.kind(i) in ("undertake", "uptake")]
    if auth:
        P("### Whose word stands")
        rows = []
        vs = st["authorities_over_effective_record"]
        for i, x in auth:
            key = f"Auth({x['author']}: {x['object']}<{x['content']}>)"
            v = {"live": "stands", "dead": "withdrawn or struck"}.get(vs.get(key), vs.get(key, "–"))
            p = next((q for q in pairs if pair(q) == run.claim(i)), None)
            rows.append([x["author"], run.claim(i), f"[{i}]", v, {"registered": "stands", "unregistered": "given up", "residue": "open"}.get(verdict.get(p), "not registered")])
        P(table(["author", "gave their word for", "entry", "the word", "the claim itself"], rows, [.17, .35, .1, .2, .18]))
        P("Only the author who gave a word can take it back. A word can therefore stand after the claim has been given up by others. It is then a fact about the author, and not about what the register holds.")

    # ---- 6
    P(f"## {no + 3}. What the result does not say")
    P("\n".join([
        "- **Not what is true.** The record cannot see the world. That a claim stands means that nothing in the record defeats it.",
        "- **Not what follows.** The record draws no conclusions from one claim to another. If two claims clash in meaning, it is for a reader to see.",
        "- **Not what the authors think.** " + ("The persons are invented." if made_up else f"The authors{', except ' + words(guests) + ',' if guests else ''} are agents that wrote from short paraphrases of public sources. What they chose to enter is their reading of those paraphrases." if run.packs else "It shows what each entered, and nothing of why."),
        "- **Not how often this would happen.** This is one " + ("run." if C else "record.") + (f" All agents were instances of one AI model, {agents}." if agents else "")]))
    if not appendices:
        return "\n\n".join(x for x in L if x) + "\n"

    # ---- appendices
    P("## Appendix A. Every entry")
    rows = []
    for i in range(run.n):
        rows.append([i, run.au(i), run.does(i), run.effect(i) or "–", "struck" if i in run.why else "kept"])
    P("*The fourth column gives what the entry does to a licence, as computed over what its author had seen when it was written.*")
    P(table(["no.", "author", "what it does", "effect on licences", "now"], rows, [.06, .15, .4, .29, .1]))
    letters = iter("BCD")
    if any(t for _, _, t in run.turns):
        P(f"## Appendix {next(letters)}. What the agents reported")
        P("*Each agent ended with a report of what it had done and why. The reports are given word for word, except that the server's names for entries are replaced by the numbers used here. An undertaking is called “assert” in some of them, and references to volumes and propositions are to the formal system behind the server.*")
        for ph, a, t in run.turns:
            if t:
                P(f"### {a}" + (f", turn {[q for q, b, _ in run.turns if b == a].index(ph) + 1}" if sum(b == a for _, b, _ in run.turns) > 1 else ""))
                P(quote(run, t))
    if any(p["sources"] for p in run.packs.values()):
        P(f"## Appendix {next(letters)}. The sources behind the starting points")
        P("*As listed for each author. Where an original could not be reached, the claim was checked in a later account.*")
        for k, p in run.packs.items():
            if p["sources"]:
                P(f"**{run.turns[k][1]}**")
                P(p["sources"])
    P(f"## Appendix {next(letters)}. How the report was made")
    P(f"The {num(run.n, 'entry was', 'entries were')} replayed, one by one, in the server that keeps the record. The server computed what each author had seen, what each entry does to a licence, what is struck and what is open. The tables, the diagram and the sentences of sections 1, {happened} and {happened + 1} are written by a program from that result." +
      (" The opening paragraph is written by hand and is the same for every run of the case. The starting points and the agents' reports are copied from the files of the case." if C else "") +
      f" The explanations in sections 2 and {happened + 2} are the same in every report.")
    return "\n\n".join(x for x in L if x) + "\n"


def own_title(run, k):
    """The packet's title without the author's name in front of it, for a line that begins with the name."""
    a, t = run.turns[k][1], run.packs[k]["title"]
    if t.startswith(a + ", "):
        return t[len(a) + 2:]
    return t


def heading(run, k):
    a, t = run.turns[k][1], run.packs[k]["title"]
    t = t[0].upper() + t[1:]
    return t if a.lower() in t.split(",")[0].lower().replace(" ", "") else f"{a}: {t}"


CAPTION = ("*The whole record, {n} entries. Read it from the bottom up. Each column is one author. A line between two boxes says that the author of the upper one had seen the lower one. "
           "Two entries are unseen by each other when no rising path of lines joins them, and their heights then say nothing about which came first. Small boxes show entries that only attend to others. {struck}{opn}*")


def lexicon(run):
    lx = run.case.lexicon()
    if not lx:
        return ""
    obj, con = lx
    f = lambda s: re.sub(r"`([^`]+)`", lambda m: "*" + nice(m.group(1)) + "*", " ".join(s.split())).rstrip(".")  # noqa: E731
    listed = {w for w in re.findall(r"`([A-Za-z_0-9\-]+)`", obj + con)}
    used = set()
    for x in run.specs:
        used |= set(re.findall(r"[A-Za-z_0-9]+", x.get("content", ""))) | ({x["object"]} if x.get("object") not in (None, "0", NIL, "∅") else set())
    new = sorted(used - listed)
    return (f"The objects were {f(obj)}. The contents were {f(con)}." +
            (f" An author could add a term its sources needed. Added in this run: {words('*' + nice(w) + '*' for w in new)}." if new else " No author added a term."))


def given(run, a, ph):
    """The entries listed in the author's prompt, as numbers; None if no prompt was kept."""
    t = run.case.prompt(a, ph)
    if t is None or "## Entries you know of" not in t:
        return None
    t = t[t.rindex("## Entries you know of"):]
    ns = {run.ids[h] for h in re.findall(r"entry (e[0-9a-f]{8})", t) if h in run.ids}
    ns |= {int(x) for x in re.findall(r"^- (?:entry )?\[?(\d+)\]?[ ,:]", t, re.M)}
    by: dict = {}
    for i in sorted(n for n in ns if n < run.n):
        by.setdefault(run.au(i), []).append(i)
    return "; ".join(f"{b} {ref(v)}" for b, v in by.items()) + "." if by else ""


def narrate(run, mine):
    """The acts of one turn in order, like kinds together."""
    groups = []
    for i in mine:
        k = run.kind(i)
        if groups and groups[-1][0] == k and k not in ("uptake", "infer_from_absence", "eliminate_from_absence"):
            groups[-1][1].append(i)
        else:
            groups.append((k, [i]))
    s = []
    V = {"register": "registers", "give_up": "gives up", "undertake": "undertakes", "eliminate": "eliminates", "notice": "notices",
         "attend": "attends to", "withdraw": "withdraws", "reestablish": "re-establishes", "retract": "retracts"}
    for k, g in groups:
        mark = "".join(" (struck)" if all(i in run.why for i in g) else "" for _ in [0])
        if k == "attend":
            by = {}
            for i in g:
                e = int(run.specs[i]["entry"])
                by.setdefault(run.au(e), []).append(e)
            s.append("attends to " + words(f"{b}'s {'entry' if len(v) == 1 else 'entries'} {span(v)}" for b, v in by.items()) + f" {ref(g)}{mark}")
        elif len(g) == 1:
            s.append(f"{run.does(g[0])} [{g[0]}]{mark}")
        else:
            s.append(f"{V[k]} " + words(f"{run.claim(i)} [{i}]" + (" (struck)" if i in run.why and not mark else "") for i in g) + mark)
    out, first = [], True
    for j in range(0, len(s), 2):
        part = s[j:j + 2]
        out.append(("Then " if not first else "") + " and ".join(part) + ".")
        first = False
    return " ".join(out)


def seen_table(run):
    rows = []
    for a in run.authors:
        mine = [i for i in range(run.n) if run.au(i) == a]
        if not mine:
            continue
        Q = run.R.past_of(a)
        yes, no = [], []
        for b in run.authors:
            theirs = [i for i in range(run.n) if run.au(i) == b]
            if b == a or not theirs:
                continue
            hit = [i for i in theirs if i in Q]
            if len(hit) == len(theirs):
                yes.append(f"{b} (all)")
            elif hit:
                yes.append(f"{b} {ref(hit)}")
                no.append(f"{b} {ref(i for i in theirs if i not in Q)}")
            else:
                no.append(f"{b} (all)")
        rows.append([a, "; ".join(yes) or "nobody else's", "; ".join(no) or "–"])
    return "**What each author had seen when it stopped writing:**\n\n" + table(["author", "entries it had seen", "entries it had not seen"], rows, [.2, .4, .4])


def licences(run, lic):
    R, out = run.R, []
    for name, l in LICENCES.items():
        nm = rho(name)
        bear = [i for i in range(run.n) if any(x == l for x, _ in R.items[i].bears + R.items[i].maybe)]
        v = lic[nm]
        if not bear and v == "live":
            continue
        state = {"live": "in force", "dead": "not in force", "undecided": "**open**", "depends on V": "**cannot be told from the record**"}.get(v, v)
        s = f"- **{nm}** ({CLAIMS[nm]}): {state}. "
        against = [i for i in bear if any(x == l and str(m).startswith("exhibits") for x, m in R.items[i].bears)]
        wd = [i for i in bear if run.kind(i) == "withdraw"]
        re_ = [i for i in bear if run.kind(i) == "reestablish"]
        mb = [i for i in bear if any(x == l for x, _ in R.items[i].maybe)]
        bits = []
        if against:
            say = lambda ns: f"{ref(ns)} count{'s' if len(ns) == 1 else ''} against it"  # noqa: E731
            last = [i for i in against if run.kind(i) == "give_up"] if nm == "CLO[W]" else []
            first = [i for i in against if i not in last]
            if first:
                bits.append(say(first) + (", by registering an object new to the author" if nm == "CLO[W]" else ""))
            if last:
                bits.append(say(last) + ", by giving up the last claim about an object, which leaves an object that the register does not reach")
        if mb:
            bits.append(f"{ref(mb)} would count against it if the claims given up there were true")
        if re_:
            bits.append("it was re-established by " + words(f"{run.au(i)} [{i}]" for i in re_))
        if wd:
            bits.append("it was withdrawn by " + words(f"{run.au(i)} [{i}]" for i in wd))
        if bits:
            t = "; ".join(bits)
            s += t[0].upper() + t[1:] + ". "
        up = [rho(u) for u in l.underwriters()]
        if up and v != "live" and lic[up[0]] != "live":
            s += f"It is worth nothing while {up[0]} is not in force. "
        out.append(s.strip())
    return "**The licences at the end.**\n\n" + "\n".join(out) if out else ""


def quote(run, t):
    t = t.split("\n", 1)[1]
    t = re.split(r"\n---\s*\n|\n\*{0,2}Orchestrator", t)[0].strip()
    t = re.sub(r"`?\b(e[0-9a-f]{8})\b`?", lambda m: f"[{run.ids[m.group(1)]}]" if m.group(1) in run.ids else m.group(0), t)
    t = t.replace("[[", "[").replace("]]", "]")
    return "\n".join(("> " + x).rstrip() for x in t.split("\n"))


# ------------------------------------------------------------------------- files

def load(path: str, cases: Optional[str] = None) -> Run:
    name = os.path.basename(path)[:-5]
    with open(path, encoding="utf-8") as f:
        return Run(name, json.load(f), Case.find(cases, name))


def save(run: Run, out: str, pdf: bool = True) -> dict:
    """Write report.md, hasse.svg and, if a TeX engine is found, report.pdf to out/NAME."""
    d = os.path.join(out, run.name)
    os.makedirs(d, exist_ok=True)
    md = report(run)
    for f, t in (("report.md", md), ("hasse.svg", diagram.svg(run))):
        with open(os.path.join(d, f), "w", encoding="utf-8") as h:
            h.write(t)
    got = {"folder": d, "files": ["report.md", "hasse.svg"]}
    if pdf:
        got.update(tex.make_pdf(md, diagram.tikz(run, *tex.preamble()), d))
        if got.pop("made"):
            got["files"].append("report.pdf")
    return got
