"""Render one run's two arms in the codebook's one format, for blind scoring.

    python3 trials/tools/blind.py CASE RUN OUTDIR [--seed S]

Writes OUTDIR/X.md and OUTDIR/Y.md, one per arm in random order, each a list of snapshots
(the state after each phase), and OUTDIR/key.json saying which is which. The scorer gets
one of X.md or Y.md, the packets and CODEBOOK.md, and never key.json.
Run from registrum/.
"""
from __future__ import annotations

import glob
import json
import os
import random
import re
import sys

sys.path.insert(0, "server")
from registrum.service import Service  # noqa: E402

VERB = {"register": "registers", "give_up": "gives up", "undertake": "undertakes",
        "infer_from_absence": "says no to", "eliminate": "eliminates", "retract": "retracts",
        "uptake": "takes up", "notice": "notices", "withdraw": "withdraws",
        "reestablish": "re-establishes"}


def phases(case, run):
    """[(phase, [author names in lower case])] from the saved summaries."""
    out: dict = {}
    for f in sorted(glob.glob(f"trials/{case}/runs/{run}/register/*.md")):
        m = re.match(r"(\d+)-(.+)\.md", os.path.basename(f))
        if m:
            out.setdefault(int(m.group(1)), []).append(m.group(2))
    return sorted(out.items())


def statement(i, spec):
    a = spec.get("author", "?")
    k = spec["kind"]
    if k == "attend":
        return f"[{i}] {a} attends to entry {spec['entry']} (brings it into {a}'s past)"
    if k in ("withdraw", "reestablish"):
        return f"[{i}] {a} {VERB[k]} the licence {spec['licence']}"
    if k == "eliminate_from_absence":
        return f"[{i}] {a} answers that nothing is {spec['content']}, on CLO[rho]"
    if k == "eliminate":
        return f"[{i}] {a} eliminates ∅⟨{spec['content']}⟩"
    if k == "retract":
        return f"[{i}] {a} retracts its undertaking in entry {spec.get('entry')}"
    if k == "uptake":
        return f"[{i}] {a} takes up {spec['object']}⟨{spec['content']}⟩ on the authority of entry {spec.get('entry')}"
    return f"[{i}] {a} {VERB.get(k, k)} {spec['object']}⟨{spec['content']}⟩"


def register_arm(case, run):
    d = json.load(open(f"trials/records/{case}-{run}.json"))
    specs = d["specs"]
    ph = phases(case, run)
    phase_of = {a: k for k, names in ph for a in names}
    s = Service()
    out = ["The record is append-only: entries are never edited or removed. An entry the record "
           "no longer counts is marked STRUCK, with the reason. \"Unsettled pairs\" lists pairs on "
           "which two entries, neither in the other's past, disagree; \"Unsettled licences\" "
           "lists licences (CLO[...]) not settled live or dead. Both are computed by the record.\n"]
    done = 0
    for k, names in ph:
        while done < len(specs) and phase_of.get(specs[done].get("author", "").lower(), k) <= k:
            s.act(dict(specs[done]))
            done += 1
        kept, why = s.rec.effective()
        out.append(f"## After phase {k} ({', '.join(n.capitalize() for n in names)})\n")
        for i in range(done):
            line = statement(i, specs[i])
            if i in why:
                line += f"  — STRUCK: {why[i]}"
            out.append(line)
        res = s.status().get("residue_over_effective_record") or []
        lic = [r for r in res if r.startswith("CLO[")]
        pairs = [r for r in res if not r.startswith("CLO[")]
        out.append("Unsettled pairs: " + ("; ".join(pairs) if pairs else "none"))
        out.append("Unsettled licences: " + ("; ".join(lic) if lic else "none"))
        out.append("")
    return "\n".join(out)


def control_arm(case, run):
    ph = phases(case, run)
    out = ["A shared notes file that every author could edit. Each snapshot is the whole file, verbatim.\n"]
    for k, names in ph:
        f = f"trials/{case}/runs/{run}/control/notes-after-{k}.md"
        text = open(f).read().strip() if os.path.exists(f) else "(no snapshot)"
        out.append(f"## After phase {k} ({', '.join(n.capitalize() for n in names)})\n")
        out.append("\n".join(f"{j + 1}. {ln}" for j, ln in enumerate(l for l in text.splitlines() if l.strip())))
        out.append("")
    return "\n".join(out)


def main(case, run, outdir, seed=None):
    os.makedirs(outdir, exist_ok=True)
    arms = [("register", register_arm(case, run)), ("control", control_arm(case, run))]
    random.Random(seed).shuffle(arms)
    key = {}
    for label, (arm, text) in zip("XY", arms):
        open(os.path.join(outdir, f"{label}.md"), "w").write(f"# {case}, run {run}, file {label}\n\n{text}\n")
        key[label] = arm
    json.dump(key, open(os.path.join(outdir, "key.json"), "w"))
    print(outdir, "written; key kept in key.json")


if __name__ == "__main__":
    a = sys.argv[1:]
    seed = None
    if "--seed" in a:
        i = a.index("--seed")
        seed = int(a[i + 1])
        a = a[:i] + a[i + 2:]
    main(a[0], int(a[1]), a[2], seed)
