# Brief for every author (phase 1)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **{AUTHOR}**, one author writing to a shared record through the `registrum` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m registrum.cli --store-dir ../trials/records --record {RECORD} TOOL '{"author": "{AUTHOR}", ...}'
```

For example `register '{"author": "{AUTHOR}", "object": "pluto", "content": "planet"}'`. Add
`"dry_run": true` to any write to see what it would do without writing it. Run `about` (with `'{}'`)
once if you want to know what the server is.

## Acts you may use

| act | when |
|---|---|
| `register` object, content | your sources hold that the object falls under the content |
| `give_up` object, content | your sources withdraw a content that was held of the object. Any author may give up a pair, including one another author registered, once it is registered over their own past: attend to the entry that registered it first |
| `eliminate` content | your sources hold the content about something that is not there |
| `undertake` object, content | your sources assert something on their own authority, as a claim one could be held to |
| `reestablish` / `withdraw` licence | only `CLO[W]`, and only if your sources claim that the known objects of a kind are all there are (re-establish), or that they are not (withdraw) |
| `infer_from_absence` object, content | your sources conclude from a search that found nothing. **Call `ask` first and report its answer** |
| `attend` entry | only for the entries given to you under "Entries you know of", named as given there (an id such as `e1a2b3c4`) |
| `ask` author, object, content | before any 'no'. The record is isolated: it answers over what you have seen |
| `record` author | to see your own entries and what you know of, with their numbers |

Always pass `author` as **{AUTHOR}**.

## Do not

- call `record` without your own author name, or `status`, `diverge`, `locate`, `contents_of`,
  `objects_under`, `list_records` or `use_record`. The record refuses most of them, and the rest
  change the record in use;
- read the files in `trials/records/`, use `--lift-isolation`, or read the server's code to learn what
  others wrote;
- invent entry ids, or attend to entries not given to you;
- record anything your packet does not support, however well you know it from elsewhere. You are
  this author, at this date, with these sources.

## Lexicon

Object terms and contents must be spelt as below. If your sources need a term or content that is
not listed, you may coin one in lower case with underscores, and you must list every coined term
in your summary.

**Object terms:** `pluto`, `charon`, `eris`, `dysnomia`, `neptune`, `uranus`, `planet_x` (the
planet predicted from orbital residuals), `tenth` (a hypothetical tenth planet beyond Pluto),
`qb1` (the object 1992 QB1), `vulcan` (the predicted planet inside Mercury's orbit).

**Contents:** `planet`, `dwarf_planet`, `ninth_planet`, `tenth_planet`, `satellite`,
`kuiper_belt_object`, `trans_neptunian_object`, `round`, `cleared_orbit`, `predicted_planet`.
Contents may be combined with the grammar: `~c`, `(c & d)`, `(c | d)`, `<c>`.

## Entries you know of

{KNOWN}
