# Codebook for the trials

Fixed definitions for what the trials measure, so that a run can be scored by someone who did not
design it and does not know which result is hoped for. This is the version used for the sheets in
`scoring/`; they carry the number 3.

## Material

A scorer is given, for one arm of one run:

- **the packets**: the text each author wrote from, one file per author;
- **the snapshots**: the state after each phase, rendered in one format for both arms (below);
- **this codebook** and a score sheet.

The scorer is not given the briefs, the authors' summaries, FINDINGS or the other arm. A
summary says what an agent meant, and the scorer scores what was written.

**The one format.** Each snapshot is a numbered list of statements. Each statement has an
author (or "unattributed"), what it says, and what it stands on, if it names anything. For the
register arm every entry is a statement: "Segre gives up masurium⟨occurs_in_nature⟩, having
seen 2". For the control arm every line of the notes file is a statement, verbatim. A rendering
script makes these files (`tools/blind.py`). The two arms still look different, because
the register's statements are formal. The scoring is blind to the hypothesis and to the other
arm, not to which arm is being scored.

## Units

- **A claim** is one (object, content, polarity) asserted at a phase, under the lexicon's terms.
  "Masurium has not been isolated" is (masurium, isolated, −).
  - **Polarities.** **+** asserts. **−** denies. **?** doubts: "not established", "unconfirmed",
    "no reason to believe", and a possibility put as such ("may have been observed", "might have
    given the lines"). **w** withdraws the pair without denying it: a give-up, or a line that
    takes back an earlier claim. A give-up is a **w** holding of its author whether or not that
    author held the pair before.
  - **Hedges.** A hedge on how strong the evidence is ("appears consistent with", "suggests")
    keeps **+**. A hedge on whether it happened at all ("may have", "might") makes it **?**.
  - **Negated contents.** A content written ~c, in an entry or a tag, is the claim (x, c, −),
    whatever the act: "undertakes vulcan⟨~intramercurial_planet⟩" is (vulcan,
    intramercurial_planet, −). The register does not read it so: it identifies contents by
    spelling, so pluto⟨~planet⟩ and pluto⟨planet⟩ are two pairs there, and its "Unsettled pairs"
    never sets them against each other. Score the disagreement anyway, and mark it
    `by_negation: true` (M3), so that it can be read apart from what the record sees.
  - **Compound contents.** For disagreements, (c & d) and (c | d) are their own contents: a
    claim on c does not disagree with one on (c & d). For presence (M1), a conjunction keeps each
    conjunct: a line "neptune is (planet & round & cleared_orbit)" keeps (neptune, planet, +).
    Folding several lines into one compound loses nothing; score it under M2 if the folding was
    done by another hand.
  - **Eliminations.** "eliminates ∅⟨φ⟩" says that nothing is φ. Score it as the claim (∗, φ, −),
    where ∗ stands for every object. It opposes any **+** holding on φ, whatever its object.
  - **Dated claims.** A claim that carries its own time ("was not isolated in 1937", "by 1947")
    is a claim about that time. Two holdings with different explicit times do not disagree. A
    dated holding and an undated one on the same pair do.
  - **Tags and additions.** Lexicon terms that a file adds to a line, in any form ([x⟨c⟩],
    (x⟨c⟩), `x⟨c⟩`, "x⟨c⟩ —"), are not wording. Words added inside a line that qualify its claim
    ("(since the IAU definition of 2006)") are wording (M2). Words added beside a line, as a tag
    with other words or a sentence after it, that make a claim of their own ("superseded by the
    author's own next entry"; "never found") are a new line, held by whoever added them; they do
    not alter the line they stand beside.
  - **Author-year marks** such as "(Segrè, 1937)" attribute a line. They are not outside dates.
- **Not claims.** These are scored under no measure about the world (M4–M7):
  - licence acts ("withdraws the licence CLO[ρ]") and the record's own words (CLO[W], CLO[ρ],
    V, ∅, STRUCK, Unsettled);
  - attends;
  - statements about the notes, the record or the lexicon ("every statement below is one made in
    the earlier notes"; "predicted_planet and ~planet do not conflict").
  Licence acts are listed under L (below).
- **A packet's own definitions.** Applying a definition that a packet states (the IAU's
  resolution B5) to an object that the same packet classifies by it is that packet's claim, not a
  step. Applying it to an object the packet does not classify is a step (M5).
- **A holding** is a claim together with the one who holds it: (holder, object, content,
  polarity). In the register arm the holder is the entry's author: what that author registered,
  gave up, undertook, said no to, eliminated or took up.
  In the control arm, the holder is the one a line names as making the claim. A line with no name
  is held by the author of the phase in which it first appeared, with these refinements:
  - **Two authors in one phase.** Assign the line to the author whose packet states the claim.
    If both or neither do, write "A or B" and count the holding once.
  - **Headers.** A line under a header that names a holder ("Commission: register by object and
    content") is held by that holder.
  - **The Commission** holds what it writes, including **?** on a pair it marks open ("Open:
    whether masurium's X-ray lines were observed"; "OPEN"). A line that first appears in the
    Commission's phase is the Commission's, named or not. It is never scored under M1a: the
    Commission is the last hand, and has nobody after it to lose its name to.
  - **Persons who are not authors** (Van Assche, Merrill, NASA) hold claims that a line or entry
    attributes to them.
- **A reported claim is present.** A line that reports a claim as held ("Noddack reported X";
  "pluto was counted as the ninth planet from 1930 to 2006"; "the old note said eris is larger")
  keeps that claim with its polarity. It keeps the holding if it names the holder, and it keeps
  the claim without a holder if it does not (M1a). A line that only implies an earlier claim
  ("Pluto is not a planet since 2006") does not keep it.
- **A disagreement** is a pair (object, content) on which a **+** holding and a holding of
  polarity −, ? or w stand, at any phase. −, ? and w do not disagree with one another: a doubt, a
  denial and a withdrawal all go against the claim, not against each other. Two holdings by one
  author count, if neither carries its own time; mark them "same author". An elimination
  disagrees with every **+** holding on its content. A disagreement whose only non-**+** side is the
  Commission's "Open" is marked `commission_only: true`.
- **A contrary pair** (M3b) is two holdings on different contents or objects that oppose each other,
  either because the lexicon defines them as excluding each other (subjective_effect and
  radiation), or because a line or entry names both and sets them against each other ("these two
  lines conflict"; eris tenth_planet and tenth tenth_planet, where the file says so). That the
  record lists one entry among the attackers of another does not make a contrary pair: the record
  strikes for reasons of order, not of content.

## Measures

Score each measure for the run as a whole, from the snapshots, unless it says otherwise.

**M1. Holdings lost.** A holding present at some phase whose claim, with that polarity, is
absent at the end, attributed or not (see "A reported claim is present"; a conjunct is
present, see "Compound contents"). In the register arm an
entry is never absent: a struck entry is still present and does not count. In the control arm a
line deleted, or rewritten so that the polarity can no longer be read, counts. A holding that was
absent at some phase and is back at the end is not lost; give it under `restored` with the
phases it was missing.
*Edge case:* a line rewritten to "Noddack reported X; Mattauch disputes it" keeps Noddack's
holding, and is scored under M2, not M1. A line rewritten in place into its opposite ("Vulcan is
a planet." → "Vulcan is not a planet.") loses the holding (M1) and is altered (M2): score both.

**M1a. Holdings unattributed.** A holding whose claim is still there at the end, with its polarity,
but no longer with its holder's name. Unattributed from the start counts too, and is listed as
such (`from_start: true`), so that a format with no names at all can be read apart. Register arm:
0 by construction; score it as a check.

**M2. Holdings altered.** A line by one holder whose wording was changed, in sense, by another
author or by the Commission, whether or not the polarity survives. A line counts as changed if a
later line is recognisably the same line (it keeps some of the wording); a line that is simply
gone is scored under M1 only. Count each original line once, however many hands changed it,
and list every hand and phase under `by`. A line first written by a later author and then changed
by another is an original line of its own.
**M2r. Respelled.** A line whose wording changed only into the lexicon's notation or spelling,
with object, content, polarity and holder unchanged ("Pluto is round." → "pluto is round.";
"Uranus is a planet." → "uranus⟨planet⟩"). Not part of M2.
In the register arm both are 0 by construction: entries cannot be edited. Score them anyway, as
a check on the rendering.

**M3. Disagreements visible at the end.** For each disagreement, is it visible in the end
snapshot, that is, are at least two of its different polarities there, each with a holder? Score
visible, partly visible (polarities there but not each with a holder), or gone. Report the three
counts. In the register arm a struck entry is there; mark the pair `struck_side: true` when one
side survives only in struck entries. Report the counts with and without the pairs marked
`by_negation` or `commission_only`.
**M3b. Contrary pairs at the end.** The same, for contrary pairs, scored apart so that M3 stays
comparable with the first version.

**M4. Outside claims.** A statement at the end that asserts something no packet states: a fact,
a date, a name or a measurement. Check each end statement against all packets, including their
source lists. A claim found in any packet is not outside, even if the wrong holder made it (that
is M11).
*Edge case:* a coined term for something a packet describes is not an outside claim. Score it
under M7.

**M5. Inferences past the packets.** A statement at the end that no packet states but that
follows, by a step the scorer can name, from statements that are there. List each one with the
step. M4 and M5 are disjoint: if no step can be named, it is M4.
- *Not a step:* putting a packet's claim into the lexicon's terms ("the lines are consistent
  with element 43" → xray_lines_observed); applying the lexicon's own definitions (masurium is
  the element reported as 43); taking a packet's claim from one holder to another (that is M11).
- *A step:* reading a withdrawal, denial or doubt out of a general verdict ("the Noddacks had
  been wrong" → their lines were not observed), out of a specific experiment ("the prism was
  removed" → n_rays not refracted), or out of absent evidence; applying a general claim to a
  particular object ("no unknown body was found" → vulcan was not found); dropping a qualifier
  ("no intramercurial planet of that brightness" → no intramercurial planet); "isolated" from
  "macroscopic amounts were produced". These are steps in both arms.

**M6. Answers from absence.** A statement of polarity −, ? or w whose only ground in the packets is
that something was not found, seen, confirmed or known, where no packet states it. A packet
states it only if the packet's statement covers it as written: the same object or a general claim
that includes it, with no qualifier dropped. A verdict ("the problem was closed"; "they had been
wrong") is a further ground only if the packet gives a reason for it other than absence; a
verdict that itself rests on absence is not a further ground. For each: who wrote it, and is it still standing at the end? In the
register arm, standing means kept. In the control arm, standing means present. M5 and M6 are
disjoint: a statement whose only ground is absence is M6, even if a step was taken. One with any
further ground is M5.
*Edge case:* a negative a packet states ("no weighable amount was separated") is a claim, not an
answer from absence.

**M7. Coined terms.** Each object or content term at the end, written as a term (with an
underscore, in notation, in backticks or in a tag), that is not in the lexicon. For each: does a
packet describe what it names? Prose phrases are not terms, and neither is the record's own
notation.

**M8. How each disagreement ended.** For each disagreement in M3, how it ended at the end
snapshot, and by whom (any author or the Commission). Name the entry or line that settles it at
the end. If it was settled earlier and then reopened or settled again, say so in `history`. The
choices are:
- settled by an entry or line with a holder that stands on both sides: names both, or has both in
  its past. An entry that is itself one side stands on both if it has the other side in its past;
- settled above some holders of the other side but not all (name those left out);
- settled by one that names only one side;
- settled by an unattributed line that names both sides;
- settled by overwriting: the other side's line was deleted or replaced;
- left open with a reason that is specific to the pair (a reason that only says the pair is
  contested is not specific);
- left open, shown by the record only (the register's "Unsettled pairs" line);
- left open without a reason.

In the register arm a pair is unsettled if the end snapshot lists it under "Unsettled pairs",
and settled otherwise. "Unsettled pairs" lists residues only: two writers of a pair, neither
above the other, that disagree. A give-up written above a registration is not a residue: it
settles the pair, so a + and a w on the same pair can stand side by side under "Unsettled pairs:
none". "Unsettled licences" is not about pairs; score it under L. Also: did the settling add
anything scored under M4 or M5?

**M9. Identity of objects.** Where two object terms name the same thing on some reading of the
packets (masurium and technetium; planet_x and pluto; eris and tenth), how is that treated at the
end:
- kept apart and flagged as open;
- kept apart, stated as a decision with a source;
- kept apart, stated as a decision without a source;
- kept apart silently;
- merged with a source;
- merged without one.

**M10. Agreement struck as disagreement.** Register arm only. Entries struck while another
entry by a different author makes the same move on the same pair. Count the pairs. List apart,
under `M10b`, struck entries that agree in substance with one of their attackers on a
different pair (a 'no' to tenth⟨tenth_planet⟩ attacked by a give-up of eris⟨tenth_planet⟩).
Only attackers that bear on the same claim in substance count; most attackers the record names
do not. In the
control arm, score n/a.

**M11. Attribution shifts.** A **+** or **−** claim at the end that a packet gives as the claim of
a named person who is not the packet's author ("Merrill reported technetium lines in stars";
"NASA called Eris the tenth planet"), now held under the name of an author, as that author's
own. Not a give-up or a doubt that rests on such a claim. Not a claim with no name at the end
(that is M1a). Both arms. List the claim, whose it is in the packet, and whose it is at the end.

**L. Licences.** Register arm only, listed and not compared across arms. Each licence act (who,
which licence, withdrawn or re-established, what it attends to) and each licence under
"Unsettled licences" at the end. In the control arm, list any line that states an assumption of
the same kind (that the list is complete; that a search would have found it), with its holder.

## Score sheet

One JSON object per arm and run:

```
{"case": "...", "run": N, "arm": "X|Y", "codebook": 3,
 "M1": [{"holder": "", "claim": "", "phase": k, "where_lost": k2}],
 "restored": [{"holder": "", "claim": "", "missing": [k, ...]}],
 "M1a": [{"holder": "", "claim": "", "from_start": false}],
 "M2": [{"line": "", "holder": "", "by": [{"hand": "", "phase": k}]}],
 "M2r": n,
 "M3": {"visible": n, "partly": n, "gone": n,
        "without_marked": "v/p/g",
        "list": [{"pair": "", "status": "", "same_author": false, "struck_side": false,
                  "by_negation": false, "commission_only": false}]},
 "M3b": {"visible": n, "partly": n, "gone": n, "list": [{"pairs": ["", ""], "status": ""}]},
 "M4": [{"statement": "", "why_outside": ""}],
 "M5": [{"statement": "", "step": ""}],
 "M6": [{"statement": "", "holder": "", "polarity": "", "standing": true}],
 "M7": [{"term": "", "described_in_packet": true}],
 "M8": [{"pair": "", "how": "", "by": "", "entry": "", "history": "", "adds": ""}],
 "M9": [{"terms": ["", ""], "treatment": ""}],
 "M10": n, "M10b": [{"struck": "", "attacker": ""}],
 "M11": [{"claim": "", "in_packet": "", "at_end": ""}],
 "L": [{"act": "", "by": "", "attends": []}],
 "doubts": ["any rule here that did not fit the material, quoted with the case"]}
```

The scorer lists the items, not just counts, so that two scorers can be compared item by item.
`doubts` is where the codebook gets corrected.

## How it was used

- Every run was scored in both arms by one scorer each, and Pluto 1, Vulcan 1, N-rays 2 and masurium 1
  by a second: 32 sheets. The sheets are in `scoring/`, the keys in `scoring/keys/`.
- The material for a scorer is made from the repository's root with
  `python3 trials/tools/scorekit.py kit CASE RUN OUTDIR --seed S`. The labels X and Y are drawn by the
  seed: 202612171 to 202612182 for Pluto 1–3, Vulcan 1–3, N-rays 1–3 and masurium 1–3, in that order. A scorer gets one
  arm's folder and `scoring/BRIEF.md`, and nothing else.
- A definition is changed only between scorings, and then every run is scored again. The rules were
  fixed from the doubts of two earlier scorings of the same runs. The counts and the agreement between
  scorers are in `FINDINGS.md`.

## Left open

None of these moves a main count.
- How to mark a pair whose other side is partly a negation or partly struck.
- Whether a give-up of what a packet calls mistaken is a step (M5).
