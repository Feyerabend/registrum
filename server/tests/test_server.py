"""The server as a program: the protocol, the store, isolation, the page, the files of a case, and
the report on every trial record. The calculus itself is tested in test_book.py.

    python3 tests/test_server.py
"""

import concurrent.futures
import glob
import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TRIALS = os.path.join(os.path.dirname(ROOT), "trials")
sys.path.insert(0, ROOT)
from registrum import diagram, report, web  # noqa: E402
from registrum.case import Case, check, keep_report, make_prompt, new  # noqa: E402
from registrum.core import Refused  # noqa: E402
from registrum.server import LEGACY, MODERN, Server  # noqa: E402
from registrum.store import Store  # noqa: E402
from registrum.tools import OUT, TOOLS, WHOLE, WRITE, call, listing  # noqa: E402

bad = 0


def ok(name, cond, got=""):
    global bad
    bad += not cond
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else f"   {got}"))


def raises(kind, f):
    try:
        f()
    except kind as e:
        return str(e) or True
    return False


META = {"io.modelcontextprotocol/protocolVersion": MODERN[0], "io.modelcontextprotocol/clientCapabilities": {}}


def ask(s, method, params=None, modern=False, mid=1):
    p = dict(params or {})
    if modern:
        p["_meta"] = META
    return s.handle({"jsonrpc": "2.0", "id": mid, "method": method, "params": p})


def tool(s, name, /, _modern=False, **args):
    return ask(s, "tools/call", {"name": name, "arguments": args}, _modern)["result"]


def env():
    return {**os.environ, "PYTHONPATH": ROOT}


# ------------------------------------------------------------------ protocol

s = Server(Store())
for v in LEGACY:
    ok(f"initialize answers {v} with {v}", ask(s, "initialize", {"protocolVersion": v})["result"]["protocolVersion"] == v)
ok("an unknown version is answered with one the server has",
   ask(s, "initialize", {"protocolVersion": "1999-01-01"})["result"]["protocolVersion"] == LEGACY[0])
ok("a notification is not answered", s.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None)
ok("ping", ask(s, "ping")["result"] == {})
d = ask(s, "server/discover", modern=True)["result"]
ok("server/discover gives versions, capabilities and cache hints",
   d["supportedVersions"][0] == MODERN[0] and {"tools", "resources", "prompts"} <= set(d["capabilities"]) and d["ttlMs"] >= 0 and d["cacheScope"] == "public")
lists = {"tools/list": "tools", "resources/list": "resources", "resources/templates/list": "resourceTemplates", "prompts/list": "prompts"}
for m, k in lists.items():
    a, b = ask(s, m)["result"], ask(s, m, modern=True)["result"]
    ok(f"{m}: a full result for 2026-07-28 and a plain one before it",
       b["resultType"] == "complete" and "ttlMs" in b and "_meta" in b and a[k] and not {"resultType", "ttlMs"} & set(a))
