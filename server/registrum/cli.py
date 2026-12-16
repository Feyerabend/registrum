"""The server's tools from the command line, one call per run.

Same dispatch as the MCP server (`tools.call`), for agents that have a shell
but not the server's tools.

    python3 -m registrum.cli --store-dir DIR --record NAME TOOL '{"author": "...", ...}'

`--lift-isolation` and `--show-ids` are for the orchestrator only: they are not tools, and agents
are told not to use them.
"""

from __future__ import annotations

import argparse
import json
import sys

from .server import options, store_of
from .tools import call


def main(argv=None):
    ap = options(argparse.ArgumentParser(prog="registrum call", description="One tool call."))
    ap.add_argument("--record", required=True)
    ap.add_argument("--isolate", action="store_true", help="orchestrator only: make the record, and show each author only their own past")
    ap.add_argument("--lift-isolation", action="store_true", help="orchestrator only: after the run, let the whole record be read")
    ap.add_argument("--show-ids", help="orchestrator only: entry numbers, comma-separated, to print with their ids")
    ap.add_argument("tool", nargs="?")
    ap.add_argument("args", nargs="?", default="{}")
    o = ap.parse_args(argv)
    store = store_of(o)
    try:
        if o.isolate:
            r = store.use(o.record, isolated=True)
        else:
            store.use(o.record)
            if o.show_ids:
                r = "\n".join(f"{n.strip()} {store.svc.eid(int(n))}" for n in o.show_ids.split(","))
            elif o.lift_isolation:
                with store.locked():
                    r = store.svc.isolate(False)
            elif not o.tool:
                ap.error("name a tool")
            else:
                r = call(store, o.tool, json.loads(o.args))
    except Exception as e:  # a tool error is a result
        print(f"{type(e).__name__}: {e}")
        sys.exit(1)
    print(r if isinstance(r, str) else json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
