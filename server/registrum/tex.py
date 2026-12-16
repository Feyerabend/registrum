"""The markdown that report.py writes, to LaTeX and PDF. Only the forms used there.

The PDF needs a TeX engine: tectonic, or lualatex or xelatex from a TeX installation. Without one
a report is markdown and SVG."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile



def inline(s):
    keep = []

    def code(m):
        keep.append(r"\texttt{" + esc(m.group(1)) + "}")
        return f"\x00{len(keep) - 1}\x00"
    s = re.sub(r"`([^`]+)`", code, s)
    s = re.sub(r"(https?://[^\s)]+)", lambda m: code(m), s)
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\*(?!\s)(.+?)(?<!\s)\*", r"\\emph{\1}", s)
    s = re.sub(r'(^|[\s(\[{])"', r"\1“", s).replace('"', "”")
    s = re.sub(r"(^|[\s(\[{*])'", r"\1‘", s).replace("'", "’")
    return re.sub("\x00(\\d+)\x00", lambda m: keep[int(m.group(1))], s)


def esc(s):
    s = s.replace("\\|", "|").replace("\\", r"\textbackslash{}")
    for a in "&%$#_{}":
        s = s.replace(a, "\\" + a)
    s = re.sub(r"(?<=\w)(\\_|/)(?=[\w~])", r"\1\\allowbreak{}", s)  # long terms and addresses may break here
    return s.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")


def blocks(lines):
    out, i = [], 0
    while i < len(lines):
        x = lines[i]
        if not x.strip():
            i += 1
            continue
        if x.startswith(">"):
            j = i
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            inner = [re.sub(r"^> ?", "", y) for y in lines[i:j]]
            out.append("\\begin{said}\n" + "\n\n".join(blocks(inner)) + "\n\\end{said}")
            i = j
            continue
        m = re.match(r"(#+) (.*)", x)
        if m:
            cmd = {1: "title", 2: "section*", 3: "subsection*"}.get(len(m.group(1)), "paragraph")
            out.append((r"\needspace{4\baselineskip}" if cmd != "title" else "") + rf"\{cmd}{{{inline(m.group(2))}}}")
            i += 1
            continue
        m = re.match(r"!\[.*\]\((.*)\.svg\)", x)
        if m:
            cap = lines[i + 2].strip("*")
            out.append("\\begin{figure}[p]\\centering\n\\includegraphics[width=\\textwidth,height=.86\\textheight,keepaspectratio]{" + m.group(1) + ".pdf}\n"
                       r"\caption*{\small " + inline(cap) + "}\n\\end{figure}")
            i += 3
            continue
        m = re.match(r"<!-- widths: (.*) -->", x)
        if m:
            w = [float(v) for v in m.group(1).split()]
            i += 1
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in re.split(r"(?<!\\)\|", lines[i])[1:-1]])
                i += 1
            spec = "".join(rf">{{\RaggedRight\arraybackslash}}p{{\dimexpr {v}\linewidth-2\tabcolsep\relax}}" for v in w)
            row = lambda r: " & ".join(inline(c) for c in r) + r" \\"  # noqa: E731
            out.append("{\\small\\begin{longtable}{@{\\hspace{\\tabcolsep}}" + spec + "}\n\\toprule\n" + row([f"**{c}**" for c in rows[0]]) + "\n\\midrule\\endhead\n\\bottomrule\\endfoot\n" +
                       "\n".join(row(r) for r in rows[2:]) + "\n\\end{longtable}}")
            continue
        m = re.match(r"(- |\d+\. )", x)
        if m:
            env = "itemize" if x.startswith("-") else "enumerate"
            items, pat = [], (r"- " if env == "itemize" else r"\d+\. ")
            while i < len(lines):
                if re.match(pat, lines[i]):
                    items.append([re.sub("^" + pat, "", lines[i])])
                elif lines[i].startswith("  ") and lines[i].strip():
                    items[-1].append(lines[i].strip())
                elif not lines[i].strip() and i + 1 < len(lines) and (re.match(pat, lines[i + 1]) or lines[i + 1].startswith("  ")):
                    pass
                else:
                    break
                i += 1
            out.append(f"\\begin{{{env}}}\n" + "\n".join(r"\item " + inline(" ".join(t)) for t in items) + f"\n\\end{{{env}}}")
            continue
        j = i
        while j < len(lines) and lines[j].strip() and not re.match(r"(#|>|- |\d+\. |<!--|!\[|\|)", lines[j]) or j == i:
            j += 1
        out.append(inline(" ".join(y.strip() for y in lines[i:j])))
        i = j
    return out


def to_tex(md, font, nuc):
    b = blocks(md.split("\n"))
    title, sub, rest = b[0], b[1], b[2:]
    return "\n".join([r"\documentclass[11pt,a4paper]{article}", r"\usepackage[a4paper,textwidth=150mm,top=26mm,bottom=28mm]{geometry}", font, nuc,
                      r"""\usepackage{polyglossia}\setmainlanguage[variant=british]{english}
