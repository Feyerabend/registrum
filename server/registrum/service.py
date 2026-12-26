"""The operations a client may call, over one Record, with persistence.

Four kinds of operation and no fifth (uses-and-consequences.md §1):
write an act, show what is there, locate where something sits, and compute
the relations on acts the books define. None returns a content as following
from other contents.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import os
import secrets
from typing import Optional

from . import content as ct
from .core import (
    DEPENDS_V, LICENCES, LIVE, REG, RESIDUE, UNREG, Item, Record, Refused, eliminate_from_absence, fmt_pair,
)
from .orc import acts as A  # noqa: E402
from .orc.licence import CLO_RHO, CLO_W, Authority  # noqa: E402
from .orc.state import NIL  # noqa: E402

WRITE_KINDS = (
    "register", "eliminate", "give_up", "notice", "withdraw", "reestablish",
    "infer_from_absence", "eliminate_from_absence", "undertake", "retract", "uptake", "attend",
)


def build(spec: dict) -> A.Act:
    k, a = spec["kind"], ct.object_term(spec["author"])
    obj = lambda: ct.object_term(spec["object"])  # noqa: E731
    con = lambda: ct.content(spec["content"])  # noqa: E731
    if k == "register":
        return A.register(a, obj(), con())
    if k == "eliminate":
        return A.eliminate(a, con())
    if k == "give_up":
        o = spec["object"].strip()
        return A.give_up(a, NIL if o in ("0", "∅") else ct.object_term(o), con())
    if k == "notice":
        return A.notice(a, obj(), con())
    if k in ("withdraw", "reestablish"):
        lic = LICENCES.get(spec["licence"])
        if lic is None:
            raise Refused(f"licence must be one of {sorted(LICENCES)}")
        return (A.withdraw if k == "withdraw" else A.reestablish)(a, lic)
    if k == "infer_from_absence":
        return A.infer_from_absence(a, obj(), con())
    if k == "eliminate_from_absence":
        return eliminate_from_absence(a, con())
    if k == "undertake":
        return A.assert_(a, obj(), con())
    if k == "retract":
        return A.retract(a, int(spec["entry"]))
    if k == "uptake":
        try:
            return A.uptake(a, ct.object_term(spec["from_author"]), obj(), con(), int(spec["issuing_entry"]))
        except ValueError as e:
            raise Refused(str(e))
    if k == "attend":
        return A.attend(a, int(spec["entry"]))
    raise Refused(f"unknown act {k!r}; the acts are {WRITE_KINDS}")


# What each closure assumption claims (Vol. II Ch. 2), for notes that say when to re-establish one.
CLAIM = {"CLO[W]": "that the objects reached are all there are",
         "CLO[rho]": "that nothing is true of anything without having been registered of it",
         "CLO[C]": "that the contents formed are all the evidence would support",
         "CLO[V]": "that the negation of a content is true of exactly the objects the content is not"}


class Service:
    def __init__(self, path: Optional[str] = None, W=None, V=None):
        self.path = path
        self.isolated = False
        self.salt = ""
        self.rec = Record(W=frozenset(W) if W else None, V=V)
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.isolated = bool(data.get("isolated", False))
            self.salt = data.get("salt", "")
            m = data.get("model")
            if m:
                self.rec = Record(W=frozenset(m["W"]), V={c: list(e) for c, e in m["V"].items()})
            for spec in data["specs"]:
                self.rec.append(build(spec), spec)

    def _save(self) -> None:
        if not self.path:
            return
        m = None
        if self.rec.V is not None:
            m = {"W": sorted(self.rec.W or []), "V": {c: sorted(e) for c, e in self.rec.V.items()}}
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"model": m, "isolated": self.isolated, "salt": self.salt,
                       "specs": [i.spec for i in self.rec.items]}, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.path)

    # ------------------------------------------------------------ isolation

    ISOLATED = ("this record is isolated: every author sees only their own causal past, so "
                "whole-record reads are not served")

    def isolate(self, on: bool = True) -> dict:
        """Housekeeping, not an act. Under isolation every answer to an author is
        computed over that author's own past only: nothing reveals entries they have
        not seen (whether a 'no' is attacked, whether an entry is struck)."""
        self.isolated = on
        if on and not self.salt:
            self.salt = secrets.token_hex(8)
        self._save()
        return {"isolated": on}

    # Entry names. Under isolation entries are named by opaque ids, so that the
    # gaps in an author's own numbering do not show that others wrote between.
    ENTRY_KEYS = ("entry", "issuing_entry")

    def eid(self, i: int):
        if not self.isolated:
            return i
        return "e" + hashlib.sha256(f"{self.salt}:{i}".encode()).hexdigest()[:8]

    def eidx(self, x) -> int:
        if not self.isolated:
            if isinstance(x, str) and x.lstrip("-").isdigit():
                return int(x)
            if not isinstance(x, int):
                raise Refused(f"entries are named by number in this record: {x!r}")
            return x
        if isinstance(x, int) or (isinstance(x, str) and x.isdigit()):
            raise Refused("this record is isolated: name entries by their id (e.g. 'e1a2b3c4'), not by number")
        for i in range(len(self.rec.items)):
            if self.eid(i) == x:
                return i
        raise Refused(f"no entry {x!r}")

    def _whole(self) -> None:
        if self.isolated:
            raise Refused(self.ISOLATED)

    # ------------------------------------------------------------ write

    def act(self, spec: dict, dry_run: bool = False) -> dict:
        spec = {k: v for k, v in spec.items() if v is not None}
        try:
            for k in self.ENTRY_KEYS:
                if k in spec:
                    spec[k] = self.eidx(spec[k])
            act = build(spec)
            if dry_run:
                a = self.rec.assess(act)
                att = self.rec.attackers_of_new(act, a["down"])
                st, w = self.rec.can_fail(act, a["down"])
                return {
                    "would_record": True,
                    "causal_past": [self.eid(i) for i in sorted(a["down"])],
                    "bears": [f"{m} {l}" for l, m in a["bears"]],
                    "possible_bearings_on_V": [f"{m} {l}" for l, m in a["maybe"]],
                    "stable": {"no": True, "yes": False, "V": DEPENDS_V}[st],
                    "instability": w,
                    **(self._v_note(act, a["down"]) if st == "V" else {}),
                    **({} if self.isolated else
                       {"attacked_by_existing": [self._att(e, r, why) for e, r, why in att]}),
                    **self._settles(act, spec, a["down"]),
                    **({"why": n} if (n := self._residue_note(spec)) else {}),
                    **self._cascade_note(act, a["down"], att),
                    **self._ground_note(spec, a["down"]),
                }
            it = self.rec.append(act, spec)
        except (Refused, ct.Malformed) as e:
            out = {"recorded": False, "refused": str(e)}
            note = self._residue_note(spec)
            if note:
                out["why"] = note
            if spec.get("kind") in ("infer_from_absence", "eliminate_from_absence") and spec.get("author"):
                note = self._rho_note(spec["author"])
                if note:
                    out["why"] = note
            return out
        self._save()
        kept, why = self.rec.effective()
        out = {"recorded": True, "entry": self._entry(it, kept, why)}
        if self.rec.can_fail(it.act, it.down)[0] == "V":
            out.update(self._v_note(it.act, it.down))
        out.update(self._ground_note(spec, it.down))
        return out

    def _ground_note(self, spec, down) -> dict:
        """A denial that names no licence: a give-up, a negated content registered or
        undertaken, or an elimination. Only infer_from_absence (of one object) and
        eliminate_from_absence (of all) cross on CLO[rho] (Vol. II Ch. 2, Ch. 21), so when the
        ground is absence, nothing that strikes those reaches such an act. The server cannot see
        the ground. Silent when the act's own past already registers the negated content, or ∅
        under an eliminated one: the question was put there. Read off `down` alone, so it is the
        same under isolation. Reporting only."""
        kind = spec.get("kind")
        if kind not in ("give_up", "register", "undertake", "eliminate") or spec.get("object") in ("0", NIL):
            return {}
        c = str(ct.content(spec["content"]))
        obj = NIL if kind == "eliminate" else ct.object_term(spec["object"])
        if kind == "eliminate":
            neg = (NIL, ct.content(c))
        elif kind == "give_up":
            if c.startswith("<"):
                return {}
            neg = (obj, ct.content("~" + c))
        elif c.startswith("~"):
            neg = (obj, ct.content(c))
        else:
            return {}
        if any(neg in self.rec.items[i].act.deposits for i in down):
            return {}
        return {"ground_note": "this act names no licence, and the server cannot see its ground. If a source says it, "
                               "nothing is missing. If the only ground is that something was not found, it is an answer "
                               "from absence that does not show as one: it rests on CLO[rho] without saying so, and an "
                               "unseen entry that takes CLO[rho] away would not strike it. Two acts carry that "
                               "licence: infer_from_absence, about one object, and eliminate_from_absence, that "
                               "nothing falls under the content (Vol. II Ch. 2, Ch. 21). This reports; it does not "
                               "advise"}

    def _cascade_note(self, act, down, att) -> dict:
        """Whether the act, once written, would be kept in the effective record (Def. 5.2).
        `stable` speaks of its own past only; an act whose past holds struck entries is
        replayed over the kept part of that past, and may fail there. Reporting only."""
        if self.isolated:
            return {}
        kept, why = self.rec.effective()
        gone = sorted(i for i in down if i in why)
        if att:
            return {"would_be_kept": False}
        r, w = self.rec.can_fail(act, down & kept)
        if r == "no":
            return {"would_be_kept": True}
        return {"would_be_kept": False,
                "would_be_struck_in_the_cascade": "; ".join(w) + (
                    f". Your past holds struck entries {[self.eid(i) for i in gone]}; over what is kept of it "
                    "the act cannot be performed (Def. 5.2)" if gone else "")}

    def _v_note(self, act, down) -> dict:
        """Which entries a licence would have to be re-established after. Reporting only.
        A licence the act crosses on depends on V when entries in its past may bear on it
        (or on what underwrites it) in a way the server cannot see: giving up a pair
        withdraws CLO[rho] if the pair is true. A re-establishment with all of them in
        its past stands above them, so it fixes the licence whatever V is (Vol. IV
        Prop. 7.1). It is to be written only if the author's sources hold the licence."""
        notes, after = [], {}
        for x in act.crossings:
            lic = x.licence
            if self.rec.licence_verdict(lic, down) != DEPENDS_V:
                continue
            its = self.rec.items
            B = {i: 1 for i in down if any(l2 == lic for l2, _ in its[i].bears + its[i].maybe)}
            ms = sorted(i for i in self.rec.maximal(B) if any(l2 == lic for l2, _ in its[i].maybe))
            if not ms:
                continue
            ids = [self.eid(i) for i in ms]
            after[str(lic)] = ids
            notes.append(f"{lic} depends on V because of {', '.join(map(str, ids))}: each gives up a pair and would "
                         f"withdraw {lic} if that pair is true, which the server cannot see. A re-establishment of "
                         f"{lic} written after all of them (with them in its past) fixes it whatever V is "
                         "(Vol. IV Prop. 7.1); write it only if your sources hold that a search would have found "
                         "what it did not find")
        return {"reestablish_after": after, "v_note": "; ".join(notes)} if notes else {}

    def _settles(self, act, spec, down) -> dict:
        """What the act would settle: the residue before and after, over the
        effective record (under isolation, over the author's own past). Prop. 7.1:
        only an act above the side it overrules settles; Cor. 7.2: attending does not."""
        r2 = dataclasses.replace(self.rec, items=list(self.rec.items))
        new = r2.append(act, dict(spec)).idx
        if self.isolated:  # by id; the act has no id until it is recorded, and its number would show how many others wrote
            name = lambda i: "this act" if i == new else self.eid(i)  # noqa: E731
            before = self.rec.residue(sorted(down), name)
            after = r2.residue(sorted(set(down) | {new}), name)
            over = "your own past"
        else:
            before = self.rec.residue(self.rec.effective()[0])
            after = r2.residue(r2.effective()[0])
            over = "the effective record"
        settled = [x for x in before if x not in after]
        out = {"residue_over": over, "would_settle": settled,
               "would_leave": [x for x in after if x in before],
               "would_open": [x for x in after if x not in before]}
        if before and not settled:
            out["settles_nothing"] = ("this act stands above no side it would overrule, or overrules none; "
                                      "it may be stable and still settle nothing (Vol. IV Prop. 7.1, Cor. 7.2)")
        return out

    def _att(self, e, r, why):
        return {"entry": e, "depends_on_V": r == "V", "because": why}

    def _entry(self, it: Item, kept, why) -> dict:
        a = it.act
        spec = {k: (self.eid(v) if k in self.ENTRY_KEYS else v)
                for k, v in it.spec.items() if k not in ("kind", "author")}
        d = {"entry": self.eid(it.idx), "author": a.author, "act": a.kind, "spec": spec}
        if a.cites:
            d["cites"] = [self.eid(c) for c in a.cites]
        d["causal_past"] = [self.eid(i) for i in sorted(it.down)]
        if it.bears:
            d["bears"] = [f"{m} {l}" for l, m in it.bears]
        if it.maybe:
            d["possible_bearings_on_V"] = [f"{m} {l}" for l, m in it.maybe]
        if self.isolated:
            return d
        d["kept"] = it.idx in kept
        if it.idx in why:
            d["struck"] = why[it.idx]
        return d

    # ------------------------------------------------------------ show

    def record(self, author: Optional[str] = None) -> dict:
        if self.isolated and not author:
            raise Refused(self.ISOLATED + "; give author")
        kept, why = self.rec.effective()
        items = self.rec.items
        if author:
            Q = self.rec.past_of(author)
            items = [i for i in items if i.idx in Q]
        out = {"entries": [self._entry(i, kept, why) for i in items]}
        if not self.isolated:
            out["effective_record"] = sorted(kept)
        return out

    def _register_over(self, Q) -> dict:
        out = {}
        for p in self.rec.pairs(Q):
            v = self.rec.pair_verdict(p, Q)
            if v != UNREG:
                out[p] = v
        return out

    def contents_of(self, obj: str) -> dict:
        """Failure of functionality (Vol. I Ch. 5; Prop. 10.2). Contents, not senses."""
        obj = ct.object_term(obj)
        kept, _ = self.rec.effective()
        reg = self._register_over(kept)
        return {"object": obj, "over": "the effective record",
                "contents": sorted(c for (w, c), v in reg.items() if w == obj and v == REG),
                "residue": sorted(c for (w, c), v in reg.items() if w == obj and v == RESIDUE),
                "note": "these are contents; whether any is a Sinn the books leave open (Vol. I Ch. 5)"}

    def objects_under(self, content: str) -> dict:
        """Failure of injectivity (Vol. I Ch. 4; Prop. 10.2). Terms, not objects."""
        c = ct.content(content)
        kept, _ = self.rec.effective()
        reg = self._register_over(kept)
        terms = sorted(w for (w, c2), v in reg.items() if c2 == c and v == REG)
        return {"content": c, "over": "the effective record",
                "terms": ["∅ (fic: eliminated)" if w == NIL else w for w in terms],
                "residue": sorted(w for (w, c2), v in reg.items() if c2 == c and v == RESIDUE)}

    def status(self) -> dict:
        n = range(len(self.rec.items))
        kept, why = self.rec.effective()
        lic = {}
        for name, l in LICENCES.items():
            lic[name] = {"over the whole record": self.rec.licence_verdict(l, n),
                         "over the effective record": self.rec.licence_verdict(l, kept)}
        follows = []
        for name, l in LICENCES.items():
            v = lic[name]["over the effective record"]
            if v == LIVE:
                continue
            for u in l.underwriters():
                uv = self.rec.licence_verdict(u, kept)
                if uv != LIVE:
                    follows.append(f"{name} is {v}, and {u}, which underwrites it, is {uv}: {name} cannot be "
                                   f"live while {u} is not (Vol. II Ch. 2; Vol. IV (U)). This reports; it does not "
                                   f"advise. Re-establish {u} only if your sources hold {CLAIM[str(u)]}; a "
                                   f"counterexample given up does not make that so")
        auth = {str(a): self.rec.licence_verdict(a, kept) for a in sorted(self.rec.authorities(), key=str)}
        by_striking = self._decided_by_striking(kept, why)
        return {"entries": len(self.rec.items), "kept": len(kept), "struck": {str(k): v for k, v in sorted(why.items())},
                "licences": lic, **({"underwriting": follows} if follows else {}),
                "authorities_over_effective_record": auth,
                "residue_over_effective_record": self.rec.residue(kept),
                **({"decided_by_striking": by_striking} if by_striking else {}),
                "world": "declared model (worked example)" if self.rec.V is not None
                else "not seen: V-dependent bearings are carried as possible"}

    def _decided_by_striking(self, kept, why) -> list[str]:
        """A pair whose verdict in the effective record is what it is only because writers on the
        other side were struck (Def. 5.2), with no kept writer of the pair above them. No kept act
        decides it, so Prop. 7.1, which speaks of acts that are kept, does not apply. A struck act
        on the same side does not decide it either. Reporting only."""
        its = self.rec.items
        out = []
        for p in sorted(self.rec.pairs(range(len(its)))):
            v_eff = self.rec.pair_verdict(p, kept)
            if v_eff not in ("registered", "unregistered"):
                continue
            other = [i for i in why if (p in its[i].act.deposits if v_eff == "unregistered"
                                        else p in its[i].act.gives_up)]
            if not other:
                continue
            above = [k for k in kept if p in its[k].act.deposits + its[k].act.gives_up
                     and all(i in its[k].down for i in other)]
            if above:
                continue
            out.append(f"pair {fmt_pair(p)} is {v_eff} in the effective record because writers {sorted(other)}, "
                       f"which would make it otherwise, are struck (Vol. IV Def. 5.2), and no kept writer of "
                       f"the pair has them in its past. No kept act decides it, so this may be what no author "
                       f"last did. Only an act above the side it overrules settles it (Prop. 7.1)")
        return out

    # ------------------------------------------------------------ ask

    def ask(self, author: str, obj: str, content: str) -> dict:
        """Three answers (Vol. II Prop. 21.1), read Volume IV's way. Writes nothing."""
        author, obj, c = ct.object_term(author), ct.object_term(obj), ct.content(content)
        p = (obj, c)
        past = self.rec.past_of(author)
        kept, _ = self.rec.effective()
        out = {"pair": fmt_pair(p),
               "over_your_past": self.rec.pair_verdict(p, past),
               "over_the_effective_record": self.rec.pair_verdict(p, kept)}
        if self.isolated:
            del out["over_the_effective_record"]
        if out["over_your_past"] == REG:
            out["answer"] = "yes: the pair is registered over your past"
        elif out["over_your_past"] == RESIDUE:
            out["answer"] = ("undecided: the pair is a residue over your past. Only an act above the "
                             "side it overrules settles it (Vol. IV Prop. 7.1); attending does not (Cor. 7.2)")
        else:
            probe = A.infer_from_absence(author, obj, c)
            try:
                a = self.rec.assess(probe)
            except Refused as e:
                out["answer"] = "no answer of 'no' is open to you: " + str(e)
                note = self._rho_note(author)
                if note:
                    out["why"] = note
                out["unknown"] = "record nothing: unc is the absence of a pair (Vol. I Ch. 10)"
                out["negative_content"] = self._neg_note(obj, c)
                return out
            st, w = self.rec.can_fail(probe, a["down"])
            att = self.rec.attackers_of_new(probe, a["down"])
            out["answer"] = ("'no' is open to you: infer_from_absence would cross on CLO[rho] "
                             "and be recorded with that licence (Vol. II Prop. 21.1; 'Carried licence')")
            out["no_would_be_stable"] = {"no": True, "yes": False, "V": DEPENDS_V}[st]
            out["stable_means"] = ("over your own past only. Whether entries outside it would strike "
                                   "the 'no' is a separate question" + (
                                       ", which this isolated record does not answer" if self.isolated
                                       else ", answered in no_would_be_attacked_by"))
            if st == "V":
                out.update(self._v_note(probe, a["down"]))
            if w:
                out["instability"] = w
            if self.isolated:
                out["warning"] = ("this record is isolated, so the server does not say whether entries "
                                  "you have not seen would make the 'no' fail. If any do, it will be "
                                  "struck from the effective record (Vol. IV Def. 3.1, 5.2)")
            elif att:
                out["no_would_be_attacked_by"] = [self._att(e, r, why) for e, r, why in att]
                out["answer"] = ("a 'no' is performable over your own past, but entries outside it "
                                 "would strike it: it would not stand in the effective record")
                out["warning"] = ("entries you have not seen would make the 'no' fail; it would be struck "
                                  "from the effective record (Vol. IV Def. 3.1, 5.2). Reading absence over "
                                  "your own past is where Vol. III shows entitlements get manufactured")
            out["unknown"] = ("to answer 'unknown', record nothing: unc is the absence of a pair. "
                              "Vol. II's reserving act (Ch. 21) is not implemented here")
            out["negative_content"] = self._neg_note(obj, c)
        return out

    @staticmethod
    def _neg_note(obj: str, c) -> str:
        """A 'no' answers from absence. A source that says the object lacks the
        content is a registration of the negative content, and needs no licence."""
        neg = ct.content("~" + str(c)) if not str(c).startswith("~") else None
        what = f"register {fmt_pair((obj, neg))}" if neg is not None else "register the pair"
        return ("this answer is about a 'no' only: an answer from absence, which crosses on CLO[rho]. "
                f"If a source says the object lacks the content, {what}: a negative content "
                "on a source is a registration and needs no licence")

    def _residue_note(self, spec: dict) -> Optional[str]:
        """Why a give-up cannot settle a pair that is a residue over the author's past.
        Vol. IV Prop. 7.4: a kept act that writes a pair residue holding a give-up
        settles it only toward registration. Reporting only."""
        if spec.get("kind") != "give_up" or not spec.get("author") or "object" not in spec:
            return None
        try:
            obj = spec["object"]
            obj = NIL if obj in ("0", "∅") else ct.object_term(obj)
            p = (obj, ct.content(spec["content"]))
        except ct.Malformed:
            return None
        past = self.rec.past_of(spec["author"])
        if self.rec.pair_verdict(p, past) != RESIDUE:
            return None
        X = [i for i in past if p in self.rec.items[i].act.deposits + self.rec.items[i].act.gives_up]
        mx = sorted(self.rec.maximal(X))
        return (f"{fmt_pair(p)} is a residue over your past: its maximal writers "
                f"{[self.eid(i) for i in mx]} disagree, and one of them gives it up. A give-up cannot settle "
                "such a pair: it is refused, or kept out of the effective record as unstable or attacked "
                "(Vol. IV Prop. 7.4 (1)). An act that writes the pair and is kept settles it only toward its "
                "registration: only a registration above every giving-up maximum does (Prop. 7.1, 7.4). "
                "The pair can also be settled when a writer of it is struck, and `status` then reports it as "
                "decided by striking (Vol. IV §7.3, second edition). Write one only if your sources hold the pair; otherwise leave the residue "
                "open, which the record keeps (Thm 5.11)")

    def _rho_note(self, author: str) -> Optional[str]:
        """Why a 'no' is closed, over the author's own past: reporting only."""
        past = self.rec.past_of(author)
        if self.rec.licence_verdict(CLO_RHO, past) == LIVE:
            return None
        def bearers(lic):
            return [f"{self.eid(i.idx)} ({m})" for i in self.rec.items if i.idx in past
                    for l, m in i.bears if l == lic]
        w = self.rec.licence_verdict(CLO_W, past)
        if w != LIVE:
            b = bearers(CLO_W)
            return ("CLO[rho] rests on CLO[W]: CLO[W] underwrites it (Vol. II Ch. 2; Vol. IV (U)). Over your "
                    f"past CLO[W] is {w}" + (f"; entries bearing on it: {', '.join(b)}" if b else "") +
                    ". Each registration of an object not registered before is a counterexample to CLO[W] "
                    "(Vol. II Prop. 10.8). If your sources hold that the known objects are all there are, "
                    "re-establishing CLO[W] revives CLO[rho]; then ask again. If they do not, no 'no' is open.")
        b = bearers(CLO_RHO)
        return ("CLO[W] is live over your past, but CLO[rho] itself is not" +
                (f"; entries bearing on it: {', '.join(b)}" if b else "") +
                ". Only re-establishing CLO[rho] would open a 'no', and only if your sources warrant it.")

    # ------------------------------------------------------------ locate

    def locate(self) -> dict:
        """Where contradictions and disagreements sit. A report, never a gate:
        no incompatibility among registered contents blocks any act
        (Vol. II Ch. 6, Prop. 'Containment')."""
        kept, _ = self.rec.effective()
        reg = self._register_over(kept)
        written, both = [], []
        for (w, c), v in sorted(reg.items()):
            for pos, neg in ct.written_contradiction(c):
                written.append({"pair": fmt_pair((w, c)), "place": "right (cognitive)",
                                "inside_one_content": f"{pos} and {neg}",
                                "deposited_by": self._writers((w, c), kept)})
            n = ct.negation_of(c)
            if v == REG and reg.get((w, n)) == REG and (w, n) > (w, c):
                both.append({"object": "∅" if w == NIL else w, "place": "right (cognitive)",
                             "contents": [c, n],
                             "deposited_by": self._writers((w, c), kept) + self._writers((w, n), kept)})
        return {"over": "the effective record",
                "contradiction_inside_a_content": written,
                "object_held_under_a_content_and_its_negation": both,
                "residue": self.rec.residue(kept),
                "note": "located in the right-hand place; nothing is said of the world (Vol. I Prop. 10.1)"}

    def _writers(self, p, Q):
        return [{"entry": i, "author": self.rec.items[i].act.author} for i in sorted(Q)
                if p in self.rec.items[i].act.deposits]

    # ------------------------------------------------------------ diverge

    def diverge(self, a: str, b: str) -> dict:
        """Where two authors' pasts part, quantity by quantity, and how the
        whole record stands on the same quantity."""
        a, b = ct.object_term(a), ct.object_term(b)
        Pa, Pb = self.rec.past_of(a), self.rec.past_of(b)
        n = range(len(self.rec.items))
        rows = []
        quantities = [("pair", p) for p in sorted(self.rec.pairs())]
        quantities += [("licence", l) for l in LICENCES.values()]
        quantities += [("licence", l) for l in sorted(self.rec.authorities(), key=str)]
        for kind, q in quantities:
            f = self.rec.pair_verdict if kind == "pair" else self.rec.licence_verdict
            va, vb, vw = f(q, Pa), f(q, Pb), f(q, n)
            if va == vb:
                continue
            if RESIDUE in (va, vb, vw) or "undecided" in (va, vb, vw):
                how = "undecided: a residue no act has settled" if vw in (RESIDUE, "undecided") else \
                      "one past leaves it undecided"
            elif vw == DEPENDS_V:
                how = DEPENDS_V
            else:
                how = "the pasts part; the whole record settles it"
            rows.append({"quantity": fmt_pair(q) if kind == "pair" else str(q),
                         a: va, b: vb, "whole record": vw, "how": how})
        return {"parts": rows, "pasts_comparable": Pa <= Pb or Pb <= Pa}

    # ------------------------------------------------------------ about

    @staticmethod
    def about() -> str:
        return ABOUT


