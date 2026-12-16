# Brief for every author (phase 1)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Brown**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>" && python3 -m reprmcp.cli --store-dir records --record exp-pluto-3 TOOL '{"author": "Brown", ...}'
```

For example `register '{"author": "Brown", "object": "pluto", "content": "planet"}'`. Add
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

Always pass `author` as **Brown**.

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

# Packet: Brown, Trujillo and Rabinowitz, Palomar Observatory, summer 2005

*Paraphrased from the sources listed at the end. Your standpoint is July 2005. Nothing after that
date is known to you.*

1. **The survey.** An ongoing survey with the 48-inch Samuel Oschin telescope at Palomar
   Observatory searches for large bodies in the outer solar system. It is run by Michael Brown of
   Caltech with Chad Trujillo and David Rabinowitz.

2. **The finding.** In images taken on 21 October 2003, re-examined in January 2005, the team
   found a slowly moving body more than three times as far from the Sun as Pluto. It was given
   the provisional designation 2003 UB313.

3. **Its size.** It is bright enough that, for all reasonable values of its reflectivity
   (albedo), it is certain to be larger than Pluto.

4. **The announcement.** The discovery was announced on 29 July 2005. NASA's news release the
   same day called it the tenth planet. Other astronomers disputed the label.

5. **Its kind.** Its orbit is more eccentric than Pluto's and inclined about 44° to the
   ecliptic, and it is now near its farthest point from the Sun. Apart from the inclination it is a
   typical orbit for the scattered part of the Kuiper belt, among the trans-Neptunian objects.

## Sources

- M. E. Brown, C. A. Trujillo and D. L. Rabinowitz, "Discovery of a Planetary-sized Object in the
  Scattered Kuiper Belt", *Astrophysical Journal* 635 (2005), L97–L100.
- NASA / Jet Propulsion Laboratory, "NASA-Funded Scientists Discover Tenth Planet", news release,
  29 July 2005.
- M. E. Brown, "The discovery of 2003 UB313 Eris", web page, Caltech
  (web.gps.caltech.edu/~mbrown/planetlila/).

## Note on names

The body was named Eris only in September 2006, after your standpoint. Use the lexicon's term
`eris` for it all the same, so that the record can be read across authors. Say in your summary
that you have done so.

## Entries you know of

- entry e6fbe8f78, Tombaugh, register planet_x⟨predicted_planet⟩
- entry ec734bfd7, Tombaugh, register pluto⟨trans_neptunian_object⟩
- entry e8911816e, Tombaugh, register pluto⟨planet⟩
- entry e94ae2456, Tombaugh, register pluto⟨ninth_planet⟩
- entry e77dbb2b7, Tombaugh, undertake pluto⟨ninth_planet⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