code = lambda r: r["error"]["code"]  # noqa: E731
r = s.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": {**META, "io.modelcontextprotocol/protocolVersion": "1900-01-01"}}})
ok("a version the server lacks: -32022 with those it has", code(r) == -32022 and MODERN[0] in r["error"]["data"]["supported"])
r = s.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": MODERN[0]}}})
ok("a modern request without capabilities: -32602", code(r) == -32602)
ok("initialize is no method of 2026-07-28", code(ask(s, "initialize", modern=True)) == -32601)
ok("unknown method: -32601", code(ask(s, "tools/destroy")) == -32601)
ok("unknown tool: -32602", code(ask(s, "tools/call", {"name": "nope"})) == -32602)
ok("params that are not an object: -32602", code(s.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": [1]})) == -32602)
for m in (3, "x", None, {}, {"id": 1}, {"jsonrpc": "2.0", "id": None, "method": "ping"}, {"jsonrpc": "2.0", "id": True, "method": "ping"}, []):
    ok(f"{json.dumps(m)} is refused as a request: -32600", code(s.handle(m)) == -32600)
ok("a batch is answered in order", [a["id"] for a in s.handle([{"jsonrpc": "2.0", "id": i, "method": "ping"} for i in (1, 2)])] == [1, 2])

# the process itself: bad lines do not stop it, stdout has messages only, and it ends with its input
lines = [b"{not json", b"", b"\xff\xfe", b"[" * 100000, json.dumps({"jsonrpc": "2.0", "id": "å", "method": "ping"}).encode()]
p = subprocess.run([sys.executable, "-m", "registrum", "--memory"], input=b"\n".join(lines) + b"\n", capture_output=True, env=env(), timeout=60)
got = [json.loads(x) for x in p.stdout.splitlines()]
ok("bad lines get -32700 and the next one is answered", [a.get("error", {}).get("code") for a in got] == [-32700] * 3 + [None] and got[-1]["id"] == "å" and p.returncode == 0, got)

# --------------------------------------------------------------------- tools

t = {x["name"]: x for x in listing()}
ok("every tool has a title, a description, a closed schema and annotations",
   all(x["title"] and x["description"] and x["inputSchema"]["additionalProperties"] is False and len(x["annotations"]) == 5 for x in t.values()))
ok("only the reads are marked read-only", {n for n, x in t.items() if x["annotations"]["readOnlyHint"]} == set(TOOLS) - set(WRITE) - {"use_record", "list_records", "save_report"})
ok("for 2026-07-28 a record must be named", all("record" in x["inputSchema"]["required"] for x in listing(True) if "record" in x["inputSchema"]["properties"]))
wrong = {"a missing argument": {"author": "A", "object": "o"}, "an unknown one": {"author": "A", "object": "o", "content": "p", "colour": "red"},
         "a wrong type": {"author": "A", "object": 3, "content": "p"}, "an over-long one": {"author": "A", "object": "o", "content": "p" * 3000}}
for what, a in wrong.items():
    r = tool(s, "register", **a)
    ok(f"{what} is an error the caller can read", r["isError"] and r["content"][0]["text"].startswith("register: "), r)
ok("a licence that does not exist", tool(s, "withdraw", author="A", licence="CLO[X]")["isError"])
r = tool(s, "register", author="A", object="o", content="~" * 1900 + "p")["structuredContent"]
ok("a content nested too deep to be read again is refused", r["recorded"] is False and "nested" in r["refused"], r)
s = Server(Store())
r = tool(s, "register", author="A", object="o", content="p")
ok("an act gives the same answer as data and as text", r["structuredContent"]["recorded"] and json.loads(r["content"][0]["text"]) == r["structuredContent"])
r = tool(s, "give_up", author="B", object="o", content="q")
ok("an act that cannot be performed is an answer, not an error", r["isError"] is False and r["structuredContent"]["recorded"] is False)
ok("report and about are text", "structuredContent" not in tool(s, "report") and "structuredContent" not in tool(s, "about"))
r = tool(s, "record", _modern=True)
ok("2026-07-28: a call that names no record is not sent to some other one", r["isError"] and "record is missing" in r["content"][0]["text"])
tool(s, "use_record", _modern=True, name="two")
ok("2026-07-28: opening a record changes nothing for other callers", s.store.name == "main")
tool(s, "register", _modern=True, record="two", author="A", object="x", content="y")
ok("each call goes to the record it names", len(call(s.store, "record", {"record": "two"})["entries"]) == 1 == len(call(s.store, "record")["entries"]))
ok("a record that does not exist is not made by a misspelling", raises(ValueError, lambda: call(s.store, "register", {"record": "tow", "author": "A", "object": "x", "content": "y"})) and "tow" not in s.store.names())
for n in ("../x", "a/b", "", "a" * 65, "x.json"):
    ok(f"{n[:8]!r} is no record name", bool(raises(ValueError, lambda: s.store.use(n))))


def fits(v, sch):
    kinds = {"object": dict, "string": str, "boolean": bool, "integer": int, "array": list}
    return (isinstance(v, kinds[sch["type"]]) and all(k in v for k in sch.get("required", [])) and
            all(fits(v[k], x) for k, x in sch.get("properties", {}).items() if k in v) if sch["type"] == "object" else
            isinstance(v, kinds[sch["type"]]) and all(fits(x, sch["items"]) for x in v) if sch["type"] == "array" and "items" in sch else isinstance(v, kinds[sch["type"]]))


with tempfile.TemporaryDirectory() as tmp:
    st = Store(os.path.join(tmp, "d"), out=os.path.join(tmp, "o"))
    st.use("r")
    call(st, "register", {"record": "r", "author": "A", "object": "o", "content": "p"})
    args = {"use_record": {"name": "r"}, "list_records": {}, "save_report": {"record": "r", "pdf": False}, "record": {"record": "r"},
            "ask": {"record": "r", "author": "A", "object": "o", "content": "p"}}
    for n, sch in OUT.items():
        ok(f"{n} answers as its output schema says", fits(call(st, n, args[n]), sch))

# ----------------------------------------------------------- resources, prompts

names = [x["uri"] for x in ask(s, "resources/list")["result"]["resources"]]
for u in names + ["registrum://record/two", "registrum://record/two/report", "registrum://record/two/diagram"]:
    c = ask(s, "resources/read", {"uri": u}, True)["result"]["contents"][0]
    ok(f"{u} can be read", c["uri"] == u and len(c["text"]) > 100)
for u in ("registrum://nothing", "registrum://record/none", "registrum://record/two/other", "registrum://record/../../x", "file:///etc/passwd", None):
    ok(f"{u} is not found", code(ask(s, "resources/read", {"uri": u}, True)) == -32602 and code(ask(s, "resources/read", {"uri": u})) in (-32002, -32602))
for q in ask(s, "prompts/list")["result"]["prompts"]:
    a = {x["name"]: "V" + x["name"] for x in q["arguments"] if x["required"]}
    r = ask(s, "prompts/get", {"name": q["name"], "arguments": a})["result"]["messages"][0]["content"]["text"]
    ok(f"prompt {q['name']} uses its arguments and needs them", all(v in r for v in a.values()) and code(ask(s, "prompts/get", {"name": q["name"]})) == -32602)
ok("the card names every act", all(f"`{n}`" in open(os.path.join(ROOT, "registrum", "card.md"), encoding="utf-8").read() for n in WRITE))
guide = open(os.path.join(ROOT, "registrum", "guide.md"), encoding="utf-8").read()
ok("the guide names every tool, resource and prompt", all(f"`{n}`" in guide for n in [*TOOLS, *names, "write_as_author", "settle_record", "design_case"]))

# ----------------------------------------------------------- several at once

with tempfile.TemporaryDirectory() as tmp:
    def one(i):
        return subprocess.run([sys.executable, "-m", "registrum", "call", "--store-dir", tmp, "--record", "r", "register",
                               json.dumps({"author": f"A{i}", "object": f"o{i}", "content": "p"})], capture_output=True, env=env()).returncode
    st = Store(tmp)
    st.use("r")
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        a = [ex.submit(one, i) for i in range(12)]
        b = [ex.submit(call, st, "register", {"record": "r", "author": f"B{i}", "object": f"x{i}", "content": "p"}) for i in range(12)]
        done = [f.result() for f in a + b]
    n = {e["author"] for e in call(st, "record", {"record": "r"})["entries"]}
    ok("twelve processes and twelve threads write at once and nothing is lost", len(n) == 24 == len(Store(tmp).open("r").rec.items), len(n))
    with open(os.path.join(tmp, "broken.json"), "w") as f:
        f.write("{")
    ok("a damaged file is reported, not overwritten", raises(ValueError, lambda: call(st, "register", {"record": "broken", "author": "A", "object": "o", "content": "p"})) and open(os.path.join(tmp, "broken.json")).read() == "{")

# ----------------------------------------------------------------- isolation

with tempfile.TemporaryDirectory() as tmp:
    st = Store(tmp, out=tmp)
    st.use("i", isolated=True)
    call(st, "register", {"record": "i", "author": "A", "object": "o", "content": "p"})
    z = {"record": "i"}
    extra = {"contents_of": {"object": "o"}, "objects_under": {"content": "p"}, "diverge": {"author_a": "A", "author_b": "B"}}
    ok("no tool reads an isolated record whole", all(raises(Refused, lambda: call(st, n, {**z, **extra.get(n, {})})) for n in (*WHOLE, "record")))
    q = Server(st)
    ok("nor does a resource", all("error" in ask(q, "resources/read", {"uri": f"registrum://record/i{x}"}) for x in ("", "/report", "/diagram")))
    st.use("i")
    ok("opening it again does not lift the isolation", st.open("i").isolated and raises(Refused, lambda: call(st, "status", z)))
    alone = json.dumps(call(st, "register", {**z, "author": "B", "object": "o", "content": "q", "dry_run": True}))
    ok("an answer to one author does not show that another wrote", "kept" not in alone and "attacked" not in alone)

# ----------------------------------------------- a server started for one author

with tempfile.TemporaryDirectory() as tmp:
    st = Store(tmp, out=tmp)
    st.use("i", isolated=True)
    q, act = Server(st, "A"), dict(record="i", object="o", content="p")
    was = open(os.path.join(tmp, "i.json"), "rb").read()
    no = [tool(q, "register", author="B", **act), tool(q, "ask", author="B", **act), tool(q, "record", record="i", author="B"),
          tool(q, "register", _modern=True, author="B", **act)]
    ok("a call in another author's name is refused", all(r["isError"] and "started for the author A" in r["content"][0]["text"] for r in no), no)
    ok("and nothing is recorded", open(os.path.join(tmp, "i.json"), "rb").read() == was)
    ok("a call that names no author is refused", tool(q, "register", **act)["isError"])
    r = tool(q, "register", author="A", **act)["structuredContent"]
    ok("a call in its own author's name goes through", r["recorded"] and r["entry"]["author"] == "A", r)
    b = call(st, "register", {**act, "author": "B", "content": "q"})["entry"]["entry"]
    r = tool(q, "uptake", record="i", author="A", from_author="B", object="o", content="q", issuing_entry=b)
    ok("another author may still be named as the one taken up", not r["isError"], r)
    ok("a server started for no author takes any", not tool(Server(st), "register", author="B", record="i", object="o2", content="p")["isError"])

    def start(*a, **e):
        line = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "register", "arguments": {
            "author": "B", "object": "o", "content": "p"}}}).encode() + b"\n"
        return subprocess.run([sys.executable, "-m", "registrum", "--memory", *a], input=line, capture_output=True, env={**env(), **e}, timeout=60)
    ok("--as and REGISTRUM_AUTHOR fix the author", all(json.loads(p.stdout)["result"]["isError"] for p in (start("--as", "A"), start(REGISTRUM_AUTHOR="A"))))
    ok("--as goes before REGISTRUM_AUTHOR", not json.loads(start("--as", "B", REGISTRUM_AUTHOR="A").stdout)["result"]["isError"])
    ok("a name that no author can have stops the server", start("--as", "not a name").returncode == 2)

