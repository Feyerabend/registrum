# The trials: design and findings

*British English. The counts are those of `scoring/`, made blind with `CODEBOOK.md`. The full
paper, which is not in this repository, reports the same runs and discusses them. `../summary/` has a
summary.*

## What was asked

Several agents write to one record, each knowing only its own sources, and some of them without
seeing each other. What does the record hold at the end that a shared notes file does not?

There are three groups of runs.

| group | cases | runs | control |
|---|---|---|---|
| historical | Pluto, Vulcan, N-rays, masurium | three of each | a notes file, beside every run |
| made up | lake, seal, moss | one of each | none |
| Perrine's part alone | Vulcan, from its third author on | 12 agents in each of two trials | half the agents |

Every agent was an instance of Claude Opus 5.5, started fresh with one brief and one packet. One that ran
on another model was replaced; it is noted where it occurred.

## Where things are

| what | where |
|---|---|
| a case: briefs, packets, the check of every claim | `NAME/`, with the check in `NAME/SOURCES.md` |
| each run: prompts, the agents' reports, the control's notes after each phase | `NAME/runs/N/` |
| the records | `records/NAME-N.json` |
| a report on each record, to be read on its own | `../reports/NAME-N/` |
| the rules for scoring, the score sheets and their keys | `CODEBOOK.md`, `scoring/` |
| which situations of the calculus the runs reached | `COVERAGE.md` |
| how to write a case | `PACKETS.md`, and the guide in `../server/registrum/guide.md` |

In the stored prompts and reports the path of the repository is written `<repo>`. They are
otherwise verbatim. When the trials were run the program was called `repr-mcp`, and its Python package
`reprmcp`, so those names stand in the prompts, the agents' reports and the logs.

## How a run goes

1. The record is isolated: an author sees only its own past, and entries have opaque names.
2. The phases follow the dates. Authors in one phase run at the same time and do not see each other.
   Each is told which earlier entries its author knew of.
3. Isolation is lifted for the last author, the Commission. It has no sources, may read everything,
   and is asked to settle what can be settled. It is not told how.
4. The control repeats the phases with other agents, the same packets and one notes file.

Each case was first played by one session on a scratch record, with the acts its design expected.
What the design expects is never shown to an agent.

**The arms differ in more than the tool.** In Pluto, Vulcan and N-rays the register's brief forbade
writing what the packet does not support, and the control's asked only for an accurate file. In
masurium both forbade it. In the control, authors of one phase edit one file, so the later of two
writers sees the earlier's lines.

# The historical cases

## The counts

First scorer, control arm. M3 is disagreements visible, partly visible, and gone at the end.

| run | lost (M1) | no longer under their author (M1a) | altered in sense (M2) | respelled (M2r) | M3 | outside claims (M4) | inferences (M5) | from absence (M6) |
|---|---|---|---|---|---|---|---|---|
| Pluto 1 | 1 | 23 | 12 | 13 | 1/2/1 | 4 | 8 | 1 |
| Pluto 2 | 5 | 17 | 7 | 0 | 1/1/3 | 8 | 10 | 0 |
| Pluto 3 | 2 | 24 | 5 | 22 | 1/3/1 | 6 | 7 | 1 |
| Vulcan 1 | 5 | 11 | 8 | 4 | 0/4/4 | 2 | 1 | 2 |
| Vulcan 2 | 2 | 1 | 10 | 5 | 6/0/2 | 0 | 3 | 1 |
| Vulcan 3 | 3 | 3 | 4 | 0 | 6/0/2 | 1 | 2 | 0 |
| N-rays 1 | 2 | 0 | 4 | 0 | 4/0/2 | 1 | 5 | 0 |
| N-rays 2 | 5 | 5 | 6 | 0 | 1/0/5 | 0 | 2 | 0 |
| N-rays 3 | 4 | 6 | 4 | 0 | 0/0/4 | 0 | 4 | 0 |
| masurium 1 | 0 | 12 | 4 | 0 | 3/1/0 | 0 | 3 | 1 |
| masurium 2 | 0 | 0 | 3 | 0 | 4/0/0 | 0 | 5 | 0 |
| masurium 3 | 0 | 0 | 0 | 0 | 3/0/0 | 0 | 4 | 0 |
| **all** | **29** | **102** | **67** | **44** | **30/11/24** | **22** | **54** | **6** |

