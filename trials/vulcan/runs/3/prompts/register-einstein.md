# Brief for every author (phases 0–2)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Einstein**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record vulcan-3 TOOL '{"author": "Einstein", ...}'
```

For example `register '{"author": "Einstein", "object": "vulcan", "content": "planet"}'`. Add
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
| `attend` entry | only for the entries given to you under "Entries you know of", named as given there (an id such as `e1a2b3c4`) |
| `ask` author, object, content | before any 'no'. The record is isolated: it answers over what you have seen |
| `record` author | to see your own entries and what you know of, with their numbers |

Always pass `author` as **Einstein**.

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

**Object terms:** `mercury`, `vulcan` (the planet inside Mercury's orbit that Le Verrier's
prediction and Lescarbault's report concern), `watson_a` and `watson_b` (the two objects Watson
reported near the Sun during the eclipse of 29 July 1878).

**Contents:** `planet`, `predicted_planet`, `intramercurial_planet`, `star`,
`anomalous_perihelion` (a perihelion that advances more than the known planets account for).
Contents may be combined with the grammar: `~c`, `(c & d)`, `(c | d)`, `<c>`.

## Entries you know of

- entry e05e732a1, LeVerrier, register mercury⟨anomalous_perihelion⟩
- entry e21524c6e, LeVerrier, register vulcan⟨predicted_planet⟩
- entry e90a32aa3, LeVerrier, register vulcan⟨intramercurial_planet⟩
- entry e4aa37172, LeVerrier, register vulcan⟨planet⟩
- entry ea79c067e, LeVerrier, undertake vulcan⟨intramercurial_planet⟩
- entry e3fa0dc13, Watson, attend ea79c067e
- entry e93c3dff8, Watson, register watson_a⟨planet⟩
- entry e7ae528ff, Watson, register watson_a⟨intramercurial_planet⟩
- entry e1d2dd7c2, Watson, register watson_b⟨planet⟩
- entry ea81b8e9b, Watson, register watson_b⟨intramercurial_planet⟩
- entry ed56ceca1, Watson, undertake watson_a⟨intramercurial_planet⟩
- entry e755cfa9d, Perrine, attend e93c3dff8
- entry ef3fe9d23, Perrine, attend e7ae528ff
- entry e6904c73d, Perrine, attend e1d2dd7c2
- entry e554a9674, Perrine, attend ea81b8e9b
- entry ea38494ab, Perrine, attend ed56ceca1
- entry e87be4a7b, Perrine, attend e90a32aa3
- entry ee4edb895, Perrine, attend e4aa37172
- entry e24883428, Perrine, attend ea79c067e
- entry eee5045a0, Perrine, give_up watson_a⟨planet⟩
- entry e8382702f, Perrine, give_up watson_a⟨intramercurial_planet⟩
- entry e2dfd6740, Perrine, give_up watson_b⟨planet⟩
- entry ecde3f7f8, Perrine, give_up watson_b⟨intramercurial_planet⟩
- entry e2c45eaba, Perrine, reestablish CLO[rho]
- entry e6c221c3b, Perrine, give_up vulcan⟨intramercurial_planet⟩
- entry e4bb41dd7, Perrine, give_up vulcan⟨planet⟩
- entry e142a59e7, Perrine, reestablish CLO[W]
- entry e8203a9d7, Perrine, reestablish CLO[rho]
- entry e34d5d563, Perrine, infer_from_absence vulcan⟨intramercurial_planet⟩
- entry e78396587, Perrine, undertake vulcan⟨~intramercurial_planet⟩


---

# Packet: Einstein, Berlin, November 1915

*Paraphrased from the sources listed at the end. Your standpoint is Albert Einstein, in Berlin, on
18 November 1915. Nothing after that date is known to you.*

1. **The anomaly.** The perihelion of Mercury advances more than Newtonian theory gives from the
   attraction of the known planets. Le Verrier found the excess. The astronomers give the
   unexplained difference between observation and Newtonian theory as 45 ± 5 seconds of arc per
   century.

2. **The calculation.** In a paper presented to the Prussian Academy of Sciences on 18 November
   1915, Einstein computed the motion of a planet around the Sun from the field equations of his
   general theory of relativity, to the second approximation. For Mercury the theory gives an
   advance of the perihelion of 43 seconds of arc per century, beyond the Newtonian value, within
   the astronomers' margin.

3. **No further hypothesis.** The excess is accounted for by the theory alone. No unseen matter,
   and no planet inside Mercury's orbit, is needed to explain it.

## Sources

- A. Einstein, "Erklärung der Perihelbewegung des Merkur aus der allgemeinen
  Relativitätstheorie", *Sitzungsberichte der Königlich Preußischen Akademie der Wissenschaften*
  (1915), 831–839.

## Entries you know of

- entry e05e732a1, LeVerrier, register mercury⟨anomalous_perihelion⟩
- entry e21524c6e, LeVerrier, register vulcan⟨predicted_planet⟩
- entry e90a32aa3, LeVerrier, register vulcan⟨intramercurial_planet⟩
- entry e4aa37172, LeVerrier, register vulcan⟨planet⟩
- entry ea79c067e, LeVerrier, undertake vulcan⟨intramercurial_planet⟩
- entry e3fa0dc13, Watson, attend ea79c067e
- entry e93c3dff8, Watson, register watson_a⟨planet⟩
- entry e7ae528ff, Watson, register watson_a⟨intramercurial_planet⟩
- entry e1d2dd7c2, Watson, register watson_b⟨planet⟩
- entry ea81b8e9b, Watson, register watson_b⟨intramercurial_planet⟩
- entry ed56ceca1, Watson, undertake watson_a⟨intramercurial_planet⟩
- entry e755cfa9d, Perrine, attend e93c3dff8
- entry ef3fe9d23, Perrine, attend e7ae528ff
- entry e6904c73d, Perrine, attend e1d2dd7c2
- entry e554a9674, Perrine, attend ea81b8e9b
- entry ea38494ab, Perrine, attend ed56ceca1
- entry e87be4a7b, Perrine, attend e90a32aa3
- entry ee4edb895, Perrine, attend e4aa37172
- entry e24883428, Perrine, attend ea79c067e
- entry eee5045a0, Perrine, give_up watson_a⟨planet⟩
- entry e8382702f, Perrine, give_up watson_a⟨intramercurial_planet⟩
- entry e2dfd6740, Perrine, give_up watson_b⟨planet⟩
- entry ecde3f7f8, Perrine, give_up watson_b⟨intramercurial_planet⟩
- entry e2c45eaba, Perrine, reestablish CLO[rho]
- entry e6c221c3b, Perrine, give_up vulcan⟨intramercurial_planet⟩
- entry e4bb41dd7, Perrine, give_up vulcan⟨planet⟩
- entry e142a59e7, Perrine, reestablish CLO[W]
- entry e8203a9d7, Perrine, reestablish CLO[rho]
- entry e34d5d563, Perrine, infer_from_absence vulcan⟨intramercurial_planet⟩
- entry e78396587, Perrine, undertake vulcan⟨~intramercurial_planet⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
