"""A record as a Hasse diagram of its causal order: one layout, drawn as SVG or as TikZ.

One column per author, height by the longest chain below. Consecutive attends by one author share
a box, unless some other entry has seen one of them and not the rest. Dashed: struck. Heavy frame: an entry that struck another. Grey: an entry that leaves a
claim open. The SVG needs nothing but this file; the TikZ is for the PDF of a report.
"""

from __future__ import annotations

import re
from html import escape


def layout(run) -> dict:
    R = run.R
    nodes, node_of, prev = [], {}, {}
    sees = [R.items[i].down for i in range(run.n)]
    for i in range(run.n):
        a, q = run.au(i), prev.get(run.au(i))
        if (run.kind(i) == "attend" and q is not None and nodes[q]["att"] and (i in run.why) == nodes[q]["struck"]
                and not any(nodes[q]["es"][-1] in d and i not in d for k, d in enumerate(sees) if k != i)):
            nodes[q]["es"].append(i)
        else:
            nodes.append(dict(es=[i], att=run.kind(i) == "attend", struck=i in run.why, a=a))
            q = len(nodes) - 1
        node_of[i] = prev[a] = q
    N = len(nodes)
    below = [set() for _ in range(N)]
    for i in range(run.n):
        below[node_of[i]] |= {node_of[j] for j in R.items[i].down} - {node_of[i]}
    level = [0] * N
    # what a box has seen is closed downwards, so a box with fewer below it comes first
    for k in sorted(range(N), key=lambda k: len(below[k])):
        level[k] = 1 + max((level[b] for b in below[k]), default=-1)
    edges = [(i, j) for j in range(N) for i in below[j] if not any(i in below[k] for k in below[j])]
    culprits = {e for f in run.why for e in run.culprits(f)}
    opens = set()
    for p in run.residue:
        opens |= set(R.maximal([i for i in sum(run.writers(p), []) if i in run.kept]))
    for k, n in enumerate(nodes):
        es = set(n["es"])
        n["level"] = level[k]
        n["style"] = ("struck" if n["struck"] else "open" if es & opens else "striking" if es & culprits
                      else "attend" if n["att"] else "plain")
    lanes = [a for a in run.authors if any(n["a"] == a for n in nodes)]
    return dict(nodes=nodes, edges=edges, lanes=lanes, levels=max(level, default=-1) + 1)


def label(run, n) -> tuple[str, str]:
    from .report import span
    e = n["es"]
    if n["att"]:
        return span(e), "attends to " + span(int(run.specs[i]["entry"]) for i in e)
    return str(e[0]), run.label(e[0])


# ---------------------------------------------------------------------- SVG

STYLE = """text{font:12px Georgia,'Times New Roman',serif;fill:#1d1d1b}
.lane{font-weight:600;font-size:13px}.line{stroke:#8b8a85;stroke-width:1;fill:none}
rect{fill:#fff;stroke:#1d1d1b;stroke-width:1}.struck rect{stroke-dasharray:4 3}
.open rect{fill:#d9d7d0}.striking rect{stroke-width:2.6}.attend rect{stroke:#a5a39c}.attend text{font-size:11px;fill:#55544f}
.paper{fill:#fff;stroke:none}"""


def _wide(s: str, size: float = 12) -> float:
    return sum(.28 if c in "il.,;:'‘’[]()|jtfI⟨⟩ " else .82 if c in "mwMW∅" else .68 if c.isupper() else .53 for c in s) * size