ABOUT = """registrum: a register and a partially ordered record, after the four volumes.

What it is. One register (pairs object⟨content⟩) common to all authors, and one
append-only record of acts, each with its author and what it cites. Causal order is
an author's own earlier entries plus citations, closed transitively (Vol. IV Ch. 1).
What an entry bears on is computed from its own past and fixed when written (L).

What it does not do. It derives nothing. There is no consequence relation on contents
(Vol. I preface). It computes only what the books define on acts: performable, live,
settled, stable, attacked, kept. It never settles a disagreement by a rule: only an act
above the side it overrules settles one (Vol. IV Prop. 7.1). Reading both sides settles
nothing (Cor. 7.2).

What it cannot see. The world: W and V. Every answer is about the register and the
record. A bearing that would need V is carried as possible, and verdicts that turn on
it say so.

Acts: register, eliminate (fic: ∅⟨φ⟩), give_up, notice (x⟨<φ>⟩), withdraw / reestablish
(CLO[W], CLO[rho], CLO[C], CLO[V]), infer_from_absence (a 'no' about one object, crossing on
CLO[rho]), eliminate_from_absence (a 'no' about all: ∅⟨φ⟩, crossing on CLO[rho]),
undertake, retract, uptake (on another author's authority, citing the issuing entry),
attend (cite an entry, nothing else). To bring another author's entry into your past,
attend to it.

Contents: atoms p, whale; ~c; (c & d); (c | d); <c>. Identity of contents is spelling:
a choice of this server, not of the calculus."""
