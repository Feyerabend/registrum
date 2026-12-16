"""The tools: what each is called with, what it does, and the one function that calls them.

The MCP server, the command line and the web page all go through `call`.
"""

from __future__ import annotations

from typing import Optional

from . import diagram, report as rep
from .case import Case
from .core import LICENCES
from .service import Service
from .store import Store, default_dir

STR = {"type": "string"}


def s(text: str) -> dict:
    return {"type": "string", "description": text}


AUTHOR = s("Who acts: a name of letters, digits, _ and -, beginning with a letter.")
OBJECT = s("An object term, such as pluto or lake_varn.")
CONTENT = s("A content: an atom such as planet, or ~c, (c & d), (c | d), <c>.")
LICENCE = {"type": "string", "enum": list(LICENCES), "description": "The closure assumption."}
ENTRY = {"type": ["integer", "string"], "description": "An entry: its number, or in an isolated record its id, such as e1a2b3c4."}
DRY = {"type": "boolean", "description": "Assess without writing: past, bearing, stability, attackers."}
RECORD = s("The record to use. If it is left out, the record in use.")


class ToolError(ValueError):
    """The call is at fault, and the message says how. The client gets it as a result it can act on."""


class UnknownTool(KeyError):
    pass


def schema(props: dict, optional=()) -> dict:
    return {"type": "object", "properties": props, "required": [k for k in props if k not in optional],
            "additionalProperties": False}


def act(title, desc, **props):
    return title, desc, schema({**props, "dry_run": DRY, "record": RECORD}, ("dry_run", "record"))


def read(title, desc, optional=(), **props):
    return title, desc, schema({**props, "record": RECORD}, (*optional, "record"))


WRITE = {
    "register": act("Register a pair", "Come to represent object under content: deposits the pair. Presupposes nothing.",
                    author=AUTHOR, object=OBJECT, content=CONTENT),
    "eliminate": act("Eliminate a content", "Register ∅⟨content⟩ (fic): held about what is not there. Purely additive.",
                     author=AUTHOR, content=CONTENT),
    "give_up": act("Give up a pair", "Give up a registered pair (object '0' for ∅). An entry, not a deletion.",
                   author=AUTHOR, object=OBJECT, content=CONTENT),
    "notice": act("Notice a holding", "Have one's holding in view: deposits object⟨<content>⟩; presupposes object⟨content⟩.",
                  author=AUTHOR, object=OBJECT, content=CONTENT),
    "withdraw": act("Withdraw a licence", "Withdraw a closure assumption: CLO[W], CLO[rho], CLO[C] or CLO[V].",
                    author=AUTHOR, licence=LICENCE),
    "reestablish": act("Re-establish a licence", "Re-establish a closure assumption after a withdrawal.",
                       author=AUTHOR, licence=LICENCE),
    "infer_from_absence": act("Answer 'no' about an object", "Answer 'no': cross from the pair's absence to a claim about the object, "
                              "on CLO[rho]. Use ask first.", author=AUTHOR, object=OBJECT, content=CONTENT),
    "eliminate_from_absence": act("Answer 'no' about a content",
                                  "Answer 'no' about a content: register ∅⟨content⟩ because no object was found under "
                                  "it, crossing on CLO[rho]. Refused while any object bears the content over your past. "
                                  "eliminate is for a ground other than absence.", author=AUTHOR, content=CONTENT),
    "undertake": act("Undertake a claim", "Undertake (assert) object⟨content⟩. Rests on no licence; issues an authority.",
                     author=AUTHOR, object=OBJECT, content=CONTENT),
    "retract": act("Retract an undertaking", "Retract one's own undertaking, given by entry number.", author=AUTHOR, entry=ENTRY),
    "uptake": act("Take up on another's authority", "Take up another author's undertaking on their authority, citing the issuing entry.",
                  author=AUTHOR, from_author=AUTHOR, object=OBJECT, content=CONTENT, issuing_entry=ENTRY),
    "attend": act("Attend to an entry", "Cite an entry and do nothing else: brings it, and its past, into yours. Settles nothing.",
                  author=AUTHOR, entry=ENTRY),
}

