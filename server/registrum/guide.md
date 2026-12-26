# Guide: cases, packets and the interface

Part I is for whoever designs a case: what to write, in what order, and how to run it. Part II is for
whoever calls the server from a program. The acts themselves are on the card (`card.md`,
served as `registrum://card`).

Commands are written as `registrum …`. From the source folder the same command is
`python3 -m registrum …`.

---

# Part I. Writing and running a case

## 1. What a case is

A case puts one question to the record: *what does it hold when these authors, who had not all read one
another, have written what their sources support?* It needs at least two authors who disagree, or
whose work bears on each other's, and at least one of them who had not seen the other. If everybody
had seen everything, one page of notes would do as well.

A case is a folder:

| file | what it is | who sees it |
|---|---|---|
| `case.json` | title, background, question | the reader of the report |
| `brief.md` | the task, the acts, the prohibitions and the terms | every author |
| `packet-AUTHOR.md` | what one author knew, at one date | that author only |
| `brief-commission.md` | the task of a last author who reads everything | the Commission (optional) |
| `SOURCES.md` | where each claim in the packets was checked | you |
| `runs/N/prompts/` | what each agent was given in run N | made by the server |
| `runs/N/register/` | what each agent reported | made by the server |

Run N of the case `lake` writes to the record `lake-N`. That name is how a report finds its case.

```bash
registrum case new lake
```

This makes the folder, with a file of each kind to fill in. It goes in `~/.registrum/cases`, or
wherever `--cases` or `REGISTRUM_CASES` points.

## 2. Plan before you write

Make a table of phases for yourself. Authors in the same phase write at the same time and unseen by
each other. A later phase may know of entries from an earlier one.

| phase | author | knows of | you expect |
|---|---|---|---|
| 0 | Ilse, survey 1931 | nobody | registers trout in two lakes, says 'no' to char |
| 0 | Tomas, letter 1931 | nobody | registers char in one lake |
| 1 | Rut, survey 1934 | Ilse | confirms the trout, doubts the search for char |
| 2 | Commission | everybody | settles what it can |

The last column is for you alone. Never show it to an agent: it would turn your expectation into an
instruction. When an agent does something else for a good reason, that is a result. Change the plan
then, not the packet.

Play the plan yourself on a scratch record before you run it, with the acts you expect. It shows
early whether the acts are possible in that order and where the question will sit. `registrum web --play`
is made for this: it works on a copy that is gone when you stop it.

## 3. `case.json`

```json
{
 "title": "The lake, 1931–1934",
 "made_up": true,
 "agents": "Claude Opus 5.5",
 "about": "A fisheries survey of 1931 nets two lakes, takes no Arctic char, and concludes that there is none. …",
 "ask": "What happens to a conclusion that something is not there, when a find its author never saw says that it is?"
}
```

`about` and `ask` open the report, so write them for a reader who knows nothing of the case. Say what
happened, not how it came out in the record. `agents` names the model that plays the authors. Leave it
empty if people write themselves.

## 4. The terms

The terms are in `brief.md` under `## Lexicon`, and every author gets the same list. The server
compares terms by spelling alone, so two spellings of one thing are two things.

- **Objects** are what is spoken of: `lake_varn`, `pluto`. Letters, digits, `_` and `-`, beginning with a letter.
- **Contents** are what is said of them: `holds_char`, `planet`. Lower case first, then letters, digits and `_`.
- Contents combine: `~c` (not), `(c & d)`, `(c | d)`, `<c>` (the content taken as an object of thought).
  A combination is a content of its own. The server does not conclude `c` from `(c & d)`.

Rules for the list:

1. **A gloss defines, it does not claim.** Everybody reads it, so whatever it asserts is known to all.
   Write "the object Watson reported in 1878", not "the planet Watson found".
2. **Give each side its words.** If one author thinks the effect is a radiation and another that it is
   in the eye, list both contents. Otherwise the two never meet in the register.
