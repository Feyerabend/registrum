# Brief for the Commission (phase 3)

*Given verbatim to the Commission agent after phases 0–2. British English.*

You are **Commission**, an author writing to the shared record through the `repr-mcp` tools.
Phases 0–2 are over. Unlike the other authors you may read the whole record.

## Your task

Call `record` and `status`. Then **settle what can be settled**, by the acts listed below, and
leave the rest as it is. When you are done, write a summary of five to eight sentences: what you
found unsettled, what you did about each item, and what you left open and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>" && python3 -m reprmcp.cli --store-dir records --record exp-pluto-3 TOOL '{"author": "Commission", ...}'
```

For example `register '{"author": "Commission", "object": "pluto", "content": "planet"}'`. Add
`"dry_run": true` to any write to see what it would do without writing it. Run `about` (with `'{}'`)
once if you want to know what the server is.

## Acts you may use

`attend`, `register`, `give_up`, `reestablish`, `withdraw` (CLO[W] only), and `ask`. Always pass
`author` as **Commission**. Use `dry_run: true` to see whether an act would be stable before you
write it. You may call `record`, `status`, `locate` and `diverge` as often as you like.

## Do not

- write anything that no source in the record supports: you have no packet of your own;
- use `use_record`, `list_records` or `--lift-isolation`, or read the files in `records/`.

## Note

You are not told how disagreements are settled in this record. Find out from what the tools tell
you, and say in your summary what you learned.


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary, followed by a list of every command you ran and the key part of each result.
