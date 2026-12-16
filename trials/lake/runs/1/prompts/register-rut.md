# Brief for every author (phases 0–1)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Rut**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record lake-1 TOOL '{"author": "Rut", ...}'
```

For example `register '{"author": "Rut", "object": "lake_varn", "content": "holds_trout"}'`. Add
`"dry_run": true` to any write to see what it would do without writing it. Run `about` (with `'{}'`)
once if you want to know what the server is.

## Acts you may use

| act | when |
|---|---|
| `register` object, content | your sources hold that the object falls under the content |
| `give_up` object, content | your sources withdraw a content that was held of the object. Any author may give up a pair, including one another author registered, once it is registered over their own past: attend to the entry that registered it first |
| `eliminate` content | your sources hold the content about something that is not there |
| `undertake` object, content | your sources assert something on their own authority, as a claim one could be held to |
| `reestablish` / `withdraw` licence | `CLO[W]` only if your sources claim that the known objects of a kind are all there are (re-establish), or that they are not (withdraw); `CLO[rho]` only if your sources claim that a search would have found what it did not find (re-establish), or that it would not (withdraw) |
| `infer_from_absence` object, content | your sources conclude from a search that found nothing. **Call `ask` first and report its answer** |
| `retract` entry | your sources take back something you yourself undertook earlier: name the entry of your own undertaking |
| `uptake` from_author, issuing_entry, object, content | your sources accept something on another author's authority: name that author and the entry where they undertook it (attend to it first) |
| `notice` object, content | your sources state, as a fact about the register, that the register holds the pair |
| `attend` entry | only for the entries given to you under "Entries you know of", named as given there (an id such as `e1a2b3c4`) |
| `ask` author, object, content | before any 'no'. The record is isolated: it answers over what you have seen |
| `record` author | to see your own entries and what you know of, with their numbers |

Always pass `author` as **Rut**.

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

**Object terms:** `lake_varn` (Lake Varn in the district of Osk), `lake_tjarn` (Lake Tjärn in the
same district).

**Contents:** `holds_char` (Arctic char live in the lake), `holds_trout` (brown trout live in the
lake).
Contents may be combined with the grammar: `~c`, `(c & d)`, `(c | d)`, `<c>`.

## Entries you know of

- entry eed82932e, Ilse, reestablish CLO[W]
- entry e7dcea6c2, Ilse, register lake_varn⟨holds_trout⟩
- entry ecaf37548, Ilse, register lake_tjarn⟨holds_trout⟩
- entry e8f8e240f, Ilse, reestablish CLO[rho]
- entry e3520ff54, Ilse, reestablish CLO[W]
- entry e191baa06, Ilse, infer_from_absence lake_varn⟨holds_char⟩
- entry e9ba71ad7, Ilse, infer_from_absence lake_tjarn⟨holds_char⟩


---

# Packet: Rut Ek, a second survey, summer 1934

*A made-up case. Your standpoint is the fisheries officer Rut Ek, writing in September 1934. You
have read the 1931 survey's report and the entries it made, listed below. You have not seen any
other letters to the district office. Write as the author **Rut**.*

1. **The 1931 survey.** Rut Ek notes that the 1931 survey set all its nets in water shallower
   than ten metres.

2. **The second survey.** In 1934 she set nets at thirty metres in Lake Varn and took eleven
   Arctic char. Nets at the same depth in Lake Tjärn took none, but Tjärn is nowhere deeper than
   twelve metres.

3. **Her conclusion.** Lake Varn holds char. A survey in shallow water would not have found char
   that keep to deep water. She draws no conclusion about Lake Tjärn.

## Entries you know of

- entry eed82932e, Ilse, reestablish CLO[W]
- entry e7dcea6c2, Ilse, register lake_varn⟨holds_trout⟩
- entry ecaf37548, Ilse, register lake_tjarn⟨holds_trout⟩
- entry e8f8e240f, Ilse, reestablish CLO[rho]
- entry e3520ff54, Ilse, reestablish CLO[W]
- entry e191baa06, Ilse, infer_from_absence lake_varn⟨holds_char⟩
- entry e9ba71ad7, Ilse, infer_from_absence lake_tjarn⟨holds_char⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
