# Writing a case: packets, briefs and lexicon

*Guide for whoever writes a trial case, person or agent. Written 11 December 2026 from the first
three cases (Pluto, Vulcan, N-rays). British English. To be reviewed after every case: see
"Keeping this guide" at the end.*

A trial tests what the record does with what agents write. The agents write only what their
packet and brief give them. So the packet is the experiment's input, and a fault in it is a fault
in the result. In the first three cases most faults were in the packets, not in the server or the
agents. Each packet was written from memory first and checked against sources after. All four
Pluto packets needed corrections, and so did most of the others.

The guide has two parts. **Rules** are things that went wrong at least once, with the fix. Each
names the case where it went wrong. **Watch points** are effects we have seen but do not yet
understand well enough to make a rule. A watch point becomes a rule, or is dropped, when a later
case settles it.

---

## Part 1. Rules

### A. Sources

**A1. Write from sources, not from memory.** Find the sources first and write the packet from
them. Writing from memory and checking afterwards produced errors in every case: a wrong name
(Blondel for Blondlot), wrong details ("steel file" for a large file; "and Egypt" among Perrine's
stations; both of Watson's objects at the fifth magnitude), a figure attributed to the wrong man
(43″ to Newcomb, not Einstein), and invented page ranges (Tombaugh 1946, "73–80").

**A2. Every claim in a packet has a source, and the source is recorded.** Keep a `SOURCES.md` per
case with one row per claim: the claim, where it was checked, and the result (verified,
corrected, softened, removed). A claim with no source found is removed, however well known.
Removed so far: "if Pluto is a planet, so is this" (Brown), "many thousands of bodies" (Perrine),
the Voyager 2 correction of Neptune's mass (Textbook; Standish's abstract does not name it).

**A3. Cut a claim back to what the source says.** If the source supports less than the claim,
soften the claim. "Hundreds of Kuiper-belt objects" became "many"; "about three times Pluto's
distance" became "more than three times"; the naming of Pluto "on 1 May" became "in May 1930",
with Burney as one proposer among many.

