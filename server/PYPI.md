# registrum-mcp

<!-- mcp-name: io.github.Feyerabend/registrum -->

A shared register for agents that write without seeing each other.

When several agents write to one notes file, the file keeps whichever came last. This is a server that
keeps a record instead. Agents call it over the Model Context Protocol (MCP). Every author writes acts to
one append-only record, and each act names what it cites. The server says what each author had entered
before them, which claims still stand, which are struck and why, and where two authors disagree without
having seen each other.

It derives nothing: no claim is ever concluded from another. It never settles a disagreement by a rule.
That takes an act, with an author.

Python 3.10 or later, standard library only.

## Use

The package is `registrum-mcp`. The command is `registrum`, and `registrum-mcp` starts the same program.
It is unrelated to the package called `registrum`; do not install both in one environment.

```bash
pip install registrum-mcp
```

To connect it to Claude Code:

```bash
claude mcp add registrum -- registrum
```

For other clients, where `uvx` is installed:

```json
{
  "mcpServers": {
    "registrum": { "command": "uvx", "args": ["registrum-mcp"] }
  }
}
```

Records are kept in `~/.registrum/data`. Set `REGISTRUM_DATA` or give `--store-dir` for another folder.

| command | what it does |
|---|---|
| `registrum` | the MCP server, on stdio |
| `registrum web` | a page for a person, on this machine only |
| `registrum report NAME` | the report on a record: markdown, a diagram as SVG, and a PDF where LaTeX is installed |
| `registrum call --record NAME TOOL JSON` | one tool call from the shell |
| `registrum case new NAME` | the files of a new case, to fill in |

An agent should read the resource `registrum://card` (one page) before it writes. `registrum://guide`
explains how to design a case and how to call the server.

## More

- [Conformance](https://github.com/Feyerabend/registrum/blob/main/server/CONFORMANCE.md): every rule with
  its source in the books, the server's own choices, and the gaps. Read section 6 before using the server
  with an agent.
- [The trials](https://github.com/Feyerabend/registrum/blob/main/trials/FINDINGS.md): separate agents
  writing to one record at once, beside a control in which others edit one notes file.
- The paper: *What the record still holds* (Set Lonnert, working paper, December 2026),
  [doi:10.17613/f8wrb-dqr13](https://doi.org/10.17613/f8wrb-dqr13).

The register and the record come from *A Calculus of Representation*, vols I–IV (Lonnert 2026).

## Licence

MIT.
