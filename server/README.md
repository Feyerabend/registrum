# The server

| file | what it is |
|---|---|
| `registrum/core.py` | the record: causal order, (L), settled, stable, attack, effective record |
| `registrum/content.py` | contents through vol. I's grammar (orc's transcription), nothing added |
| `registrum/service.py` | the operations, and persistence to one JSON file per record |
| `registrum/store.py` | named records in a folder, under a lock: several programs may use them at once |
| `registrum/tools.py` | the 24 tools, the checking of arguments, and the one function that calls them |
| `registrum/server.py` | MCP over stdio, standard library only: protocol 2026-07-28 and the older ones |
| `registrum/cli.py`, `registrum/__main__.py` | the same tools from the shell, and the command `registrum` |
| `registrum/report.py`, `diagram.py`, `tex.py` | the report on a record: markdown, Hasse diagram as SVG, PDF through LaTeX |
| `registrum/case.py`, `template/` | the files of a case: make, check, prompt, keep |
| `registrum/web.py`, `web_page/` | a page for a person, on this machine only |
| `registrum/card.md` | the acts on one page, served as `registrum://card` |
| `registrum/guide.md` | **the guide**: how to write packets and run a case, and how to call the server. Served as `registrum://guide` |
| `registrum/orc/` | the books' engine, copied unchanged from vol. III, with its checksums |
| `tests/test_book.py` | the books' witnesses and propositions, run against the server |
| `tests/test_server.py` | the protocol, the store, isolation, the page, a case, and the report on every trial record |
| `demos/DEMO.md` | a manuscript for six demonstrations; every claim checked by `demos/scenarios.py` |
| `demos/hasse.py` | draws records as Hasse diagrams (`--records DIR` for a store's records) |
| `CONFORMANCE.md` | every rule with its source in the books, the server's own choices, the gaps |
| `PYPI.md` | the text shown with the package on PyPI |
| `data/` | the default store: named records, one JSON file each |

## Run

From this folder. All checks:

```bash
make test
```

The web page, on a copy of the trials' records:

```bash
make page
```

The report on every trial record, into `../reports` (the PDF needs tectonic, lualatex or xelatex):

```bash
make reports
```

The server itself, which a client starts:

```bash
python3 -m registrum --store-dir data
```

One call from the shell:

```bash
python3 -m registrum call --store-dir data --record NAME TOOL '{"author": "...", ...}'
```

To connect it to Claude Code, from this folder:

```bash
claude mcp add registrum -e "PYTHONPATH=$PWD" -- python3 -m registrum --store-dir "$PWD/data"
```

For other clients, copy `.mcp.json.example` and put in the paths.

The server is also on PyPI, as [registrum-mcp](https://pypi.org/project/registrum-mcp/), and can be used
without this folder:

```bash
pip install registrum-mcp
```

The command is then `registrum`, and the records are kept in `~/.registrum/data`. The package called
`registrum` on PyPI is another project. The server is in the MCP Registry as `io.github.Feyerabend/registrum`,
from `server.json`.

## Before using it with an agent

Read `CONFORMANCE.md` §6. In short: the first registration of any object kills the closed world, so
'no' is unavailable until someone re-establishes CLO[W]; a 'no' is struck if an unseen concurrent
entry attacks it; and nothing settles a disagreement except an act above the side it overrules.

## Licence

MIT, see `LICENSE`.