# ------------------------------------------------------------------ the page

with tempfile.TemporaryDirectory() as tmp:
    h = web.serve(Store(tmp, out=tmp), 0)
    port = h.server_address[1]
    threading.Thread(target=h.serve_forever, daemon=True).start()

    def req(method, path, body=None, **head):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.request(method, path, body, {k.replace("_", "-"): v for k, v in head.items()})
        a = c.getresponse()
        return a.status, a.read().decode(), a
    J = dict(Content_Type="application/json")
    new_ = json.dumps({"tool": "use_record", "args": {"name": "w"}})
    ok("the page and its files are served", all(req("GET", p)[0] == 200 for p in ("/", "/app.js", "/style.css", "/api/overview", "/api/card")))
    ok("it listens on this machine only", h.server_address[0] == "127.0.0.1")
    ok("another host name is refused", req("GET", "/api/overview", Host="evil.example")[0] == 403)
    ok("another site's page is refused", req("POST", "/api/call", new_, Origin="http://evil.example", **J)[0] == 403)
    ok("a form from another page is refused", req("POST", "/api/call", new_, Content_Type="text/plain")[0] == 404)
    ok("nothing was made by those", not os.path.exists(os.path.join(tmp, "w.json")))
    ok("no other file is served", all(req("GET", p)[0] == 404 for p in ("/../server.py", "/web.py", "/%2e%2e/web.py", "/w.json")))
    ok("a request that is too large is refused", req("POST", "/api/call", "x" * 70000, **J)[0] == 413)
    ok("a call goes through", req("POST", "/api/call", new_, **J)[0] == 200 and os.path.exists(os.path.join(tmp, "w.json")))
    ok("a faulty call is explained", req("POST", "/api/call", json.dumps({"tool": "register", "args": {"record": "w"}}), **J)[0] == 400)
    ok("the content policy allows no foreign code", "script-src 'self'" in req("GET", "/")[2].getheader("Content-Security-Policy"))
    h.shutdown()
    h.server_close()