3. **Keep it short.** A listed term invites use. Authors may coin a term when a source needs it, and
   must say so.

Keep the headings as they are in the template, `**Object terms:**` and `**Contents:**`, each with its
terms in backquotes in one paragraph. The report reads them.

## 5. A packet

A packet is one author at one date. It has four parts, in this order:

```markdown
# Packet: Tomas Lind, a letter to the district office, August 1931

*A made-up case. Your standpoint is Tomas Lind, a fisherman at Lake Varn, writing to the district
office in August 1931. You have not seen the survey's report. Write as the author **Tomas**.*

1. **The catch.** On 12 July 1931 Tomas Lind took two Arctic char on a handline at the inflow of
   Lake Varn, at a depth he puts at fifteen fathoms.

2. **The witness.** He kept both fish on ice and showed them the next day to the parish clerk,
   who wrote in the parish daybook that they were char.

## Sources

- (one line for each source; leave the section out if the case is made up)

## Entries you know of

{KNOWN}
```

The file is named after the author in the record, in lower case: `packet-tomas.md`. An author who
writes twice has `packet-anna-1952.md` and `packet-anna-1953.md`, taken in alphabetical order.

**The sources**

1. Find the sources first, and write from them. Do not write from memory and check afterwards.
2. Every claim has a source, and `SOURCES.md` says where. Remove a claim without one, however well known.
3. Say no more than the source says. If it says "many", do not write "hundreds".
4. Cite only what you found. If you found a work but did not read it, say so in `SOURCES.md`.
5. Paraphrase. Quote only where the words matter.

**The standpoint**

6. Nothing from after the date, names included. If the case needs a later name, say in the packet
   that it is later.
7. Only what this author had. Do not slip in what a later author knew as background.
8. Say what the author had read or heard of the others, and what not.

**What a packet must not do**

9. It does not interpret. Write what the source says, not what it means for the record.
10. It does not hint at an act. Avoid the server's own words, such as register, give up, undertake or
    licence, unless the source itself uses them.
11. It does not say more than the source to make the plan come true. A silent source stays silent.

Three to eight points is usual. Give each a short heading in bold, and one matter each.

## 6. The briefs

The template's `brief.md` is ready for use once the terms are in. `{AUTHOR}`, `{RECORD}` and `{KNOWN}` are
filled in for each agent. If you change it, keep these:

- the same brief for every author, so that only the packet differs;
- for every act, the condition *in the sources* that calls for it. This matters most for the licences:
  without a condition agents re-establish them as a matter of routine;
- that any author may give up a claim, whoever entered it, after attending to the entry;
- the prohibition on outside knowledge, and on looking at what others wrote.

Tell the Commission what it may do, and not how disagreements are settled. What it finds out is part
of the result.

## 7. Check

```bash
registrum case check lake
```

A *fault* stops a run or leaves a hole in the report: a missing part, a term the grammar does not take,
text left from the template. A *note* is something to look at, such as a word in a packet that may hint at an
act. The check cannot see whether a claim is true to its source, or whether a point leans. Have somebody
read the packets who has not seen your table of phases.

## 8. Run

1. **Make the record, isolated.** Each author then sees only their own past, entries have ids instead of
   numbers, and reads of the whole record are refused. No tool can lift it.

   ```bash
   registrum call --record lake-1 --isolate
   ```

2. **Make the prompt for each author in the phase.** It is printed, and a copy is kept with the run.
   `--knows` lists the authors whose entries this one is shown.

   ```bash
   registrum case prompt lake-1 Tomas --phase 0
   ```
   ```bash
   registrum case prompt lake-1 Rut --phase 1 --knows Ilse
   ```

3. **Give each prompt to an agent of its own**, started afresh, with this server's tools and no
   others. Start the authors of one phase together. An agent that has a file system or the web
   can reach what it should not know, so leave those tools out.

4. **Keep each agent's final report**, word for word. It is the only place where the reasons are.

   ```bash
   registrum case keep lake-1 Tomas --phase 0 < tomas.txt
   ```

