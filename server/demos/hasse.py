"""Draw records as Hasse diagrams of their causal order, in one HTML page.

  python3 demos/hasse.py                      the six demonstrations
  python3 demos/hasse.py --records records/   every named record the server has kept
  (-o FILE to choose the output; default demos/hasse.html)

Other callers import from_scenarios, from_records, dump and render.

Each author is a lane; height is the length of the longest chain below an
entry. An edge is a covering pair of the causal order: inside a lane it is an
author's own earlier entry, across lanes it is a citation. Kept, struck and
residue are the server's own verdicts (Vol. IV Def. 5.2, Thm 5.11).
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from registrum.core import LICENCES, RESIDUE, UNDECIDED, DEPENDS_V  # noqa: E402
from registrum.service import Service  # noqa: E402
import scenarios as sc  # noqa: E402

LEDE = ("Six demonstrations run against the registrum prototype, drawn as Hasse diagrams of the causal "
        "order. Each author is a lane, time runs upward, and an entry stands on what lies below it and "
        "nothing else. Every claim listed was checked against the server.")


def residue_nodes(s: Service, kept: set) -> list[int]:
    r = s.rec
    out = set()
    for p in r.pairs(kept):
        if r.pair_verdict(p, kept) == RESIDUE:
            X = [i for i in kept if p in r.items[i].act.deposits + r.items[i].act.gives_up]
            out |= set(r.maximal(X))
    for lic in LICENCES.values():
        if r.licence_verdict(lic, kept) in (UNDECIDED, DEPENDS_V):
            for l in list(lic.underwriters()) + [lic]:
                out |= set(r.maximal(r._bearers(l, kept)))
    return sorted(out)


def short(b: str) -> str:
    lic = b.split()[-1].replace("CLO[", "").replace("]", "").replace("rho", "ρ")
    return lic + ("+" if b.startswith("re-establishes") else "✕")


def dump(s: Service) -> dict:
    d = sc.dump(s)
    kept = {e["idx"] for e in d["entries"] if e["kept"]}
    for e, it in zip(d["entries"], s.rec.items):
        e["badges"] = [short(b) for b in e["bears"]] + [short(b) + "?" for b in
                                                         (f"{m} {l}" for l, m in it.maybe)]
        e["down"] = sorted(it.down)
    d["residue_nodes"] = residue_nodes(s, kept)
    return d


def from_scenarios() -> list[dict]:
    out = []
    for n, title, _, f in sc.SCENARIOS:
        s, claims = f()
        out.append({"id": f"demo-{n}", "title": f"{n}. {title}", "point": sc.POINTS[n],
                    "claims": [{"text": t, "ok": bool(ok)} for t, ok in claims], "record": dump(s)})
    return out


def from_records(d: str) -> list[dict]:
    out = []
    for path in sorted(glob.glob(os.path.join(d, "*.json"))):
        name = os.path.basename(path)[:-5]
        out.append({"id": name, "title": name, "point": "", "claims": [], "record": dump(Service(path))})
    return out


def render(data: list[dict], out: str, lede: str = LEDE) -> str:
    """Write the diagrams of `data` (from_scenarios, from_records or a caller's own) as one page."""
    tpl = open(os.path.join(HERE, "hasse_template.html"), encoding="utf-8").read()
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = tpl.replace("/*DATA*/[]", blob).replace("<!--LEDE-->", lede)
    open(out, "w", encoding="utf-8").write(page)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", help="draw every named record in this store directory instead")
    ap.add_argument("-o", default=os.path.join(HERE, "hasse.html"))
    o = ap.parse_args()
    data = from_records(o.records) if o.records else from_scenarios()
    print(render(data, o.o))


if __name__ == "__main__":
    main()