\usepackage{ragged2e,enumitem,booktabs,longtable,array,graphicx,xcolor}
\usepackage[labelfont=bf]{caption}\usepackage{microtype}\usepackage{titlesec}\usepackage{needspace}
\linespread{1.08}\setlength{\parindent}{0pt}\setlength{\parskip}{.5\baselineskip plus 1pt}\emergencystretch=5em
\setlist{leftmargin=1.6em,itemsep=.15\baselineskip,topsep=.3\baselineskip,parsep=0pt}
\renewcommand{\arraystretch}{1.12}\setlength{\LTpre}{.4\baselineskip}\setlength{\LTpost}{.6\baselineskip}
\titleformat{\section}[block]{\bfseries\Large}{}{0pt}{}\titlespacing*{\section}{0pt}{1.6\baselineskip}{.3\baselineskip}
\titleformat{\subsection}[block]{\bfseries\large}{}{0pt}{}\titlespacing*{\subsection}{0pt}{1.1\baselineskip}{.1\baselineskip}
\newenvironment{said}{\begin{list}{}{\leftmargin=1.2em\rightmargin=0pt\parsep=.45\baselineskip\listparindent=0pt}\item[]\small\color{black!80}}{\end{list}}
\raggedbottom""",
                      r"\begin{document}", title.replace(r"\title{", r"{\LARGE\bfseries ") + r"\par", sub, *[x + "\n" for x in rest], r"\end{document}"])


SYMBOLS = r"""\usepackage{amssymb}\usepackage{newunicodechar}
\newunicodechar{⟨}{\allowbreak\ensuremath{\langle}}\newunicodechar{⟩}{\ensuremath{\rangle}}\newunicodechar{∅}{\ensuremath{\emptyset}}\newunicodechar{ρ}{\ensuremath{\rho}}\newunicodechar{✕}{\ensuremath{\times}}\newunicodechar{φ}{\ensuremath{\varphi}}"""


def font() -> str:
    """Libertinus and Fira Mono, as files: every engine here finds them by name in its own tree."""
    return r"""\usepackage{fontspec}
\setmainfont{LibertinusSerif-Regular.otf}[BoldFont=LibertinusSerif-Bold.otf,ItalicFont=LibertinusSerif-Italic.otf,BoldItalicFont=LibertinusSerif-BoldItalic.otf,Ligatures=TeX]
\setmonofont{FiraMono-Regular.otf}[Scale=MatchLowercase]"""


def preamble() -> tuple[str, str]:
    return font(), SYMBOLS


def engine():
    for e in ("tectonic", "lualatex", "xelatex"):
        if shutil.which(e):
            return e
    return None


def _compile(e: str, name: str, d: str) -> tuple[bool, str]:
    cmd = ([e, "-X", "compile", "--untrusted", f"{name}.tex", "--keep-logs"] if e == "tectonic" else
           [e, "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", f"{name}.tex"])
    for _ in range(1 if e == "tectonic" else 2):
        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, errors="replace", timeout=300, stdin=subprocess.DEVNULL)
        if r.returncode:
            return False, (r.stderr or r.stdout)[-1500:]
    with open(os.path.join(d, f"{name}.log"), encoding="utf-8", errors="replace") as f:
        return True, f.read()


def make_pdf(md: str, picture: str, out: str) -> dict:
    """report.pdf in `out`. Says what went wrong instead of raising: the markdown is there anyway."""
    e = engine()
    if not e:
        return {"made": False, "pdf": "not made: no TeX engine found (tectonic, lualatex or xelatex)"}
    with tempfile.TemporaryDirectory() as d:
        warn = []
        for name, src in (("hasse", picture), ("report", to_tex(md, *preamble()))):
            with open(os.path.join(d, f"{name}.tex"), "w", encoding="utf-8") as f:
                f.write(src)
            try:
                ok, log = _compile(e, name, d)
                if not ok and e == "tectonic":  # it fetches fonts over the network, and that can fail once
                    ok, log = _compile(e, name, d)
            except subprocess.TimeoutExpired:
                ok, log = False, "it took more than five minutes"
            if not ok:
                old = os.path.join(out, "report.pdf")
                if os.path.exists(old):  # it would not agree with the new markdown
                    os.remove(old)
                return {"made": False, "pdf": f"not made: {e} stopped on {name}.tex: {log}"}
            warn += [f"{name}: no glyph for {c}" for c in sorted(set(re.findall(r"Missing character: There is no (\S+)", log)))]
            over = len(re.findall(r"Overfull \\hbox", log))
            if over and name == "report":
                warn.append(f"{over} lines run into the margin")
        shutil.copy(os.path.join(d, "report.pdf"), out)
    return {"made": True, "pdf": f"made with {e}" + (": " + "; ".join(warn) if warn else "")}