# ------------------------------------------------------------ a case, as the guide has it

with tempfile.TemporaryDirectory() as tmp:
    d = new(tmp, "demo")
    ok("an unfilled case has faults", len(check(d)[0]) > 0)
    wr = lambda f, t: open(os.path.join(d, f), "w", encoding="utf-8").write(t)  # noqa: E731
    wr("case.json", json.dumps(dict(title="Demo, 1931", made_up=True, agents="", about="Two write.", ask="What stands?")))
    b = open(os.path.join(d, "brief.md"), encoding="utf-8").read()
    b = re.sub(r"\*\*Object terms:\*\*.*?\n\n", "**Object terms:** `lake_varn` (a lake).\n\n", b, flags=re.S)
    wr("brief.md", re.sub(r"\*\*Contents:\*\*.*?\n\n", "**Contents:** `holds_char` (char live in it).\n\n", b, flags=re.S))
    os.remove(os.path.join(d, "packet-example.md"))
    os.remove(os.path.join(d, "SOURCES.md"))
    wr("packet-tomas.md", guide.split("```markdown\n")[1].split("\n```")[0].split("## Sources")[0] + "## Entries you know of\n\n{KNOWN}\n")
    wr("packet-rut.md", "# Packet: Rut Ek, 1934\n\n*Your standpoint is Rut Ek in 1934. Write as the author **Rut**.*\n\n1. **Char.** She caught none.\n\n## Entries you know of\n\n{KNOWN}\n")
    ok("the guide's own packet, in a filled case, passes the check", check(d) == ([], []), check(d))
    st = Store(os.path.join(tmp, "d"), tmp)
    st.use("demo-1", isolated=True)
    c = Case.find(tmp, "demo-1")
    t0 = make_prompt(c, st.open("demo-1"), "demo-1", "Tomas", 0, [])
    ok("a prompt has its blanks filled in", not re.search(r"\{(AUTHOR|RECORD|KNOWN)\}", t0) and "**demo-1**" in t0 and "- none" in t0)
    call(st, "register", {"record": "demo-1", "author": "Tomas", "object": "lake_varn", "content": "holds_char"})
    ok("a prompt cannot name an author who has written nothing", bool(raises(ValueError, lambda: make_prompt(c, st.open("demo-1"), "demo-1", "Rut", 1, ["Ilse"]))))
    t1 = make_prompt(c, st.open("demo-1"), "demo-1", "Rut", 1, ["Tomas"])
    eid = st.open("demo-1").eid(0)
    ok("known entries are named as the record names them", f"entry {eid}, Tomas, register lake_varn⟨holds_char⟩" in t1)
    call(st, "attend", {"record": "demo-1", "author": "Rut", "entry": eid})
    keep_report(c, "Tomas", 0, f"I registered it as {eid}.")
    ok("what was kept is never overwritten", bool(raises(ValueError, lambda: keep_report(c, "Tomas", 0, "other"))))
    st.open("demo-1").isolate(False)
    r = call(st, "report", {"record": "demo-1", "appendices": True})
    ok("the report has the question, the packet, what was known and what was said",
       all(x in r for x in ("What stands?", "fifteen fathoms", "**Entries it was given to read:** Tomas [0].", "I registered it as [0].")), r)

