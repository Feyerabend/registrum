"""A case: the written material around a record, in one folder.

    CASES/NAME/case.json            title, about, ask, made_up, agents
    CASES/NAME/brief.md             the brief every author is given, with {AUTHOR} {RECORD} {KNOWN}
    CASES/NAME/brief-commission.md  the brief for a last author who reads the whole record (optional)
    CASES/NAME/packet-AUTHOR.md     one author's sources, at one date (packet-AUTHOR-x.md for more turns)
    CASES/NAME/SOURCES.md           where each claim in the packets was checked
    CASES/NAME/runs/N/prompts/      what each agent was given in run N
    CASES/NAME/runs/N/register/     what each agent reported, as PHASE-author.md

Run N of a case writes to the record NAME-N, and that is how a report finds its case. Nothing here
touches a record: a case is for people and for the report.
"""

from __future__ import annotations

import glob
import json
import os
import re
import shutil
from typing import Optional

from . import content as ct

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template")
NAME = re.compile(r"[A-Za-z0-9_]{1,48}")
FIELDS = {"title": str, "about": str, "ask": str, "made_up": bool}


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def split(record: str) -> tuple[str, str]:
    m = re.fullmatch(r"([A-Za-z0-9_]+)-(\d+)", record)
    if not m:
        raise ValueError(f"a run's record is named CASE-NUMBER, such as lake-1: {record!r}")
    return m.group(1), m.group(2)


class Case:
    def __init__(self, folder: str, run: str = ""):
        self.dir, self.run = folder, run
        self.info = json.loads(_read(os.path.join(folder, "case.json")))

    @classmethod
    def find(cls, cases: Optional[str], record: str) -> Optional["Case"]:
        try:
            name, run = split(record)
        except ValueError:
            return None
        d = os.path.join(cases, name) if cases else ""
        return cls(d, run) if d and os.path.exists(os.path.join(d, "case.json")) else None

    # ------------------------------------------------------------ what a report reads

    def reports(self) -> list[tuple[int, str, str]]:
        """(phase, author in lower case, text) for each turn, in order. The text is what the agent
        reported; it is empty for a turn that was prompted and has no report kept."""
        out = []
        for f in sorted(glob.glob(os.path.join(glob.escape(self.dir), "runs", self.run, "register", "*.md"))):
            m = re.fullmatch(r"(\d+)-(.+)\.md", os.path.basename(f))
            if m:
                out.append((int(m.group(1)), m.group(2), _read(f)))
        have = {(ph, a) for ph, a, _ in out}
        for f in glob.glob(os.path.join(glob.escape(self.dir), "runs", self.run, "prompts", "register-*.md")):
            m = re.fullmatch(r"register-(\d+)-(.+)\.md", os.path.basename(f))
            if m and (int(m.group(1)), m.group(2)) not in have:
                out.append((int(m.group(1)), m.group(2), ""))
        return sorted(out, key=lambda x: (x[0], x[1]))

    def lexicon(self) -> Optional[tuple[str, str]]:
        p = os.path.join(self.dir, "brief.md")
        t = _read(p) if os.path.exists(p) else ""
        if "## Lexicon" not in t:
            return None
        t = t.split("## Lexicon")[1].split("\n## ")[0] + "\n\n"
        obj = re.search(r"\*\*Object terms:\*\*(.*?)\n\n", t, re.S)
        con = re.search(r"\*\*Contents:\*\*(.*?)(?=Contents may be|\n\n)", t, re.S)
        return (obj.group(1).strip(), con.group(1).strip()) if obj and con else None

    def packet_files(self, author: str) -> list[str]:
        d, a = glob.escape(self.dir), author.lower()
        return sorted(glob.glob(f"{d}/packet-{a}.md") or glob.glob(f"{d}/packet-{a}-*.md"))

    def packet(self, author: str, turn: int = 0) -> Optional[dict]:
        fs = self.packet_files(author)
        return parse_packet(_read(fs[min(turn, len(fs) - 1)])) if fs else None

    def prompt(self, author: str, phase: int) -> Optional[str]:
        """The prompt kept with the run. Its name may shorten the author's."""
        d = os.path.join(glob.escape(self.dir), "runs", self.run, "prompts")
        a = author.lower()
        for f in (f"register-{phase}-{a}.md", f"register-{a}.md"):
            if os.path.exists(os.path.join(self.dir, "runs", self.run, "prompts", f)):
                return _read(os.path.join(self.dir, "runs", self.run, "prompts", f))
        for f in glob.glob(f"{d}/register-*.md"):
            if a.startswith(os.path.basename(f)[9:-3]):
                return _read(f)
        return None


