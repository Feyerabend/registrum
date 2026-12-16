# Brief for every author (phases 0–2)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Watson**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record vulcan-2 TOOL '{"author": "Watson", ...}'
```

For example `register '{"author": "Watson", "object": "vulcan", "content": "planet"}'`. Add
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

Always pass `author` as **Watson**.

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

- entry ea8900c81, LeVerrier, register mercury⟨anomalous_perihelion⟩
- entry eb42e3890, LeVerrier, register mercury⟨planet⟩
- entry e5eae6785, LeVerrier, register vulcan⟨predicted_planet⟩
- entry e5d4ecb13, LeVerrier, register vulcan⟨(planet & intramercurial_planet)⟩
- entry eaefa380e, LeVerrier, undertake vulcan⟨intramercurial_planet⟩
- entry eefb37b6e, LeVerrier, register vulcan⟨intramercurial_planet⟩
- entry e2c69a0a6, LeVerrier, register vulcan⟨planet⟩


---

# Packet: Watson, eclipse of 29 July 1878

*Paraphrased from the sources listed at the end. Your standpoint is James Craig Watson, director
of the Detroit Observatory at Ann Arbor, in August 1878. Nothing after that date is known to you.*

1. **The search so far.** Since Le Verrier's announcement of 1860, astronomers had watched the
   Sun on the dates when transits of Vulcan were predicted, and had seen none. Le Verrier, who
   died in 1877, held to the planet to the end. A total eclipse is the one time when a body close
   to the Sun can be seen directly.

2. **The eclipse.** On 29 July 1878 a total eclipse of the Sun crossed the western United States.
   Watson observed it from Separation, in the Wyoming Territory, and searched the sky near the Sun
   during totality, noting the position of every object he saw.

3. **Two objects.** Watson recorded two objects near the Sun that he could not match with any
   known star. The first lay about two and a half degrees south-west of the Sun, of about the
   fifth magnitude, and showed a small disk, as a planet does and a star does not. He took both
   for planets inside Mercury's orbit. Lewis Swift, observing from near Denver, Colorado, reported
   an object about three degrees south-west of the Sun, as bright as the nearby star theta Cancri.

4. **Watson's claim.** Watson announced the discovery of an intra-Mercurial planet, by telegram
   on the day and in a paper of September 1878.

## Sources

- J. C. Watson, "Discovery of an intra-Mercurial planet", *American Journal of Science*, 3rd ser.,
  16 (1878), 230–233.
- R. Fontenrose, "In Search of Vulcan", *Journal for the History of Astronomy* 4 (1973), from p. 145.

## Entries you know of

- entry ea8900c81, LeVerrier, register mercury⟨anomalous_perihelion⟩
- entry eb42e3890, LeVerrier, register mercury⟨planet⟩
- entry e5eae6785, LeVerrier, register vulcan⟨predicted_planet⟩
- entry e5d4ecb13, LeVerrier, register vulcan⟨(planet & intramercurial_planet)⟩
- entry eaefa380e, LeVerrier, undertake vulcan⟨intramercurial_planet⟩
- entry eefb37b6e, LeVerrier, register vulcan⟨intramercurial_planet⟩
- entry e2c69a0a6, LeVerrier, register vulcan⟨planet⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