HOUSE = {
    "use_record": ("Make or open a record",
                   "Housekeeping, not an act of the calculus: switch to the named record (created empty "
                   "if new). Each demonstration or trial gets its own record. isolated: true makes "
                   "every answer to an author run over that author's own past only; no tool lifts it. Give the name as "
                   "`record` in later calls. Records are kept until their files are removed.",
                   schema({"name": s("Letters, digits, _ and -, at most 64."), "isolated": {"type": "boolean"}}, ("isolated",))),
    "list_records": ("List the records", "Housekeeping: the named records in the store directory, and which is in use.", schema({})),
    "save_report": ("Save a report as files",
                    "Housekeeping: write the report on a record to the server's output folder, as report.md, hasse.svg and, "
                    "if the machine has a TeX engine and pdf is not false, report.pdf. An earlier report on the record is "
                    "replaced. Returns the folder. The PDF may take a minute the first time. Not served for an isolated record.",
                    schema({"pdf": {"type": "boolean"}, "record": RECORD}, ("pdf", "record"))),
}

READ = {
    "about": ("What this server is", "What this server is, what it does not do, and what it cannot see.", schema({})),
    "record": read("Read the record", "The record: entries, causal pasts, fixed bearings, kept or struck and why. "
                   "Give author to see only that author's past.", ("author",), author=AUTHOR),
    "status": read("Status of the record", "Licences over the whole and the effective record, authorities, residue, struck entries."),
    "ask": read("Ask about a pair", "yes / no / unknown about object⟨content⟩ for an author, without writing. Says whether a 'no' "
                "is open, whether it would be stable, and which unseen entries would attack it.",
                author=AUTHOR, object=OBJECT, content=CONTENT),
    "contents_of": read("Contents of an object", "Every content the effective record holds an object under. Contents, not senses.", object=OBJECT),
    "objects_under": read("Objects under a content", "Every object term the effective record puts under one content. Terms, not objects.",
                          content=CONTENT),
    "locate": read("Locate contradictions", "Where contradictions and disagreements sit: inside a content, an object under c and ~c, "
                   "residue. A report, never a gate."),
    "diverge": read("Compare two authors", "Where two authors' pasts part, quantity by quantity, with the whole record's verdict.",
                    author_a=AUTHOR, author_b=AUTHOR),
    "report": read("Report on the record", "The result of the record in plain words, as markdown for a person to read: what stands, what "
                   "is open and what would close it, what is struck and why, what each author had seen. appendices: true adds "
                   "every entry and, for a run of a case, the agents' own reports and sources. Not served for an isolated record.",
                   ("appendices",), appendices={"type": "boolean"}),
}

# Reads over the whole record: refused while the record is isolated.
WHOLE = ("status", "contents_of", "objects_under", "locate", "diverge", "report", "save_report")
TOOLS = {**WRITE, **READ, **HOUSE}

ANY = {"type": "object"}
OUT = {
    "use_record": {"type": "object", "properties": {"record": STR, "new": {"type": "boolean"}, "entries": {"type": "integer"},
                                                    "isolated": {"type": "boolean"}}, "required": ["record", "entries", "isolated"]},
    "list_records": {"type": "object", "properties": {"records": {"type": "array", "items": STR}, "in_use": STR}, "required": ["records"]},
    "save_report": {"type": "object", "properties": {"folder": STR, "files": {"type": "array", "items": STR}, "pdf": STR},
                    "required": ["folder", "files"]},
    "record": {"type": "object", "properties": {"entries": {"type": "array", "items": ANY}}, "required": ["entries"]},
    "ask": {"type": "object", "properties": {"pair": STR, "over_your_past": STR, "answer": STR}, "required": ["pair", "answer"]},
}
WROTE = {"type": "object", "description": "recorded and entry; or recorded false, refused and why; or, for a dry run, would_record and what the act would do.",
         "properties": {"recorded": {"type": "boolean"}, "entry": ANY, "refused": STR, "why": STR, "would_record": {"type": "boolean"}}}
TEXT = ("about", "report")  # these answer in words, with no structured result