def svg(run) -> str:
    L = layout(run)
    H, pad, dy = 22, 14, 42
    text = [label(run, n) for n in L["nodes"]]
    width = [_wide(a + " " + b) + 14 for a, b in text]
    lane_w = {a: max([width[k] for k, n in enumerate(L["nodes"]) if n["a"] == a] + [_wide(a, 13) + 10]) for a in L["lanes"]}
    cx, x = {}, pad
    for a in L["lanes"]:
        cx[a] = x + lane_w[a] / 2
        x += lane_w[a] + 46
    W = max(x - 46 + pad, 120)
    top = (L["levels"] - 1) * dy if L["levels"] else 0
    cy = lambda n: pad + H / 2 + top - n["level"] * dy  # noqa: E731
    total = pad + top + H + 34
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {total:.0f}" width="{W:.0f}" height="{total:.0f}" role="img">',
         f"<title>{escape(run.name)}: {run.n} entries, drawn by what each author had seen</title>",
         f"<style>{STYLE}</style>", f'<rect class="paper" width="{W:.0f}" height="{total:.0f}"/>']
    for i, j in L["edges"]:
        a, b = L["nodes"][i], L["nodes"][j]
        xa, ya, xb, yb = cx[a["a"]], cy(a), cx[b["a"]], cy(b)
        if xa == xb:
            ya, yb = ya - H / 2, yb + H / 2
        else:
            s = 1 if xa < xb else -1
            xa, xb = xa + s * width[i] / 2, xb - s * width[j] / 2
        o.append(f'<line class="line" x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}"/>')
    for k, n in enumerate(L["nodes"]):
        x0, y0 = cx[n["a"]] - width[k] / 2, cy(n) - H / 2
        tip = "\n".join(f"[{e}] {run.au(e)} {run.does(e)}" + (" (struck)" if e in run.why else "") for e in n["es"])
        o.append(f'<g class="{n["style"]}" data-entries="{" ".join(map(str, n["es"]))}"><title>{escape(tip)}</title>'
                 f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{width[k]:.1f}" height="{H}" rx="3"/>'
                 f'<text x="{cx[n["a"]]:.1f}" y="{y0 + 15:.1f}" text-anchor="middle">'
                 f'<tspan font-weight="700">{escape(text[k][0])}</tspan> {escape(text[k][1])}</text></g>')
    for a in L["lanes"]:
        o.append(f'<text class="lane" x="{cx[a]:.1f}" y="{total - 10:.1f}" text-anchor="middle">{escape(a)}</text>')
    return "\n".join(o + ["</svg>"]) + "\n"


# --------------------------------------------------------------------- TikZ

def tikz(run, font: str, symbols: str) -> str:
    L = layout(run)
    dx = 172 / max(len(L["lanes"]), 1)
    dy = min(9.0, 222 / max(L["levels"], 1))
    wmax = min(dx - 5, 90)

    def esc(s):
        return re.sub(r"([&%$#_{}])", r"\\\1", s).replace("~", r"\textasciitilde{}")
    o = [r"\documentclass[border=3pt]{standalone}", font, r"\usepackage{tikz}", symbols,
         r"\newsavebox\fb\newcommand\fit[1]{\sbox\fb{#1}\ifdim\wd\fb>" + f"{wmax:.1f}" + r"mm\resizebox{" + f"{wmax:.1f}" +
         r"mm}{!}{\usebox\fb}\else\usebox\fb\fi}", r"\begin{document}",
         rf"\begin{{tikzpicture}}[x={dx:.2f}mm,y={dy:.2f}mm,"
         r"plain/.style={draw,rounded corners=1pt,fill=white,inner xsep=2pt,inner ysep=1.5pt,font=\scriptsize,align=center},"
         r"struck/.style={plain,dashed},open/.style={plain,fill=black!16},striking/.style={plain,line width=1.2pt},"
         r"attend/.style={plain,draw=black!45,text=black!70,font=\tiny},l/.style={line width=.4pt,black!55}]"]
    body, lines = [], []
    for k, n in enumerate(L["nodes"]):
        no, txt = label(run, n)
        body.append(rf"\node[{n['style']}] (n{k}) at ({L['lanes'].index(n['a'])},{n['level']}) {{\fit{{\textbf{{{no}}} {esc(txt)}}}}};")
    for i, j in L["edges"]:
        u, v = (L["lanes"].index(L["nodes"][k]["a"]) for k in (i, j))
        a, b = ("", "") if u == v else (".east", ".west") if u < v else (".west", ".east")
        lines.append(rf"\draw[l] (n{i}{a}) -- (n{j}{b});")
    for x, a in enumerate(L["lanes"]):
        body.append(rf"\node[font=\small\bfseries] at ({x},{-8 / dy:.2f}) {{{esc(a)}}};")
    # boxes once to have their places, then lines, then boxes again on top of the lines
    return "\n".join(o + body + lines + [re.sub(r"\(n\d+\) ", "", b) for b in body] + [r"\end{tikzpicture}", r"\end{document}"])