# ----------------------------------------------------- the report on every trial

files = sorted(glob.glob(os.path.join(TRIALS, "records", "*.json")))
digest = lambda: hashlib.sha256(b"".join(open(f, "rb").read() for f in files)).hexdigest()  # noqa: E731
before = digest()
for f in files:
    run = report.load(f, TRIALS)
    t, g, L = report.report(run), diagram.svg(run), diagram.layout(run)
    top = t.split("## Appendix")[0]
    shown = sorted(e for n in L["nodes"] for e in n["es"])
    # a line in the diagram for exactly the order of the record: its closure is each entry's past
    reach = [set() for _ in L["nodes"]]
    for k in sorted(range(len(reach)), key=lambda k: L["nodes"][k]["level"]):
        for i, j in L["edges"]:
            if j == k:
                reach[k] |= reach[i] | {i}
    order = all({e for m in reach[k] | {k} for e in L["nodes"][m]["es"]} - set(n["es"]) == set().union(*(run.R.items[e].down for e in n["es"])) - set(n["es"])
                for k, n in enumerate(L["nodes"]))
    struck = {int(x) for x in re.findall(r"^- \*\*\[(\d+)\]", t, re.M)}
    ok(f"{run.name}: replayed; every entry is in the diagram, in its order; every struck entry is explained; no raw ids",
       shown == list(range(run.n)) and order and struck == set(run.why) and not re.search(r"\be[0-9a-f]{8}\b", top) and g.count("<g ") == len(L["nodes"]))
    bare = report.report(report.Run("x", json.load(open(f, encoding="utf-8"))))
    ok(f"{run.name}: a report without the case says nothing of agents, briefs or a Commission's task", not re.search(r"\bbrief\b|AI agent|was asked", bare))
ok("no trial record was changed", digest() == before and files)

print(f"\n{bad} failed" if bad else "\nall passed")
sys.exit(bool(bad))