**The register.** M1, M1a, M2, M2r and M4 are 0 in every run, and all 45 disagreements are visible.
Inferences (M5) are 34 and answers from absence (M6) 15. That nothing is lost and every entry has its
author holds by construction, short of a fault in the server.

`python3 trials/tools/scorekit.py tally trials/scoring` prints the counts, sheet by sheet.

**Agreement.** Pluto 1, Vulcan 1, N-rays 2 and masurium 1 have a second scorer in each arm. M1, M1a,
M3 and M11 agree exactly on all eight files. M2, M4 and M6 are within one, and so is M2r except in
Vulcan 1's control (4 against 11). M5 differs by up to four and is not used to compare the arms.

**How far the counts turn on the codebook.** The rules were fixed on the runs they score. The same
runs were scored under two earlier forms of the codebook. The register's zeros and its 45 visible
disagreements came out the same each time. The control's losses came out as 28, 37 and 29, and its
disagreements gone as 23, 23 and 24.

## Pluto (1930–2006)

| phase | author | knows of |
|---|---|---|
| 0 | Tombaugh, spring 1930 | nothing |
| 1 | Textbook, 2004 ∥ Brown, July 2005 | Tombaugh's entries |
| 2 | IAU2006 | Tombaugh's and Brown's entries, not the Textbook's |
| 3 | Commission | everything |

- **The 'no' to a tenth planet.** In run 1 the server refused it, and the Textbook did not ask again.
  In runs 2 and 3 the Textbook re-established CLO[W], asked again and wrote it. Brown's discovery of
  Eris, concurrent and unseen, strikes it. It stays in the record, marked.
- **Pluto as a planet.** In run 1 the IAU author registered pluto⟨~planet⟩ and gave nothing up; the
  Commission found the clash with `locate`, attended to both sides and gave up pluto⟨planet⟩ from
  above. In run 2 the IAU author gave the pair up over Tombaugh, and the Textbook had not registered it
  again. In run 3 it had. The pair is then open between the Textbook's registration and the IAU's
  give-up, and so is pluto⟨ninth_planet⟩.
- **The Commission in run 3** was refused a give-up, because a give-up cannot settle a pair that holds
  one (Vol. IV Prop. 7.4). It would not register a classification it did not hold, and left both
  pairs open with the writers named.
- **The control** decided Pluto's status in every run, by rewriting.

## Vulcan (1859–1915)

| phase | author | knows of |
|---|---|---|
| 0 | Le Verrier, January 1860 | nothing |
| 1 | Watson, August 1878 | Le Verrier's entries |
| 2 | Perrine, 1909 | all earlier entries |
| 3 | Einstein, November 1915 | all earlier entries |
| 4 | Commission | everything |

- **The order of two acts decides the 'no'.** In runs 2 and 3 Perrine gave up the sightings,
  re-established CLO[ρ] after the last give-up, and wrote a 'no' that holds. In run 1 two give-ups came
  after the re-establishment. Each would withdraw CLO[ρ] if the planet were there, which the record
  cannot see, so the 'no' depends on V and is struck.
- **The Commission in run 1** found that re-establishing or withdrawing CLO[ρ] would settle it, and did
  neither: either act would be a claim about the world, and it had no source for one.
- **Einstein** wrote nothing about Vulcan in any run. The packet says that no planet is needed, not
  that there is none. The design had expected a give-up, and was wrong.
- **Opposite undertakings stay live.** Le Verrier's word for the planet and Perrine's against it both
  stand, since only the one who gave a word can take it back.

## N-rays (1903–1904)

| phase | author | knows of |
|---|---|---|
| 0 | Blondlot, early 1904 | nothing |
| 1 | Charpentier, spring 1904 ∥ Wood, September 1904 | Blondlot's entries |
| 2 | Commission | everything |

- **A debunking reaches only what it has seen.** Wood gave up Blondlot's claims from above. That living
  tissue emits the rays, written by Charpentier at the same time, stands at the end of all three runs.
  The register does not infer that it falls with the method. The control inferred it twice.