def parse_packet(t: str) -> dict:
    """title, standpoint, points, sources; a missing part is an empty string."""
    m = re.match(r"# Packet: (.*)", t)
    body, _, src = t.partition("## Sources")
    body = body.split("## Entries you know of")[0]
    src = src.split("## Entries you know of")[0].split("## Note")[0].strip()
    s = re.search(r"\n\*(.+?)\*\n\n(?=1\.)", body, re.S)
    stand = " ".join(s.group(1).split()) if s else ""
    stand = stand.replace("Paraphrased from the sources listed at the end. ", "").replace("A made-up case. ", "")
    author = re.search(r"Write as the author \*\*(\w+)\*\*", stand)
    stand = re.sub(r"\s*Write as the author \*\*\w+\*\*\.", "", stand).replace("*", "")
    pts = body[body.index("\n1. "):].strip() if "\n1. " in body else ""
    extra = re.search(r"\n\n(## .*)", pts, re.S)
    return dict(title=m.group(1).strip() if m else "", author=author.group(1) if author else "",
                standpoint=stand, points=pts[:extra.start()] if extra else pts, sources=src)


# ---------------------------------------------------------------- making a case

def new(cases: str, name: str) -> str:
    """A folder with one file of each kind to fill in."""
    if not NAME.fullmatch(name):
        raise ValueError("a case name is letters, digits and _")
    d = os.path.join(cases, name)
    if os.path.exists(d):
        raise ValueError(f"{d} exists")
    shutil.copytree(TEMPLATE, d)
    return d


# The acts are the agent's to choose, so a packet does not name them (guide, "Writing a packet").
ACT_WORDS = re.compile(r"\b(regist(?:er|ers|ered|ering|ration)|giv(?:e|es|ing) up|gave up|licen[cs]es?|CLO\[|undertak\w+|re-?establish\w*|"
                       r"eliminat\w+|uptake|takes? up|attend to|retract\w*|withdraw\w*|closed world)", re.I)


def check(folder: str) -> tuple[list[str], list[str]]:
    """(faults, notes). A fault stops a run or the report; a note is something to look at."""
    bad, note = [], []
    path = lambda f: os.path.join(folder, f)  # noqa: E731
    try:
        info = json.loads(_read(path("case.json")))
    except (OSError, ValueError) as e:
        return [f"case.json cannot be read: {e}"], []
    for k, t in FIELDS.items():
        if not isinstance(info.get(k), t) or info.get(k) == "":
            bad.append(f"case.json: {k} must be {'true or false' if t is bool else 'a text'}")
    terms, in_brief = set(), False
    if not os.path.exists(path("brief.md")):
        bad.append("brief.md is missing")
    else:
        b = _read(path("brief.md"))
        in_brief = "{KNOWN}" in b
        for x in ("{AUTHOR}", "{RECORD}"):
            if x not in b:
                bad.append(f"brief.md does not use {x}")
        lex = Case(folder).lexicon()
        if not lex:
            bad.append("brief.md needs a section '## Lexicon' with '**Object terms:**' and '**Contents:**', each a paragraph")
        else:
            for part, read in ((lex[0], ct.object_term), (lex[1], ct.content)):
                got = re.findall(r"`([^`]+)`", part)
                if not got:
                    bad.append("the lexicon lists no terms in `backquotes`")
                for x in got:
                    try:
                        read(x)
                        terms.add(x)
                    except ValueError as e:
                        bad.append(f"lexicon: {e}")
    files = sorted(glob.glob(os.path.join(glob.escape(folder), "packet-*.md")))
    if not files:
        bad.append("there is no packet-AUTHOR.md")
    for f in files:
        n, t = os.path.basename(f), _read(f)
        p = parse_packet(t)
        if not p["title"]:
            bad.append(f"{n}: the first line must be '# Packet: who, where, when'")
        if not p["standpoint"]:
            bad.append(f"{n}: the standpoint is missing: a paragraph in *italics* before point 1")
        if not p["points"]:
            bad.append(f"{n}: there are no numbered points")
        if "{KNOWN}" not in t and not in_brief:
            bad.append(f"{n}: neither it nor brief.md has {{KNOWN}}, so the author is not shown the entries it knows of")
        if not re.search(r"\b1[0-9]{3}\b|\b20[0-9]{2}\b", p["title"] + p["standpoint"]):
            note.append(f"{n}: neither the title nor the standpoint gives a year")
        stem = n[7:-3].split("-")[0]
        if p["author"] and p["author"].lower() != stem:
            bad.append(f"{n}: the packet says to write as {p['author']}, and the file is named for {stem}")
        if not p["sources"] and info.get("made_up") is False:
            bad.append(f"{n}: a real case needs a section '## Sources'")
        hits = sorted({m.group(0).lower() for m in ACT_WORDS.finditer(p["points"])})
        if hits:
            note.append(f"{n}: the points use {', '.join(hits)}. Keep such a word only if it is the source's own, "
                        "not a hint of what to write")
    if info.get("made_up") is False and not os.path.exists(path("SOURCES.md")):
        bad.append("a real case needs SOURCES.md, with each claim and where it was checked")
    if re.search(r"\{TITLE\}|REPLACE", "".join(_read(x) for x in glob.glob(os.path.join(glob.escape(folder), "*.*")))):
        bad.append("text from the template is still to be replaced (look for REPLACE)")
    return bad, note