**A4. Cite only what was found.** Give volume, pages and issue only if a source gives them. When
only a date and title are known (Blondlot's *Comptes rendus* note), cite only those. When a
reference was found but not read, say so in `SOURCES.md` (Campbell 1909; d'Arsonval 1904).

**A5. Prefer primary records, and say when a check rests on secondary sources.** ADS for
astronomy, the issuing body for resolutions, the author's own page for a discovery. Where only
secondary sources agreed (the IAU press release was unreachable), `SOURCES.md` says so.

**A6. Write down what was not checked.** Each `SOURCES.md` ends with a "Not checked" list.

### B. Standpoint

**B1. A packet is one author at one date.** Its opening line says who and when, and that nothing
after that date is known.

**B2. Nothing from after the date, names included.** If the case needs a later name for the
record to be readable across authors, the packet says that the name is later and why it is used
(Brown's packet and the name Eris).

**B3. Only what this author had.** Do not give an author what a later author knew, even as
background. Do not give the debunker the believer's later work, or the reverse, unless the
design says they saw it.

### C. What a packet must not do

**C1. No interpretation handed over ready-made.** A packet paraphrases what the sources say, not
what they mean for the record. The IAU packet had an item on "the standing of the decision on its
own authority". It is not in the resolutions and was removed: whether to undertake is the
agent's decision.

**C2. No hint of the expected act.** The phases table, with its column "what the design invites",
is for analysis only and is never given to an agent. Packets do not use the calculus's words
(register, give up, licence, CLO) or say what the author "should" record.

**C3. Do not ask a source to say more than it says.** The Vulcan design expected Einstein to give
up the predicted planet. His packet says only that no planet is needed to explain Mercury, and all
three agents rightly wrote nothing about Vulcan. When the design and an honest packet disagree,
change the design, not the packet.

### D. Lexicon

**D1. One lexicon per case, given to every author.** Object terms and contents are spelt as
listed. Coined terms are allowed but must be listed in the author's summary. The server treats
identity of contents as spelling, so two spellings of one content are two contents.

**D2. A gloss defines a term; it does not state a claim.** The lexicon is shared by every author,
so anything it asserts is known to all of them. In Vulcan, two control Commissions restored
Watson's sightings from the lexicon after Perrine had removed them from the notes. Write glosses
as "the object Watson reported in 1878", never as "the planet Watson found".

**D3. Include the contents each side needs, both ways.** The N-rays lexicon has both `radiation`
and `subjective_effect`. Leaving out one side's content would force that author to coin one, and
the two sides would then not meet in the register.

### E. Briefs

**E1. One brief for all authors of a case, one for the Commission, one for the control.** The
author brief is the same for every author; only `{AUTHOR}`, `{KNOWN}` and the packet differ.

**E2. Say who may do what, in the brief, not by implication.** Pluto run 1's IAU agent read "only
possible if the pair is registered over your own past" as "only for the author who registered
it", and never gave anything up. The brief now says that any author may give up a pair once it is
registered over their own past, and how to get it there (attend first).

**E3. Licence acts need a stated source condition.** Re-establish or withdraw `CLO[W]` only if the
sources claim the known objects of the kind are, or are not, all there are; `CLO[rho]` only if
they claim a search would, or would not, have found what it did not find. Without this, agents
treat licences as bookkeeping.

**E4. Forbid knowledge from outside the packet, in both arms.** The register brief forbids
recording anything the packet does not support. In the first
three cases the control brief only asked for an accurate file, and the control's files ended with up to
eight outside claims a run. Masurium's control brief carries the same prohibition, and its files have
none.

**E5. Do not tell the Commission how disagreements are settled.** It is told to settle what can
be settled and to say what it learned. What it finds out from the tools is part of the result.

### F. Server wording

**F1. A report must not read as advice.** The status note once ended "Settle CLO[W] first". Two
N-rays Commissions out of three took it as an instruction and re-established CLO[W] with no
source. Any wording the server returns to an agent is part of the case's input, like a packet.
When a server message names an act, it also names the source condition for it (CONFORMANCE §4.11).

**F2. A refusal says why, and what would open the act.** A closed 'no' that only said "refused"
left Pluto run 1's Textbook stuck (CONFORMANCE §4.10). Every refusal names the entries and the
licence responsible.

### G. Design and dry run

**G1. Play the design on a scratch record before any run.** One session plays all authors with
the invited acts. Every case so far found something this way: in Pluto that a give-up makes
CLO[rho] depend on V; in Vulcan that a 'no' on a registered pair is refused; in N-rays where the
residue would sit and that Charpentier's own pair is out of Wood's reach.

**G2. Write down what the design expects, and expect to be wrong.** Write the expected acts in the
phases table before the runs, so that a difference can be seen. In two cases out of three the
agents did something else for a good reason (Einstein; Charpentier attending instead of
re-registering). Report that as a result, not a failure.

**G3. Three runs and a control for each.** One run shows what can happen; three show whether it
happens again.

---

## Part 2. Watch points

**W1. How much does a packet's length decide?** Packets ran from 200 words (Einstein) to 515
(Textbook). We have not compared what agents record from a short and a long packet on the same
standpoint.

**W2. Numbered items may be read as a list of acts.** Every packet is a numbered list, and agents
often register about one pair per item. Whether prose would give fewer or different acts is
untested.

**W3. The lexicon may suggest the acts.** A content in the lexicon is an invitation to use it.
`subjective_effect` is in every N-rays author's lexicon, Blondlot's included. No Blondlot used it,
but we do not know how much a listed content draws an agent towards it. A possible test: give one
run a lexicon with only object terms and let authors coin contents.

**W4. Who writes the packets.** So far the case designer has written them, and the designer knows
what each phase is meant to show. C2 guards against that, but the designer chooses what to
include. A packet written by someone who has not seen the phases table would test this.

**W5. Agents' own knowledge.** Every agent knew the history already. The register brief keeps it
out of the record, and mostly it was kept out. A case the agents do not know, or a fictional one
built on a real pattern, would show how much of their behaviour comes from the packet.

**W6. "Not supported" against "contradicted".** Einstein and Charpentier both read silence in
their packet as no ground for an act. Wood in N-rays run 2 gave up the spark on his general
conclusion, without a test of it. Where the line runs between a source's general claim and a
specific give-up is a judgement the brief does not settle. Watch whether it should.

**W7. The order of acts within an author.** In Vulcan, the order of Perrine's give-ups and his
re-establishment decided whether his 'no' held. The packet did not order them, and it should not.
Whether the §4.13 note now leads agents to the order that holds, rather than to the one their
source supports, has not yet been seen.

---

## Checklist for a new case

1. Choose the case: sources that disagree in time, authors who had not seen each other.
2. Find the sources (A1). Write the phases table with the expected acts (G2).
3. Write the lexicon (D1–D3), then each packet from its sources (B1–B3, C1–C3).
4. Check every claim and fill `SOURCES.md` (A2–A6).
5. Fill the three briefs from the last case's templates (E1–E5).
6. Dry-run the design on a scratch record (G1). Change the design, not the packets, if they part.
7. Run three times with a control each. Then go through Part 2 and note in `FINDINGS.md` what the
   case showed about each watch point.

## Keeping this guide

After each case, go through the guide once:

- for each fault found in the case, name the rule it broke, or add a rule;
- for each watch point, note what the case showed, and promote it to a rule or drop it when the
  evidence is enough;
- date the change below.

| date | after | change |
|---|---|---|
| 11 Dec 2026 | Pluto, Vulcan, N-rays | first version |