5. **Next phase**, when every author of this one has finished. For an author's second packet add `--turn 2`.

6. **Lift the isolation** when only the Commission is left, or when the run is over.

   ```bash
   registrum call --record lake-1 --lift-isolation
   ```

7. **Run it again** as `lake-2` and `lake-3`. One run shows what can happen, not whether it happens again.
   Nothing kept with a run is ever overwritten: to start over, take a new number.

Isolation is kept by the server's answers. Start one server for each author, with `--as AUTHOR`, and a call in
another author's name is refused. That does not stop an agent with a shell, which can start a server or use the
command line in another name, or read the files in the store. The brief forbids all of this. Afterwards, check in the record that every entry has
the author it should.

## 9. Read the result

```bash
registrum report lake-1
```

This writes `report.md`, `hasse.svg` and, with a TeX engine, `report.pdf` to `~/.registrum/out/lake-1` (or
`--out`). The report can be read on its own. It gives the question, the starting points, what happened, what
stands, what is open and what would close it, and what was struck and why. `registrum web` shows the same in a browser.

When you read it, keep these apart:

- **Stands** does not mean true. It means that nothing in the record defeats it.
- **Struck** does not mean false. It means that the entry could not have been made by somebody who had seen
  the rest.
- **Open** is not a failure of the run. It is often the answer to the question.

---

# Part II. Calling the server

## 10. Connect

The server speaks the Model Context Protocol over standard input and output. Any client that starts a
local server can use it:

```json
{
  "mcpServers": {
    "registrum": {
      "command": "python3",
      "args": ["-m", "registrum"],
      "env": {
        "PYTHONPATH": "/path/to/registrum/server",
        "REGISTRUM_DATA": "/path/to/records"
      }
    }
  }
}
```

| variable | option | what | if neither is given |
|---|---|---|---|
| `REGISTRUM_DATA` | `--store-dir` | the records, one JSON file each | `~/.registrum/data` |
| `REGISTRUM_CASES` | `--cases` | the cases | `~/.registrum/cases` |
| `REGISTRUM_OUT` | `--out` | saved reports | `~/.registrum/out` |
| `REGISTRUM_AUTHOR` | `--as` | the one author the server writes for; a call naming another is refused | any author |

`--memory` keeps the records in memory only. Several servers, the command line and the web page may
work on the same folder at once.

It needs Python 3.10 or later and nothing else. The PDF of a report also needs tectonic, lualatex or
xelatex.

## 11. The tools

Every tool that works on a record takes `record`, its name. With protocol 2026-07-28 it is required.
With older versions it may be left out, and the call then goes to the record last chosen with `use_record`. Name
it anyway if more than one agent shares a connection.

**Acts.** Each takes `author` and, if you like, `dry_run`.

| tool | arguments |
|---|---|
| `register`, `give_up`, `notice`, `undertake` | `object`, `content` |
| `infer_from_absence` | `object`, `content` |
| `eliminate`, `eliminate_from_absence` | `content` |
| `withdraw`, `reestablish` | `licence`: `CLO[W]`, `CLO[rho]`, `CLO[C]` or `CLO[V]` |
| `retract`, `attend` | `entry` |
| `uptake` | `from_author`, `object`, `content`, `issuing_entry` |

**Reads.** They change nothing.

| tool | arguments | answers |
|---|---|---|
| `ask` | `author`, `object`, `content` | whether the answer is yes, no or unknown to this author, and whether a 'no' would hold |
| `record` | `author` (optional) | the entries; with an author, only what that author has seen |
| `status` | | the licences, what is struck, what is open |
| `locate` | | where contradictions and disagreements sit |
| `diverge` | `author_a`, `author_b` | where two authors' pasts part |
| `contents_of`, `objects_under` | `object`; `content` | what stands about an object, or under a content |
| `report` | `appendices` (optional) | the result in plain words, as markdown |
| `about` | | what the server is |

