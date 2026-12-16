"""registrum: one command.

    registrum [serve]                        the MCP server, on stdio
    registrum call --record NAME TOOL JSON   one tool call
    registrum report NAME ... | --all        a record's report as markdown, SVG and PDF
    registrum web                            a page for a person, on this machine only
    registrum case new|check|prompt|keep     the files of a case (registrum case --help)

Each takes --store-dir, --cases and --out. `python3 -m registrum` is the same command.
"""

from __future__ import annotations

import argparse
import os
import sys

from . import server
from .server import options, store_of


def report(argv):
    from . import report as rep
    ap = options(argparse.ArgumentParser(prog="registrum report", description="Write NAME/report.md, hasse.svg and report.pdf to the output folder."))
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every record in the folder")
    ap.add_argument("--no-pdf", action="store_true")
    o = ap.parse_args(argv)
    store = store_of(o)
    names = store.names() if o.all else o.names
    if not names:
        ap.error("name a record, or give --all")
    for n in names:
        if not store.exists(n):
            sys.exit(f"there is no record {n!r} in {store.dir}")
        got = rep.save(rep.load(store.path(n), store.cases), store.out, not o.no_pdf)
        print(f"{got['folder']}: {', '.join(got['files'])}" + (f" ({got['pdf']})" if "pdf" in got else ""))


def case(argv):
    from . import case as cs
    ap = options(argparse.ArgumentParser(prog="registrum case", description="The files of a case. See the guide."))
    sub = ap.add_subparsers(dest="do", required=True)
    p = sub.add_parser("new", help="make a case folder to fill in")
    p.add_argument("name")
    p = sub.add_parser("check", help="look for faults in a case before it is run")
    p.add_argument("name")
    p = sub.add_parser("prompt", help="print the prompt for one author, and keep a copy with the run")
    p.add_argument("record", help="CASE-RUN, such as lake-1")
    p.add_argument("author", help="an author with a packet, or Commission")
    p.add_argument("--phase", type=int, required=True)
    p.add_argument("--knows", default="", help="authors whose entries this one is shown, comma-separated")
    p.add_argument("--turn", type=int, default=1, help="2 for an author's second packet, and so on")
    p = sub.add_parser("keep", help="keep an agent's final report, read from standard input")
    p.add_argument("record")
    p.add_argument("author")
    p.add_argument("--phase", type=int, required=True)
    o = ap.parse_args(argv)
    store = store_of(o)
    try:
        if o.do == "new":
            print(cs.new(store.cases, o.name))
        elif o.do == "check":
            bad, note = cs.check(os.path.join(store.cases, o.name))
            for x in bad:
                print("fault: " + x)
            for x in note:
                print("note:  " + x)
            print(f"{len(bad)} faults, {len(note)} notes")
            sys.exit(1 if bad else 0)
        else:
            c = cs.Case.find(store.cases, o.record)
            if not c:
                raise ValueError(f"no case for {o.record!r} in {store.cases}: there must be a folder with a case.json")
            if o.do == "keep":
                print(cs.keep_report(c, o.author, o.phase, sys.stdin.read()))
            else:
                with store.locked():
                    svc = store.open(o.record)
                print(cs.make_prompt(c, svc, o.record, o.author, o.phase, [a for a in o.knows.split(",") if a], o.turn - 1))
    except (OSError, ValueError) as e:
        sys.exit(str(e))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("help", "-h", "--help"):
        print(__doc__)
        return
    do = argv.pop(0) if argv and not argv[0].startswith("-") else "serve"
    if do == "serve":
        server.main(argv)
    elif do == "call":
        from . import cli
        cli.main(argv)
    elif do == "web":
        from . import web
        web.main(argv)
    elif do in ("report", "case"):
        {"report": report, "case": case}[do](argv)
    else:
        sys.exit(f"unknown command {do!r}\n\n{__doc__}")


if __name__ == "__main__":
    main()
