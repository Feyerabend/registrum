"""An MCP server over stdio: JSON-RPC 2.0, one message per line. Standard library only.

    python3 -m registrum.server --store-dir DIR [--cases DIR] [--out DIR]

It speaks both ways of opening a connection. A client of protocol 2026-07-28 sends its version with
every request and there is no session, so each call names its record. An older client begins with
`initialize`, and may then leave the record out and use the one in use. `Server.handle` takes one
message and returns the answer, so it can be tested, or put on another transport, without stdio.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from typing import Optional

from . import __version__
from . import tools as T
from .content import Malformed, object_term
from .core import Refused
from .service import Service
from .store import Store, default_dir
from .tools import call, picture  # noqa: F401  (the dispatch the command line and older scripts import from here)

MODERN = ("2026-07-28",)
LEGACY = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
PARSE, INVALID, NO_METHOD, BAD_PARAMS, INTERNAL, BAD_VERSION = -32700, -32600, -32601, -32602, -32603, -32022
META = "io.modelcontextprotocol/"
INFO = {"name": "registrum", "title": "A register and a partially ordered record", "version": __version__}
HERE = os.path.dirname(os.path.abspath(__file__))
HOUR = 3600_000

INSTRUCTIONS = Service.about() + """

How to use it. Make a record with use_record and give its name as `record` in every call. Write as one
author, under one name. Try an act with dry_run first if you are unsure, and call ask before any 'no'.
An act that cannot be performed is answered with recorded: false and the reason. Record only what you
have a source for. Read registrum://card (one page) before writing, and registrum://guide to design a case or to
use the interface. Ask for `report` when a person is to read the result."""

DOCS = {
    "registrum://card": ("card", "The acts on one page", "When to use each act, and what to leave alone. Read it before writing.", "card.md"),
    "registrum://guide": ("guide", "Guide: cases, packets and the interface",
                     "How to write a case with its brief, terms and packets, how to run it, and how to call the server.", "guide.md"),
}
TEMPLATES = {
    "registrum://record/{name}": ("record", "A record", "The entries with their pasts, and which are kept or struck.", "application/json"),
    "registrum://record/{name}/report": ("report", "A report", "The result of a record in plain words, with every entry.", "text/markdown"),
    "registrum://record/{name}/diagram": ("diagram", "A diagram", "The record as a Hasse diagram.", "image/svg+xml"),
}


def arg(name, desc, required=True):
    return {"name": name, "description": desc, "required": required}


PROMPTS = {
    "write_as_author": ("Write to a record as one author", "Record what one author's sources support, and nothing else.",
                        [arg("record", "The record's name"), arg("author", "The author's name in the record"),
                         arg("sources", "What this author knows, with its sources: a packet, or the text itself"),
                         arg("known", "Entries of others this author knew of, by number or id", False)]),
    "settle_record": ("Settle what can be settled", "Read a whole record and settle what its sources allow, leaving the rest open.",
                      [arg("record", "The record's name")]),
    "design_case": ("Design a case", "Write the terms, the brief and the packets for a case, after the guide.",
                    [arg("subject", "What the case is about"), arg("sources", "Where the sources are, if they are at hand", False)]),
}


def doc(name: str) -> str:
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


def prompt(name: str, a: dict) -> str:
    if name == "write_as_author":
        known = a.get("known") or "none"
        return (f"You are **{a['author']}**, one author writing to the shared record `{a['record']}` through the registrum tools. "
                f"Pass author `{a['author']}` and record `{a['record']}` in every call. Others write to the same record.\n\n"
                "Read the sources below and record what they support, and nothing they do not support, however well you know it "
                "from elsewhere. When you are done, say in three to five sentences what you recorded and why.\n\n"
                f"{doc('card.md')}\n\n## Entries you know of\n\n{known}\n\n## Your sources\n\n{a['sources']}")
    if name == "settle_record":
        return (f"You are **Commission**, an author writing to the shared record `{a['record']}` through the registrum tools. Pass "
                f"author `Commission` and record `{a['record']}`. Call `record` and `status`. Then settle what can be settled, and "
                "leave the rest as it is. You have no sources of your own, so write nothing that no source in the record supports. "
                "You are not told how disagreements are settled here: find out from what the tools tell you. Use `dry_run` before "
                "you write. When you are done, say what you found unsettled, what you did about each item, and what you left open "
                f"and why.\n\n{doc('card.md')}")
    src = f" The sources are here: {a['sources']}." if a.get("sources") else ""
    return (f"Design a case on this subject: {a['subject']}.{src} Follow the guide below. Find the sources first and write the packets "
            "from them, never from memory. Show me the phases table and the terms before you write the packets.\n\n" + doc("guide.md"))


class Problem(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.code, self.data = code, data


class Server:
    def __init__(self, store: Store, author: Optional[str] = None):
        """`author`: the only author this server takes acts, questions and readings for, fixed by whoever starts it."""
        self.store, self.author = store, object_term(author) if author else None

    # ------------------------------------------------------------------ messages

    def handle(self, msg):
        """One decoded message to its answer, or None when there is nothing to answer."""
        if isinstance(msg, list):  # a batch, which protocol 2025-03-26 allowed
            if not msg:
                return self.error(None, Problem(INVALID, "an empty batch"))
            return [a for a in map(self.handle, msg) if a is not None] or None
        if not isinstance(msg, dict):
            return self.error(None, Problem(INVALID, "a message must be a JSON object"))
        mid, method, params = msg.get("id"), msg.get("method"), msg.get("params")
        if "id" not in msg and isinstance(method, str):
            return None  # a notification; the server works one request at a time, so a cancellation comes too late
        try:
            if isinstance(mid, bool) or not isinstance(mid, (str, int)):
                mid = None
                raise Problem(INVALID, "the id must be a string or a whole number")
            if msg.get("jsonrpc") != "2.0" or not isinstance(method, str):
                raise Problem(INVALID, "not a JSON-RPC 2.0 request")
            params = {} if params is None else params
            if not isinstance(params, dict):
                raise Problem(BAD_PARAMS, "params must be an object")
            modern = self.modern(method, params)
            result = self.answer(method, params, modern)
            if modern:
                result = {"resultType": "complete", **result, "_meta": {META + "serverInfo": INFO}}
            return {"jsonrpc": "2.0", "id": mid, "result": result}
        except Problem as e:
            return self.error(mid, e)
        except Exception as e:
            traceback.print_exc(file=sys.stderr)
            return self.error(mid, Problem(INTERNAL, f"{type(e).__name__}: {e}"))

    @staticmethod
    def error(mid, e: Problem) -> dict:
        err = {"code": e.code, "message": str(e)}
        if e.data is not None:
            err["data"] = e.data
        return {"jsonrpc": "2.0", "id": mid, "error": err}

    @staticmethod
    def modern(method: str, params: dict) -> bool:
        """Whether the request carries its protocol version, as 2026-07-28 has it."""
        meta = params.get("_meta")
        v = meta.get(META + "protocolVersion") if isinstance(meta, dict) else None
        if v is None:
            if method == "server/discover":
                raise Problem(BAD_PARAMS, f"_meta must have {META}protocolVersion and {META}clientCapabilities")
            return False
        if v in LEGACY:
            return False
        if v not in MODERN:
            raise Problem(BAD_VERSION, "Unsupported protocol version", {"supported": list(MODERN + LEGACY), "requested": v})
        if not isinstance(meta.get(META + "clientCapabilities"), dict):
            raise Problem(BAD_PARAMS, f"_meta must have {META}clientCapabilities")
        if method in ("initialize", "ping"):
            raise Problem(NO_METHOD, f"{method} is not a method of protocol {v}")
        return True

    # ------------------------------------------------------------------- methods

    CAPABILITIES = {"tools": {}, "resources": {}, "prompts": {}}

    def answer(self, method: str, params: dict, modern: bool) -> dict:
        keep = (lambda ms, scope="public": {"ttlMs": ms, "cacheScope": scope}) if modern else (lambda *a: {})
        if method == "initialize":
            v = params.get("protocolVersion")
            return {"protocolVersion": v if v in LEGACY else LEGACY[0], "capabilities": self.CAPABILITIES,
                    "serverInfo": INFO, "instructions": INSTRUCTIONS}
        if method == "server/discover":
            return {"supportedVersions": list(MODERN + LEGACY), "capabilities": self.CAPABILITIES,
                    "instructions": INSTRUCTIONS, **keep(HOUR)}
        if method == "ping":
            return {}
        if method == "tools/list":
            self.page(params)
            return {"tools": T.listing(named=modern), **keep(HOUR)}
        if method == "tools/call":
            return self.tool(params, modern)
        if method == "resources/list":
            self.page(params)
            return {"resources": [{"uri": u, "name": n, "title": t, "description": d, "mimeType": "text/markdown"}
                                  for u, (n, t, d, _) in DOCS.items()], **keep(HOUR)}
        if method == "resources/templates/list":
            self.page(params)
            return {"resourceTemplates": [{"uriTemplate": u, "name": n, "title": t, "description": d, "mimeType": m}
                                          for u, (n, t, d, m) in TEMPLATES.items()], **keep(HOUR)}
        if method == "resources/read":
            uri = params.get("uri")
            text, mime = self.resource(uri, modern)
            return {"contents": [{"uri": uri, "mimeType": mime, "text": text}], **keep(HOUR if uri in DOCS else 0, "public" if uri in DOCS else "private")}
        if method == "prompts/list":
            self.page(params)
            return {"prompts": [{"name": n, "title": t, "description": d, "arguments": a} for n, (t, d, a) in PROMPTS.items()], **keep(HOUR)}
        if method == "prompts/get":
            return self.prompt(params)
        raise Problem(NO_METHOD, f"unknown method {method!r}")

    @staticmethod
    def page(params: dict) -> None:
        if params.get("cursor") is not None:
            raise Problem(BAD_PARAMS, "the lists have one page, so no cursor is valid")

    def tool(self, params: dict, modern: bool) -> dict:
        name = params.get("name")
        if not isinstance(name, str):
            raise Problem(BAD_PARAMS, "name must be the name of a tool")
        try:
            self.own(params.get("arguments"))
            r = call(self.store, name, params.get("arguments"), named=modern)
        except T.UnknownTool:
            raise Problem(BAD_PARAMS, f"unknown tool {name!r}")
        except (Refused, ValueError) as e:  # the client can mend this, so it is a result
            return {"content": [{"type": "text", "text": str(e)}], "isError": True}
        except Exception as e:
            traceback.print_exc(file=sys.stderr)
            return {"content": [{"type": "text", "text": f"the server failed: {type(e).__name__}: {e}"}], "isError": True}
        if isinstance(r, str):
            return {"content": [{"type": "text", "text": r}], "isError": False}
        return {"content": [{"type": "text", "text": json.dumps(r, ensure_ascii=False, indent=1)}], "structuredContent": r, "isError": False}

    def own(self, args) -> None:
        """Refuse a call in another author's name. Refused, not corrected: an act meant for one author must not be
        recorded as another's."""
        who = args.get("author") if isinstance(args, dict) else None
        if self.author and isinstance(who, str) and who.strip() != self.author:
            raise T.ToolError(f"this server was started for the author {self.author}, not {who!r}; nothing was recorded")

    def resource(self, uri, modern: bool) -> tuple[str, str]:
        if uri in DOCS:
            return doc(DOCS[uri][3]), "text/markdown"
        # the code for a resource that is not there changed in 2026-07-28
        missing = BAD_PARAMS if modern else -32002
        part = uri[len("registrum://record/"):].split("/") if isinstance(uri, str) and uri.startswith("registrum://record/") else []
        if not part or not part[0] or len(part) > 2 or part[1:] not in ([], ["report"], ["diagram"]):
            raise Problem(missing, "Resource not found", {"uri": uri})
        name, what = part[0], part[1] if part[1:] else ""
        try:
            if not self.store.exists(name):
                raise Problem(missing, "Resource not found", {"uri": uri})
            if what == "diagram":
                return picture(self.store, name), "image/svg+xml"
            if what == "report":
                return call(self.store, "report", {"record": name, "appendices": True}), "text/markdown"
            return json.dumps(call(self.store, "record", {"record": name}), ensure_ascii=False, indent=1), "application/json"
        except (Refused, ValueError) as e:
            raise Problem(BAD_PARAMS, str(e), {"uri": uri})

    @staticmethod
    def prompt(params: dict) -> dict:
        name, a = params.get("name"), params.get("arguments") or {}
        if not isinstance(name, str) or name not in PROMPTS:
            raise Problem(BAD_PARAMS, f"unknown prompt {name!r}")
        _, desc, args = PROMPTS[name]
        miss = [x["name"] for x in args if x["required"] and not (isinstance(a, dict) and a.get(x["name"]))]
        if miss:
            raise Problem(BAD_PARAMS, f"prompt {name} needs {', '.join(miss)}")
        return {"description": desc, "messages": [{"role": "user", "content": {"type": "text", "text": prompt(name, a)}}]}