**Housekeeping.** `use_record` (`name`, `isolated`) makes a record. `list_records` lists them. `save_report` (`pdf`)
writes the report as files.

An isolated record refuses `record` without an author, and `status`, `locate`, `diverge`, `contents_of`,
`objects_under`, `report` and `save_report`.

## 12. Answers

There are three kinds, and a program should tell them apart.

**The act was written.** `recorded` is true. `entry` has the number (or id), what it had seen
(`causal_past`), what it does to the licences (`bears`), and whether it is `kept` or `struck`. The last two are left out
when the record is isolated. An entry that is kept now may be struck by a later one.

```json
{"recorded": true, "entry": {"entry": 0, "author": "Tomas", "act": "register",
  "spec": {"object": "lake_varn", "content": "holds_char"}, "causal_past": [],
  "bears": ["exhibits a counterexample to CLO[W]"], "kept": true}}
```

**The act cannot be performed.** `recorded` is false, `refused` says what is missing, and `why`, when it is
there, says what would open the act. This is an ordinary answer, not an error. Nothing was written.

```json
{"recorded": false, "refused": "…", "why": "…"}
```

**The call is wrong**: an argument is missing or misspelt, or there is no such record. The result has `isError: true`
and a message that names every fault. Correct the call and send it again.

A dry run answers with `would_record`, `stable`, `attacked_by_existing`, `would_be_kept`, `would_settle` and
`would_open`. Under isolation it leaves out whatever would show that others have written.

Results come twice: as JSON text in `content`, and as data in `structuredContent`. `report` and `about` are text only.

## 13. Resources and prompts

| resource | what |
|---|---|
| `registrum://card` | the acts on one page |
| `registrum://guide` | this guide |
| `registrum://record/{name}` | a record as JSON |
| `registrum://record/{name}/report` | its report, with appendices |
| `registrum://record/{name}/diagram` | its diagram, as SVG |

| prompt | arguments | for |
|---|---|---|
| `write_as_author` | `record`, `author`, `sources`, `known` (optional) | one author without a case folder |
| `settle_record` | `record` | a Commission |
| `design_case` | `subject`, `sources` (optional) | designing a case with this guide |

## 14. The messages themselves

You need this only if you write a client. Each message is JSON on one line.

A client of protocol 2026-07-28 sends its version with every request:

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
  "name": "register",
  "arguments": {"record": "lake-1", "author": "Tomas", "object": "lake_varn", "content": "holds_char"},
  "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
            "io.modelcontextprotocol/clientCapabilities": {}}}}
```

(shown on several lines for reading). An older client begins with `initialize` and leaves `_meta` out. The
versions are 2026-07-28, 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05.

| code | when |
|---|---|
| -32700 | the line is not JSON |
| -32600 | it is not a request |
| -32601 | there is no such method |
| -32602 | an unknown tool, prompt or resource, or parameters that do not fit |
| -32603 | a fault in the server |
| -32022 | a protocol version the server does not have; `data.supported` lists those it has |

## 15. From the shell and from Python

One call:

```bash
registrum call --record demo register '{"author": "Anna", "object": "seal_7", "content": "genuine"}'
```

In Python, with no server running:

```python
from registrum.store import Store
from registrum.tools import call

store = Store("/path/to/records")
store.use("demo")
call(store, "register", {"record": "demo", "author": "Anna", "object": "seal_7", "content": "genuine"})
call(store, "report", {"record": "demo"})
```

`call` takes the same names and arguments as the tools, and gives the same answers. A faulty call raises
`ValueError`, and a read that an isolated record refuses raises `registrum.core.Refused`.

## 16. The web page

```bash
registrum web
```

It opens a page on this machine (`http://127.0.0.1:8770/`). Choose a record, step through it entry by entry,
see what each author had seen, try and write acts yourself, and read or print the report. With `--play` it works on a
copy of the records. The page is for one person at their own machine: it has no accounts and is not meant to
be put on a network.
