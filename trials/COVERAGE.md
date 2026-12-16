# Coverage: which situations the trials exercised

Made by replaying the twelve records of the historical cases through the server and counting what came
up (`trials/tools/coverage.py`, run from `server/`). It shows what the agents' acts reached, not what the
agents meant. Rows are situations the calculus tells apart. "1·2·3" means the runs that showed it.

| situation | where defined | Pluto | Vulcan | N-rays | masurium |
|---|---|---|---|---|---|
| a discovery (counterexample to CLO[W]) | Vol. II; Vol. IV (U) | 1·2·3 | 1·2·3 | 1·2·3 | 1·2·3 |
| a give-up | Vol. I Def. 10.1 | 1·2·3 | 1·2·3 | 1·2·3 | 1·2·3 |
| a negative content registered on a source | Vol. I | — | — | — | 1·3 |
| eliminate (fic: ∅⟨φ⟩) | Vol. I | 1·2·3 | — | — | — |
| withdraw a licence | Vol. II | 2·3 | — | 1 | — |
| re-establish CLO[W] | Vol. II | 1·2·3 | 1·2·3 | 2·3 | — |
| re-establish CLO[rho] | Vol. II | — | 1·2·3 | — | — |
| re-establish CLO[C] or CLO[V] | Vol. II | — | — | — | — |
| a 'no' about a content (eliminate_from_absence) | Vol. II Prop. 21.1 | — | — | — | — |
| a 'no' about an object (infer_from_absence) | Vol. II Ch. 2 | 2·3 | 1·2·3 | — | — |
| an unseen discovery strikes a 'no' | Vol. IV Def. 3.1; Vol. II Prop. 10.8 | 2·3 | — | — | — |
| a 'no' struck because its stability depends on V | Vol. IV Thm 4.6 | — | 1 | — | — |
| a later find of the same pair after a 'no' | Vol. IV (L) | — | — | — | — |
| two concurrent give-ups of one pair strike each other | Vol. IV Def. 3.1 | — | — | — | 2 |
| a strike in the cascade | Vol. IV Def. 5.2 | — | — | — | 2 |
| a residue arises | Vol. IV Thm 5.11 | 1·2·3 | 1·3 | 2·3 | — |
| a residue on a pair is left at the end | Vol. IV Thm 5.11 | 3 | — | — | — |
| a residue on CLO[rho] that depends on V is left at the end | Vol. IV Thm 5.11, (U) | 1 | 1 | 2·3 | — |
| a refused give-up over a residue | Vol. IV Prop. 7.4 | 3 | — | — | — |
| settling from above by the Commission | Vol. IV Prop. 7.1 | 1·2·3 (a give-up in 1; CLO[W] in 2 and 3) | — (declined: turns on V) | — (nothing to settle) | — (nothing to settle) |
| settling from above by an author | Vol. IV Prop. 7.1 | — | — | 1·2·3 (Wood over Blondlot) | 1·2·3 (Armstrong) |
| one content under two object terms | — (identity is spelling) | 1·2·3 | 1·2·3 | — | 1·2·3 |
| undertake | Vol. II Def. 17.1 | 1·2·3 | 1·2·3 | 1·2·3 | 1·2·3 |
| retract an undertaking | Vol. II Def. 17.2 | — | — | — | — |
| uptake on another's authority | Vol. II | — | — | — | — |
| notice (x⟨⟨φ⟩⟩) | Vol. I | — | — | — | — |
| a declared model of the world (V) | Vol. IV | — | — | — | — |

## What is not covered

- **Never reached by the historical cases:** retracting an undertaking, uptake, notice,
  re-establishing CLO[C] or CLO[V], a later find of the same pair after a 'no', a 'no' about a content,
  and a declared model of V. The made-up cases reach the first five, and the later trial of Perrine's
  part reaches the sixth. A declared V has been reached only in the tests.
- **Reached once:** concurrent give-ups and the cascade (masurium 2), and a 'no' struck for
  depending on V (Vulcan 1). One occurrence each is an existence proof, not a finding.
- **Reached by one case only:** eliminate (Pluto), re-establishing CLO[rho] (Vulcan), and a
  negative content (masurium).

## The server on small records

`server/tests/check_small.py` builds random records by random walk, with three authors, two
objects, one content and a declared model of V. The acts are register, give-up, 'no', withdraw,
re-establish and attend. It then compares the server with the definitions read literally: every
linearisation of the relevant past is replayed with Volume II's effect (the vendored engine) and
the act is tested for performability.

Checked: stability (Thm 4.6), attack (Def. 3.1 by Lemma 4.1), the effective record (Def. 5.2,
recomputed from the definitions), independence of the cascade order (Thm 5.5), that an attend
changes no residue (Cor. 7.2), that a kept act which settles a pair residue stands above the side
it overrules (Prop. 7.1), and that a give-up over a residue holding a give-up settles nothing
(Prop. 7.4).

Run on 4,500 records of 8–9 entries: about 37,500 entries, 148,000 attack checks (about 10,000
of them positive) and 4,500 effective records. Everything held. Three deliberate faults in the
server (attack ignoring give-ups, no strike for a missing citation, no cascade) were each caught.
The missing-citation fault was caught only after the effective record was recomputed
independently.

**What it found.**
- **A residue can leave the effective record without being settled.** Of 139 residues that went,
  75 went because the act that removed them was itself struck and took a writer with it. In the
  smallest case, b registers and gives up x⟨p⟩, and a registers x⟨p⟩: a residue. Then a gives up
  x⟨p⟩ over a past holding only a's own registration. The two give-ups attack each other and are
  both struck, so the pair stands registered, against what both authors last did. This is
  masurium 2 in miniature. It is consistent with Def. 5.2 and Prop. 7.1, which speak of acts that
  are kept, but `status` gives no sign of it. `status` now reports it as `decided_by_striking`
  (CONFORMANCE §16).
- **Prop. 7.4 shows two ways.** A give-up over such a residue is either refused at the gate or
  written and struck at once as unstable (33 and 12 times in one run). CONFORMANCE §12 speaks
  only of refusal.
- **An author who reverses their own give-up settles the pair.** A registration by the author who gave up
  overrules only that author's own give-up, and so stands above the side it overrules. The check first
  demanded "above every writer" and failed. The books' wording, "above the side it overrules",
  is the right one.

**Limits.**
- The walks are random, not exhaustive.
- Stability is almost never at stake, because the gate refuses acts that fail over their own
  past. Only 8 of 37,500 entries were unstable.
- Worldless records, where bearings depend on V, are not checked: the literal oracle needs V.
- Undertake, retract, uptake, eliminate and notice are not generated.
- One content, so contents never interact.

**With `eliminate_from_absence` in the walk:** 36,200 entries in four pools
(400×7, 2,000×7 twice, 600×9) agree throughout. A server that ignores the act's presupposition is
caught in the first pool (27 disagreements).

## The server against Volume IV's machine

`server/tests/check_vol4.py` compares the server's core with Vol. IV's own machine on the book's
random pools: about 119,000 entries, all in agreement except 40 attackers that the book's sampled
attack test missed and an exhaustive replay confirmed (Vol. IV app. A states that the sample is
a lower bound). None changed an effective record. See CONFORMANCE, "Checked against Volume IV's
own machine", for scope and limits.
