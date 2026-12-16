"""Make the prompt each agent of a Pluto run is given, and keep a copy with the run.

  python3 trials/tools/prompts.py known RECORD AUTHOR[,AUTHOR...]
      the {KNOWN} lines: those authors' entries, named as the record names them
  python3 trials/tools/prompts.py register RUN AUTHOR PACKET [--known A,B] -o OUT
  python3 trials/tools/prompts.py commission RUN -o OUT
  python3 trials/tools/prompts.py control RUN AUTHOR PACKET -o OUT      (PACKET '-' for the Commission)

RUN is a number; with --case CASE (default pluto) the record is trials/records/CASE-RUN.json
and the control's notes file is trials/CASE/runs/RUN/control/notes.md. OUT gets the prompt with real paths; a copy with the
repository's path written as <repo> goes to trials/CASE/runs/RUN/prompts/.
"""

from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
CASE = "pluto"
STORE = os.path.join(REPO, "trials", "records")
sys.path.insert(0, os.path.join(REPO, "server"))

CLOSING_REGISTER = ("\n\n---\n\nWork only through the commands above. Do not create, edit or read any other "
                    "file. End with your summary.\n")
CLOSING_CONTROL = ("\n\n---\n\nUse your file tools on that one file only. Do not read or write any other file "
                   "in the project. End with your summary.\n")


def case_dir() -> str:
    return os.path.join(REPO, "trials", CASE)


def read(name: str) -> str:
    return open(os.path.join(case_dir(), name), encoding="utf-8").read()


def known(record: str, authors: list[str]) -> str:
    from registrum.service import Service
    s = Service(os.path.join(STORE, record + ".json"))
    lines = []
    for it in s.rec.items:
        if it.act.author not in authors:
            continue
        sp = it.spec
        if "object" in sp:
            what = f"{sp['object']}⟨{sp['content']}⟩"
        elif "licence" in sp:
            what = sp["licence"]
        elif "entry" in sp:
            what = str(s.eid(sp["entry"]))
        else:
            what = sp.get("content", "")
        lines.append(f"- entry {s.eid(it.idx)}, {it.act.author}, {sp['kind']} {what}")
    return "\n".join(lines)


def register(run: int, author: str, packet: str, knows: str) -> str:
    k = known(f"{CASE}-{run}", knows.split(",")) if knows else "- none"
    s = read("brief.md").replace("{AUTHOR}", author).replace("{RECORD}", f"{CASE}-{run}").replace("{KNOWN}", k)
    return s + "\n\n---\n\n" + read(packet).replace("{KNOWN}", k) + CLOSING_REGISTER


def commission(run: int) -> str:
    return read("brief-commission.md").replace("{RECORD}", f"{CASE}-{run}") + CLOSING_REGISTER


def control(run: int, author: str, packet: str) -> str:
    notes = f"<repo>/trials/{CASE}/runs/{run}/control/notes.md"
    parts = read("brief-control.md").split("\n---\n")
    s = (parts[1] if author == "Commission" else parts[0]).replace("{AUTHOR}", author)
    s = s.replace("{NOTES}", notes).replace("`notes.md`", f"`{notes}`")
    b = read("brief.md")
    s += f"\n\nThe notes file is `{notes}`.\n\n" + b[b.index("## Lexicon"):b.index("## Entries you know of")]
    if packet != "-":
        p = read(packet)
        s += "\n---\n\n" + (p[:p.index("## Entries you know of")] if "## Entries you know of" in p else p)
    return s + CLOSING_CONTROL


def write(run: int, kind: str, author: str, text: str, out: str, phase: str = "") -> None:
    name = f"{kind}-{phase}-{author.lower()}.md" if phase else f"{kind}-{author.lower()}.md"
    keep = os.path.join(case_dir(), "runs", str(run), "prompts", name)
    if os.path.exists(keep):
        sys.exit(f"{keep} exists: a run's prompts are kept as given; start a new run number")
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    open(keep, "w", encoding="utf-8").write(text)
    open(out, "w", encoding="utf-8").write(text.replace("<repo>", REPO))
    print(out, len(text))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["known", "register", "commission", "control"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--known", default="")
    ap.add_argument("-o")
    ap.add_argument("--case", default="pluto", help="the folder under trials/: pluto, vulcan, ...")
    ap.add_argument("--phase", default="", help="put the phase in the kept prompt's name (an author in two phases)")
    o = ap.parse_args()
    global CASE
    CASE = o.case
    if o.what == "known":
        print(known(o.args[0], o.args[1].split(",")))
        return
    run = int(o.args[0])
    if o.what == "register":
        write(run, "register", o.args[1], register(run, o.args[1], o.args[2], o.known), o.o, o.phase)
    elif o.what == "commission":
        write(run, "register", "Commission", commission(run), o.o)
    else:
        write(run, "control", o.args[1], control(run, o.args[1], o.args[2]), o.o)


if __name__ == "__main__":
    main()