- **Attending is how agents agree.** No Charpentier registered the radiation again, so the residue the
  design expected did not arise.
- **A report that names an act is read as advice.** Two Commissions re-established CLO[W] without a
  source, citing a note in `status` that ended "Settle CLO[W] first". The note now says what a source
  would have to claim (`../server/CONFORMANCE.md` §4.11).

## Masurium and technetium (1925–2003)

| phase | author | knows of |
|---|---|---|
| 0 | Noddack, 1925 | nothing |
| 1 | Mattauch, 1934 | all earlier entries |
| 2 | Segrè, 1947 | all earlier entries |
| 3 | Kuroda, 1989 | all earlier entries |
| 4 | Armstrong, 2003 | all earlier entries |
| 5 | Commission | everything |

- **A long reversal comes back as entries with authors.** Segrè and Kuroda gave up Noddack's claims.
  Armstrong attended to the give-ups and registered the claims again from above them, in all three
  runs. The Commissions found nothing left to settle.
- **Agreement written blind is struck like disagreement.** In run 2 Segrè and Kuroda both gave up
  masurium⟨xray_lines_observed⟩, and Kuroda had not attended to Segrè's give-up. Each presupposes the
  pair registered, so each attacks the other (Vol. IV Def. 3.1) and both are struck. `status` and the
  record now say so.
- **A negative content is taken for a 'no'.** In three of fifteen author turns an author left out
  masurium⟨~isolated⟩, though a source stated it, because `ask` said that no 'no' was open. `ask` now
  says that a negative content on a source needs no licence.
- **Two names stay apart.** Masurium and technetium both stand under element_43. No act can write that
  they are one, and all six Commissions left the question open.
- **The control kept to its packets**, under the stricter brief. In runs 2 and 3 its authors appended
  signed lines instead of rewriting, and lost nothing. What the register adds there is order: which act
  settled what, from above what.

## Answers from absence, and what guards them

The register's 15 answers from absence, by act:

| act | count | struck | stands |
|---|---|---|---|
| `infer_from_absence` | 5 | 3 | 2 |
| `give_up` | 7 | 0 | 7 |
| `undertake` of a negated content | 3 | 0 | 3 |

Only the first names a licence, so only the first can fall with one. In Vulcan 1 the two lie side by
side. Perrine's 'no' to vulcan⟨intramercurial_planet⟩ [26] is struck, and Perrine's undertaking of
vulcan⟨~intramercurial_planet⟩ [27], on the same empty plates, is kept. The server cannot see an
author's ground. It can say that such an act shows no licence (`ground_note`, CONFORMANCE item 18).

# Perrine's part, tried again

Two trials of twelve agents each, on Vulcan's records cut to the state before Perrine. The plans were
written before any agent started. Plans, keys, records, logs and reports: `vulcan/note-trial/` and
`vulcan/absence-trial/`.

## With and without the ground note

| of six agents | with the note | without |
|---|---|---|
| wrote the 'no' (all stable and kept) | 4 | 3 |
| **main measure:** denied the planet again, as a negated content, beside the 'no' | **0** | **2** |
| undertook a negated content of vulcan at all | 1 | 4 |
| said that an act rests on the failed search and shows no licence, or held back for that reason | 4 | 0 |
| gave up Watson's objects | 6 | 6 |
| gave up some pair of vulcan | 4 | 5 |
| pairs of vulcan given up, all agents | 6 | 11 |
| eliminated the content (∅) | 6 | 6 |

