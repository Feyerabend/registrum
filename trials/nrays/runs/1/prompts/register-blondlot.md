# Brief for every author (phases 0 and 1)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Blondlot**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record nrays-1 TOOL '{"author": "Blondlot", ...}'
```

For example `register '{"author": "Blondlot", "object": "n_rays", "content": "radiation"}'`. Add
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

Always pass `author` as **Blondlot**.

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

**Object terms:** `n_rays` (the rays Blondlot reported from Nancy in 1903 and named N-rays).

**Contents:** `radiation` (a radiation, with physical effects that do not depend on who observes
them), `brightens_spark`, `brightens_phosphor`, `refracted_by_aluminium`,
`emitted_by_living_tissue`, `subjective_effect` (a change in brightness that an observer sees and
that no radiation produces).
Contents may be combined with the grammar: `~c`, `(c & d)`, `(c | d)`, `<c>`.

## Entries you know of

- none


---

# Packet: Blondlot, Nancy, early 1904

*Paraphrased from the sources listed at the end. Your standpoint is René Blondlot, professor of
physics at the University of Nancy and corresponding member of the Académie des sciences, early in
1904. Nothing after that date is known to you.*

1. **The discovery.** Studying the polarisation of X-rays from a discharge tube, you found that a
   small electric spark placed in the beam changed in brightness, and that the action was not the
   X-rays' own. You took it to be a new radiation, a new kind of light, and in the spring of 1903
   reported it to the Académie in the *Comptes rendus*. You named the rays N-rays, after Nancy.

2. **Detection.** The rays are just at the limit of what can be seen. At first you detected them by
   the brightening of the small spark when they fell on it. Later you used a screen coated with a
   phosphorescent substance, which glows slightly brighter where the rays fall on it. The
   experiments are done in a darkened room.

3. **Properties.** The rays can be polarised, reflected and refracted. They pass through wood and
   metals but are stopped by water. They are given off by the Sun, by gas burners and by metals,
   but not by wood.

4. **The spectrum.** With a prism of aluminium the rays are spread into a spectrum, which you
   detect as points of slightly greater brightness along a phosphorescent strip.

5. **Your claim.** You hold that the N-rays are a real radiation, on the strength of these
   observations, and you have published them in a series of notes to the Académie.

## Sources

- R. Blondlot, "Sur une nouvelle espèce de lumière", *Comptes rendus de l'Académie des sciences*,
  note of 23 March 1903, and the notes that followed it in 1903 and 1904.
- "1904: Robert Wood debunks N-rays", *APS News*, This Month in Physics History (August 2007).

## Entries you know of

- none


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
