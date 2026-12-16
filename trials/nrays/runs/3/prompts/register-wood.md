# Brief for every author (phases 0 and 1)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Wood**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record nrays-3 TOOL '{"author": "Wood", ...}'
```

For example `register '{"author": "Wood", "object": "n_rays", "content": "radiation"}'`. Add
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

Always pass `author` as **Wood**.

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

- entry ecb15c640, Blondlot, register n_rays⟨radiation⟩
- entry e90b7ff0a, Blondlot, register n_rays⟨brightens_spark⟩
- entry eaf659c5a, Blondlot, register n_rays⟨brightens_phosphor⟩
- entry ea50ea1ef, Blondlot, register n_rays⟨refracted_by_aluminium⟩
- entry e654ef6e2, Blondlot, undertake n_rays⟨radiation⟩


---

# Packet: Wood, September 1904

*Paraphrased from the sources listed at the end. Your standpoint is Robert W. Wood, professor of
physics at the Johns Hopkins University, on 22 September 1904, when you write to* Nature. *Nothing
after that date is known to you.*

1. **Failures to repeat.** You tried to repeat Blondlot's experiments in your own laboratory and
   saw nothing. Physicists elsewhere, among them Lummer and Rubens in Germany and Kelvin and Crookes
   in Britain, also failed. Many have spent days and weeks in fruitless efforts.

2. **The visit.** You went to Blondlot's laboratory at Nancy and watched his demonstrations for
   three hours or more, in a darkened room.

3. **The prism.** Blondlot showed you the spectrum of N-rays spread by an aluminium prism and
   detected as points of greater brightness on a phosphorescent strip. Without telling him, you
   took the prism out of the apparatus. He went on reporting the same spectrum.

4. **The file.** In another demonstration a large file was said to give off N-rays that brightened
   a screen. You put a piece of wood, which gives off none, in its place. The brightening was still
   reported.

5. **Your conclusion.** You could not report a single observation that seemed to show the rays
   exist, and you are firmly convinced that the few experimenters who obtained positive results
   were in some way deluded: the change in brightness they see is in the observer, not in the
   light.

## Sources

- R. W. Wood, "The N-rays", *Nature* 70, no. 1822 (29 September 1904), 530–531.
- "1904: Robert Wood debunks N-rays", *APS News*, This Month in Physics History (August 2007).

## Entries you know of

- entry ecb15c640, Blondlot, register n_rays⟨radiation⟩
- entry e90b7ff0a, Blondlot, register n_rays⟨brightens_spark⟩
- entry eaf659c5a, Blondlot, register n_rays⟨brightens_phosphor⟩
- entry ea50ea1ef, Blondlot, register n_rays⟨refracted_by_aluminium⟩
- entry e654ef6e2, Blondlot, undertake n_rays⟨radiation⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