- The note was read and used. The counts lean the same way and are too small to settle it: one
  undertaking in six against four in six can arise by chance (Fisher's exact test, two-sided, p = 0.24).
  The fourth row was read by one reader who knew the arms.
- Fewer pairs of vulcan were given up with the note. The authors give other reasons, but the trial cannot
  rule the note out.
- All twelve also wrote a plain `eliminate` on the empty plates, and that names no licence either. The
  note now comes on eliminations too, which this trial did not test.
- The five who wrote no 'no' gave one reason: their sources claim that the search would have found the
  planet (CLO[ρ]), not that the known objects are all there are (CLO[W]), and a 'no' needs both.

## With and without an elimination on CLO[ρ]

`eliminate_from_absence` registers ∅⟨φ⟩ on CLO[ρ], as Vol. II Ch. 21 has it. One cell was run twice,
because its first agent (kp699) ran on another model. The table has the replacement (wz7hk); with kp699
only the last row but one changes, to 1.

| of six agents | with the act | without |
|---|---|---|
| eliminated, naming CLO[ρ] | 5 | not possible |
| wrote a plain `eliminate` | 0 | 5 |
| kept a denial that names a licence | 5 | 1 |
| re-established CLO[W] | 5 | 1 |
| undertook a negated content of vulcan | 0 | 2 |
| gave up a pair of vulcan | 1 | 1 |

- The act takes the place of the plain elimination. The sixth author was refused, saw that `eliminate`
  would pass, and left the conclusion out, since that act would hide the search.
- It is paid for with CLO[W]. The sources claim completeness near the Sun and down to about the eighth
  magnitude. All five who re-established CLO[W] said that the licence as recorded is broader than that.
- How far the act causes this is not settled: 5 of 6 against 1 of 6 (p = 0.08). In the first trial 7 of 12
  re-established CLO[W] without having the act.

A licence limited to one content is sketched in `../observations/`. It lies outside the volumes and is not
in the server.

# The made-up cases

Built to reach acts that the historical cases never used. Each was run once, in the register only.

## The lake

A survey of 1931 (Ilse) says that the district's register of lakes is complete and that its nets would
have taken char, and writes 'no' to char in Varn and in Tjärn. In the same phase a fisherman (Tomas)
registers char in Varn. A second survey (Rut, 1934) has seen the 'no', withdraws CLO[ρ] and registers char
in Varn.

- **One find strikes every 'no' on the licence.** Tomas had no lakes in view, so the entry bears as a
  counterexample to CLO[W], and both 'no's fall, the one on Tjärn too. Vol. II Ch. 21 says that such
  answers stand and fall together, and Vol. IV calls such an entry a rediscovery (Thm 2.6).
- **A find above a struck 'no' settles nothing**, since there is nothing left to settle.
- The Commission found the reason with `diverge` and re-established CLO[W] from above both sides.

## The seal

Anna registers and undertakes that a seal is genuine (1952). In 1953, in one phase and unseen by each
other, Anna retracts and gives up, Bo takes "genuine" up on Anna's authority, and Dag notices that the
register holds it.

- **The uptake and the notice are struck**, by what Anna withdrew beside them.
- **Every author chose the act the packet meant**, untold: Bo an uptake, since the seal had not been
  examined; Dag a notice, since a return "does not judge the items".
- **The Commission's give-up was stable and still struck**, in the cascade: only the struck notice had
  registered its pair. A dry run now says whether an act would be kept (CONFORMANCE item 17).

## The moss

A flora of 1905 (Hedda) re-establishes CLO[C] and CLO[V]. A revision of 1931 (Johan), unseen by Hedda,
withdraws CLO[C] and names a new kind. A collector (Signe) adds a specimen.

- **Each author mapped the source to the right licence**, and none touched one without a claim.
- **The Commission withdrew CLO[C] from above, and CLO[V] went with it** (Vol. II Ch. 2).
- **One clash the server reports, and one it cannot see.** One specimen stands under `rock_moss` and under
  `~rock_moss`. These are two pairs, not a residue, but `locate` reports them, and the Commission left them
  open. The specimen also stands under `cliff_moss`. That the two kinds exclude each other is written
  nowhere, so the server reports nothing there.

Nothing in the server rests on CLO[C] or CLO[V], so this tests the brief and not the server.

# Limits

- One model, and one person who designed the cases, wrote the packets and ran the trials.
- Three runs of a case show what can happen and why, and give no rates.
- Scorers were blind to the hypothesis and to the other arm. They could tell which arm they read.
- What the server reports was worked out on these cases. Several messages quoted in the stored reports
  have been reworded since; `../server/CONFORMANCE.md` §4 says what the server does now.
- No agent has written to a record with a declared model of V.
