"""Make the material for blind scoring of one run, and tally score sheets.

    python3 trials/tools/scorekit.py kit CASE RUN OUTDIR [--seed S]
    python3 trials/tools/scorekit.py tally SHEETDIR

`kit` writes OUTDIR/X/ and OUTDIR/Y/, one per arm in random order. Each holds what CODEBOOK.md
says a scorer is given, and nothing else: the snapshots (snapshots.md), the packets, the
lexicon (taken from the case's brief, without the rest of the brief) and CODEBOOK.md. The key
saying which arm is which goes to OUTDIR/key.json, outside both folders.

`tally` reads every *-score-*.json in SHEETDIR, joins each with scoring/keys/CASE-RUN.json, and
prints one table row per run and arm, for codebook version 1 or 2 alike.
Run from registrum/.
"""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import sys

sys.path.insert(0, "trials/tools")
import blind  # noqa: E402


def lexicon(case):
    text = open(f"trials/{case}/brief.md").read()
    m = re.search(r"^## Lexicon\n(.*?)(?=^## )", text, re.S | re.M)
    return "# Lexicon\n" + m.group(1).rstrip() + "\n"


def kit(case, run, outdir, seed=None):
    tmp = os.path.join(outdir, "_render")
    blind.main(case, run, tmp, seed)
    key = json.load(open(os.path.join(tmp, "key.json")))
    for label in "XY":
        d = os.path.join(outdir, label)
        os.makedirs(os.path.join(d, "packets"), exist_ok=True)
        shutil.copy(os.path.join(tmp, f"{label}.md"), os.path.join(d, "snapshots.md"))
        for p in sorted(glob.glob(f"trials/{case}/packet-*.md")):
            shutil.copy(p, os.path.join(d, "packets", os.path.basename(p)))
        open(os.path.join(d, "lexicon.md"), "w").write(lexicon(case))
        shutil.copy("trials/CODEBOOK.md", os.path.join(d, "CODEBOOK.md"))
    json.dump(key, open(os.path.join(outdir, "key.json"), "w"))
    shutil.rmtree(tmp)
    print(f"{outdir}: X/ and Y/ written; key in key.json")


def n(v):
    if isinstance(v, list):
        return len(v)
    if isinstance(v, (int, float)):
        return int(v)
    return 0


def tally(sheetdir):
    rows = []
    for f in sorted(glob.glob(os.path.join(sheetdir, "*-score-*.json"))):
        m = re.match(r"(.+)-(\d+)-score-([XY])(\d*)\.json", os.path.basename(f))
        if not m:
            continue
        case, run, label, scorer = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        kp = os.path.join(sheetdir, "keys", f"{case}-{run}.json")
        key = json.load(open(kp if os.path.exists(kp) else f"trials/scoring/keys/{case}-{run}.json"))
        d = json.load(open(f))
        m3 = d.get("M3", {})
        m1a = d.get("M1a", [])
        fs = sum(1 for x in m1a if isinstance(x, dict) and x.get("from_start")) if isinstance(m1a, list) else 0
        rows.append((case, run, key[label], scorer or "1", d.get("codebook", 1),
                     n(d.get("M1")), n(m1a), fs, n(d.get("M2")), n(d.get("M2r")),
                     f"{m3.get('visible', 0)}/{m3.get('partly', 0)}/{m3.get('gone', 0)}",
                     m3.get("without_marked", "-"),
                     n(d.get("M4")), n(d.get("M5")), n(d.get("M6")), n(d.get("M11")),
                     len(d.get("doubts", []))))
    head = ("case", "run", "arm", "sc", "cb", "M1", "M1a", "start", "M2", "M2r", "M3 v/p/g", "M3 unmarked",
            "M4", "M5", "M6", "M11", "doubts")
    print("\t".join(head))
    for r in rows:
        print("\t".join(str(x) for x in r))


if __name__ == "__main__":
    a = sys.argv[1:]
    seed = None
    if "--seed" in a:
        i = a.index("--seed")
        seed = int(a[i + 1])
        a = a[:i] + a[i + 2:]
    if a[0] == "kit":
        kit(a[1], int(a[2]), a[3], seed)
    elif a[0] == "tally":
        tally(a[1])