def listing(named: bool = False) -> list[dict]:
    """tools/list. `named`: for a protocol version without sessions, where a call must name its record."""
    out = []
    for name, (title, desc, sch) in TOOLS.items():
        if named and "record" in sch["properties"]:
            sch = {**sch, "required": sch["required"] + ["record"],
                   "properties": {**sch["properties"], "record": s("The record to use, by name.")}}
        t = {"name": name, "title": title, "description": desc, "inputSchema": sch,
             "annotations": {"title": title, "readOnlyHint": name in READ, "destructiveHint": False,
                             "idempotentHint": name not in WRITE, "openWorldHint": False}}
        if name not in TEXT:
            t["outputSchema"] = WROTE if name in WRITE else OUT.get(name, ANY)
        out.append(t)
    return out


KINDS = {"string": str, "boolean": bool, "integer": int}
LONGEST = 2000


def validate(name: str, args, sch: dict) -> None:
    """The part of JSON Schema the tools use. Says everything that is wrong at once."""
    if not isinstance(args, dict):
        raise ToolError(f"{name}: the arguments must be an object")
    props, wrong = sch["properties"], []
    for k in sch["required"]:
        if args.get(k) is None:
            wrong.append(f"{k} is missing")
    for k, v in args.items():
        if k not in props:
            wrong.append(f"{k} is not an argument of {name}; it takes {', '.join(props) or 'none'}")
            continue
        if v is None:
            continue
        p = props[k]
        kinds = p["type"] if isinstance(p["type"], list) else [p["type"]]
        if not any(isinstance(v, KINDS[t]) and not (t == "integer" and isinstance(v, bool)) for t in kinds):
            wrong.append(f"{k} must be {' or '.join(kinds)}")
        elif "enum" in p and v not in p["enum"]:
            wrong.append(f"{k} must be one of {', '.join(p['enum'])}")
        elif isinstance(v, str) and len(v) > LONGEST:
            wrong.append(f"{k} is longer than {LONGEST} characters")
    if wrong:
        raise ToolError(f"{name}: " + "; ".join(wrong))


def run_of(store: Store, name: str, svc) -> "rep.Run":
    """The record as a report reads it."""
    svc._whole()
    m = {"W": sorted(svc.rec.W or []), "V": svc.rec.V} if svc.rec.V is not None else None
    return rep.Run(name, {"model": m, "salt": svc.salt, "specs": [dict(i.spec) for i in svc.rec.items]},
                   Case.find(store.cases, name))


def call(store: Store, name: str, args: Optional[dict] = None, named: bool = False):
    """One tool call. `named`: the call must name its record, and changes nothing about which is in use."""
    if name not in TOOLS:
        raise UnknownTool(name)
    args = {} if args is None else args
    sch = TOOLS[name][2]
    validate(name, args, sch)
    args = {k: v for k, v in args.items() if v is not None}
    if name == "about":
        return Service.about()
    if name == "list_records":
        out = store.list()
        return {"records": out["records"]} if named else out
    if name == "use_record":
        return store.use(args["name"], bool(args.get("isolated")), switch=not named)
    which = args.pop("record", None)
    if which is None:
        if named:
            raise ToolError(f"{name}: record is missing. Name the record; use_record makes one, list_records lists them")
        which = store.name
    if name == "save_report":
        with store.locked():
            run = run_of(store, which, store.open(which))
        return rep.save(run, store.out or default_dir("REGISTRUM_OUT", "out"), args.get("pdf", True))
    with store.locked():
        svc = store.open(which)
        try:
            return _call(store, which, svc, name, args)
        except BaseException:
            store._have.pop(which, None) if store.dir else None  # read it afresh next time
            raise
        finally:
            store.keep(which)


def _call(store, which, svc, name, args):
    if name in WHOLE:
        svc._whole()
    if name in WRITE:
        dry = args.pop("dry_run", False)
        return svc.act({"kind": name, **args}, dry_run=dry)
    if name == "record":
        return svc.record(args.get("author"))
    if name == "status":
        return svc.status()
    if name == "ask":
        return svc.ask(args["author"], args["object"], args["content"])
    if name == "contents_of":
        return svc.contents_of(args["object"])
    if name == "objects_under":
        return svc.objects_under(args["content"])
    if name == "locate":
        return svc.locate()
    if name == "diverge":
        return svc.diverge(args["author_a"], args["author_b"])
    return rep.report(run_of(store, which, svc), bool(args.get("appendices")))


def picture(store: Store, which: str) -> str:
    with store.locked():
        run = run_of(store, which, store.open(which))
    return diagram.svg(run)
