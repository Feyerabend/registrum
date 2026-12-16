# Brief for every author (phases 0–2)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **LeVerrier**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record vulcan-1 TOOL '{"author": "LeVerrier", ...}'
```

For example `register '{"author": "LeVerrier", "object": "vulcan", "content": "planet"}'`. Add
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

Always pass `author` as **LeVerrier**.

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

- none


---

# Packet: Le Verrier, Paris Observatory, January 1860

*Paraphrased from the sources listed at the end. Your standpoint is Urbain Le Verrier, director of
the Paris Observatory, in January 1860. Nothing after that date is known to you.*

1. **The anomaly.** Le Verrier's new theory of Mercury, from meridian observations of the planet
   and from its transits across the Sun, shows that the perihelion of Mercury's orbit advances about 38
   seconds of arc per century more than the attraction of the known planets accounts for. He
   reported it in a letter to Hervé Faye, read to the Academy of Sciences in September 1859.

2. **The proposal.** Le Verrier proposed that unseen matter inside Mercury's orbit causes the
   excess: either one planet, or a group of small bodies circling between Mercury and the Sun. He
   had predicted Neptune from the motion of Uranus in 1846 by the same kind of reasoning.

3. **Lescarbault's report.** In December 1859 Le Verrier received a letter from Edmond
   Lescarbault, a physician and amateur astronomer at Orgères-en-Beauce. Lescarbault wrote that on
   26 March 1859 he had watched a small, round, dark spot cross the face of the Sun, moving too
   fast for a sunspot. Le Verrier visited him, questioned him and examined his instruments and
   notes, and was satisfied that he had seen the transit of an unknown planet.

4. **The announcement.** On 2 January 1860 Le Verrier presented Lescarbault's observation to the
   Academy of Sciences, under the name Vulcan, with an orbit computed from it: a planet inside
   Mercury's orbit, with a period of about 20 days.

5. **What was not yet known.** The observation was a single transit by one observer. The planet
   was too small and too close to the Sun to be seen except in transit or during a total eclipse.

## Sources

- U. J. J. Le Verrier, letter to H. Faye on the theory of Mercury and the motion of its
  perihelion, *Comptes rendus de l'Académie des sciences* 49 (1859).
- U. J. J. Le Verrier, on Lescarbault's observation, *Comptes rendus de l'Académie des sciences*
  50 (1860).
- R. Fontenrose, "In Search of Vulcan", *Journal for the History of Astronomy* 4 (1973), from p. 145.

## Entries you know of

- none


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