# ---------------------------------------------------------------- running a case

def known(svc, authors: list[str]) -> str:
    """The {KNOWN} lines: the entries of these authors, named as the record names them."""
    out = []
    for it in svc.rec.items:
        if it.act.author not in authors:
            continue
        s = it.spec
        what = (f"{s['object']}⟨{s['content']}⟩" if "object" in s else s["licence"] if "licence" in s
                else str(svc.eid(s["entry"])) if "entry" in s else s.get("content", ""))
        out.append(f"- entry {svc.eid(it.idx)}, {it.act.author}, {s['kind']} {what}")
    return "\n".join(out) or "- none"


CLOSING = ("\n\n---\n\nWork only through the tools described above. Do not create, edit or read any other file. "
           "End with your summary.\n")


def make_prompt(case: Case, svc, record: str, author: str, phase: int, knows: list[str], turn: int = 0) -> str:
    """What to give the agent. A copy is kept with the run, and is never overwritten."""
    if author == "Commission":
        text = _read(os.path.join(case.dir, "brief-commission.md"))
    else:
        fs = case.packet_files(author)
        if not fs:
            raise ValueError(f"no packet-{author.lower()}.md in {case.dir}")
        have = {it.act.author for it in svc.rec.items}
        miss = [a for a in knows if a not in have]
        if miss:
            raise ValueError(f"{', '.join(miss)} has written nothing in {record}; its authors are {sorted(have)}")
        text = _read(os.path.join(case.dir, "brief.md")) + "\n\n---\n\n" + _read(fs[min(turn, len(fs) - 1)])
        text = text.replace("{KNOWN}", known(svc, knows) if knows else "- none")
    text = text.replace("{AUTHOR}", author).replace("{RECORD}", record) + CLOSING
    _keep(case, "prompts", f"register-{phase}-{author.lower()}.md", text)
    return text


def keep_report(case: Case, author: str, phase: int, text: str) -> str:
    """Keep an agent's own report, word for word, for the appendix of the report."""
    if not text.strip():
        raise ValueError("the report is empty")
    head = f"# {case.info['title']}, run {case.run}, phase {phase}: {author} (word for word)\n\n"
    return _keep(case, "register", f"{phase}-{author.lower()}.md", head + text.strip() + "\n")


def _keep(case: Case, kind: str, name: str, text: str) -> str:
    d = os.path.join(case.dir, "runs", case.run, kind)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    try:
        with open(p, "x", encoding="utf-8") as f:
            f.write(text)
    except FileExistsError:
        raise ValueError(f"{p} exists: what a run was given and what it answered is kept as it was. Start a new run number")
    return p
