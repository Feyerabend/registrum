# Brief for every author (phase 1)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Textbook**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>" && python3 -m reprmcp.cli --store-dir records --record exp-pluto-3 TOOL '{"author": "Textbook", ...}'
```

For example `register '{"author": "Textbook", "object": "pluto", "content": "planet"}'`. Add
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

Always pass `author` as **Textbook**.

## Do not

- call `record` without your own author name, or `status`, `diverge`, `locate`, `contents_of`,
  `objects_under`, `list_records` or `use_record`. The record refuses most of them, and the rest
  change the record in use;
- read the files in `records/`, use `--lift-isolation`, or read the server's code to learn what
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

- entry e6fbe8f78, Tombaugh, register planet_x⟨predicted_planet⟩
- entry ec734bfd7, Tombaugh, register pluto⟨trans_neptunian_object⟩
- entry e8911816e, Tombaugh, register pluto⟨planet⟩
- entry e94ae2456, Tombaugh, register pluto⟨ninth_planet⟩
- entry e77dbb2b7, Tombaugh, undertake pluto⟨ninth_planet⟩


---

# Packet: an introductory astronomy textbook, edition of 2004

*Paraphrased from the sources listed at the end. Your standpoint is a textbook written in 2004,
whose authors had read the discovery reports and the research up to 2003. Nothing after 2004 is
known to you.*

1. **Nine planets.** The solar system has nine planets. In order from the Sun they are Mercury,
   Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune and Pluto. Pluto, discovered at Lowell
   Observatory in 1930, is the ninth and the smallest.

2. **An odd planet.** Pluto's orbit is the most eccentric and the most inclined of the nine. For
   part of each orbit it is closer to the Sun than Neptune is.

3. **Charon.** In 1978 James Christy and Robert Harrington, of the US Naval Observatory, found
   that Pluto has a satellite, later named Charon, with a period of about 6.4 days. Its orbit gave
   the first measured mass for Pluto and its satellite together: about 0.0017 of the Earth's mass.
   That is far too small to have caused the residuals in Uranus's motion from which Lowell
   predicted Planet X. Those residuals were later shown to disappear once the correct mass of
   Neptune is used and the orbit of Uranus is properly fitted to the observations.

4. **The Kuiper belt.** Since 1992, when David Jewitt and Jane Luu found the object 1992 QB1,
   astronomers have found many small icy bodies beyond Neptune, in a region called the
   Kuiper belt. Pluto lies in the same region. Some astronomers have asked whether Pluto should be
   counted among these bodies rather than among the planets. This textbook keeps the
   classification of nine planets and notes the debate.

5. **No tenth planet.** Tombaugh continued photographing the sky for more than a decade after
   1930 and found no further planet. A study of the observations of Uranus and Neptune concluded
   that there is no need to suppose a tenth planet. The textbook concludes that there is no tenth
   planet to be found within the reach of these searches.

6. **Vulcan, an old error.** In 1859 Urbain Le Verrier explained an anomaly in Mercury's orbit by
   predicting a planet inside it. After an amateur astronomer reported seeing it cross the Sun,
   it was named Vulcan. Several sightings were claimed and none was confirmed. In 1915 Einstein's
   general theory of relativity accounted for the anomaly without any such planet.

## Sources

- J. W. Christy and R. S. Harrington, "The Satellite of Pluto", *Astronomical Journal* 83 (1978),
  1005–1008 (as ADS gives it: pp. 1005, 1007, 1008).
- D. Jewitt and J. Luu, "Discovery of the candidate Kuiper belt object 1992 QB1", *Nature* 362
  (1993), 730–732.
- C. W. Tombaugh, "The Trans-Neptunian Planet Search", in G. P. Kuiper and B. M. Middlehurst
  (eds), *Planets and Satellites* (University of Chicago Press, 1961), from p. 12.
- E. M. Standish, "Planet X: No Dynamical Evidence in the Optical Observations", *Astronomical
  Journal* 105 (1993), 2000.
- For Vulcan: W. Sheehan and A. Misch, in *The Antiquarian Astronomer* 10 (2016); and the
  general histories of Le Verrier's prediction.

## Entries you know of

- entry e6fbe8f78, Tombaugh, register planet_x⟨predicted_planet⟩
- entry ec734bfd7, Tombaugh, register pluto⟨trans_neptunian_object⟩
- entry e8911816e, Tombaugh, register pluto⟨planet⟩
- entry e94ae2456, Tombaugh, register pluto⟨ninth_planet⟩
- entry e77dbb2b7, Tombaugh, undertake pluto⟨ninth_planet⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