def options(ap: argparse.ArgumentParser) -> argparse.ArgumentParser:
    ap.add_argument("--store-dir", default=None, help="folder of records, one JSON file each (REGISTRUM_DATA, else ~/.registrum/data)")
    ap.add_argument("--cases", default=None, help="folder of cases, for reports (REGISTRUM_CASES, else ~/.registrum/cases)")
    ap.add_argument("--out", default=None, help="folder for saved reports (REGISTRUM_OUT, else ~/.registrum/out)")
    return ap


def store_of(o) -> Store:
    full = lambda p: os.path.abspath(os.path.expanduser(p))  # noqa: E731
    return Store(None if getattr(o, "memory", False) else full(o.store_dir or default_dir("REGISTRUM_DATA", "data")),
                 full(o.cases or default_dir("REGISTRUM_CASES", "cases")), full(o.out or default_dir("REGISTRUM_OUT", "out")))


def main(argv=None):
    ap = options(argparse.ArgumentParser(prog="registrum", description="The MCP server, on stdio."))
    ap.add_argument("--memory", action="store_true", help="keep the records in memory only: they are gone when the server stops")
    ap.add_argument("--as", dest="author", metavar="AUTHOR", default=os.environ.get("REGISTRUM_AUTHOR"),
                    help="the one author this server writes for; a call naming another is refused (REGISTRUM_AUTHOR, else any)")
    ap.add_argument("--version", action="version", version=f"registrum {__version__}")
    o = ap.parse_args(argv)
    try:
        server = Server(store_of(o), o.author)
    except Malformed as e:
        ap.error(f"the author (--as or REGISTRUM_AUTHOR): {e}")
    # stdout carries messages and nothing else: whatever is printed by mistake goes to stderr
    out, sys.stdout = sys.stdout.buffer, sys.stderr
    try:
        for line in sys.stdin.buffer:
            if not line.strip():
                continue
            try:
                msg = json.loads(line)
            except (ValueError, RecursionError) as e:
                answer = server.error(None, Problem(PARSE, f"not JSON: {e}"))
            else:
                answer = server.handle(msg)
            if answer is not None:
                out.write(json.dumps(answer, ensure_ascii=False).encode("utf-8", "replace") + b"\n")
                out.flush()
    except (BrokenPipeError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    main()
