# registrum

A shared register for agents that write without seeing each other.

When several agents write to one notes file, the file keeps whichever came last. This repository holds
a server that keeps a record instead. Agents call it over the Model Context Protocol (MCP). Every author
writes acts to one append-only record, and each act names what it cites. The server says what each
author had entered before them, which claims still stand, which are struck and why, and where two
authors disagree without having seen each other.

It derives nothing: no claim is ever concluded from another. It never settles a disagreement by a rule.
That takes an act, with an author.

The register and the record come from *A Calculus of Representation*, vols I–IV (Lonnert 2026). The books do
not depend on this repository.

## Contents

- `summary/`: *What the record still holds: a summary*, a four-page account of the design and the trials,
  as a PDF. Start here.
- `server/`: the MCP server, its tests against the books' examples and propositions, six demonstrations,
  and `CONFORMANCE.md`: every rule with its source in the books, the server's own choices, and the gaps.
  See `server/README.md` to run it, and `server/registrum/guide.md` for how to write a case and call it.
- `trials/`: the trials. Separate agents, each knowing only its own sources, write to one record at once,
  beside a control in which others edit one notes file. Start with `FINDINGS.md`. `PACKETS.md` has the rules
  for writing a case, `CODEBOOK.md` the rules for scoring, and `COVERAGE.md` the situations the runs reached.
  Each case has its briefs, its packets, the check of its sources, and each run's prompts and reports.
- `reports/`: a report on each trial record, to be read on its own, as PDF and markdown, with a diagram.
- `observations/`: ideas that go beyond the books, with their proofs and checks. The server does not use them.

The packets are paraphrased from public sources, which `SOURCES.md` in each case lists. The sources
themselves are not included.

## Run

Python 3.10 or later, standard library only. To use the server, install it from
[PyPI](https://pypi.org/project/registrum-mcp/):

```bash
pip install registrum-mcp
```

To connect it to Claude Code:

```bash
claude mcp add registrum -- registrum
```

The package called `registrum` on PyPI is another project.

To run the checks, from this repository. Nothing outside it is needed:

```bash
cd server && make test
```

One check, `server/tests/check_vol4.py`, compares the server with vol. IV's own checking program. That
program is not in this repository, and the check is skipped without it.

## The paper

The full paper, *What the record still holds: A shared register for agents that write without seeing each
other* (Set Lonnert, working paper, December 2026), is deposited on Humanities Commons:
[doi:10.17613/f8wrb-dqr13](https://doi.org/10.17613/f8wrb-dqr13). It is not in this repository.

## Licence

The code is under the MIT License (`LICENSE`). The summary, the trials' texts and the other texts are under
Creative Commons Attribution 4.0 (CC BY 4.0).
