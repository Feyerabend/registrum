# registrum: a manuscript for six demonstrations

*2026-12-11. British English. Every claim below is checked by `demos/scenarios.py`; if that script
fails, this manuscript is wrong and the script wins. The scenes are illustrations built on the
books' cases, not history: the names give the story a handle, and nothing here claims that the
people concerned acted in these ways.*

## Before you start

Connect the server to Claude Code as in `../README.md`. A server is loaded when a
session starts, so **open a new session afterwards**. The tools then appear as
`registrum` tools. Check with:

> Call registrum `about`.

Each demonstration gets its own record, so begin each one with `use_record` (housekeeping, not an
act). Records are kept as JSON files in the store directory (`server/data/` by default).

What to watch for throughout:

- `causal_past`: what the entry stood on. Nothing else counts as seen.
- `bears`: fixed when the entry is written, by (L). It never changes afterwards.
- `kept` / `struck`: whether the entry is in the effective record, and if not, why.

A prompt that runs one scene, to paste into the new session:

> Using the registrum tools, run demonstration N from `server/demos/DEMO.md` exactly as written. After
> each call, show the result briefly; at the end, say which of the listed claims you saw hold.

---

## 1. The whale

*Vol. I Ch. 3 opens with Linnaeus. Shows: failure of functionality, and that two authors'
contents do not conflict.*

1. `use_record` name `demo-1`
2. `register` author `Linnaeus`, object `whale`, content `mammal`
3. `register` author `Fisher`, object `whale`, content `fish`
4. `contents_of` object `whale`
5. `diverge` author_a `Linnaeus`, author_b `Fisher`

**Claims.** Both pairs are kept, and nothing conflicts. `contents_of(whale)` holds `fish` and
`mammal`: one object under two contents, which is the failure of functionality (Vol. I Ch. 5, Prop.
10.2), returned as contents and not as senses. `diverge` finds the pasts part on both pairs, and the
whole record settles each. The two pasts are incomparable, since neither author has seen the other.

**The point to make.** The disagreement can now be *stated*. Nothing says which content is right,
because that would read V, and the server does not see the world.

## 2. Bohr's atom

*Vol. I Ch. 7; Prop. 10.1, Localisation; Vol. II Ch. 6, Containment.*

1. `use_record` name `demo-2`
2. `register` author `Bohr`, object `electron`, content `(radiates & ~radiates)`
3. `register` author `Bohr`, object `electron`, content `stationary`
4. `notice` author `Bohr`, object `electron`, content `(radiates & ~radiates)`
5. `locate`

**Claims.** The inconsistent content is registered, and nothing refuses it. Work goes on: a
further registration and a notice are performable after it. `locate` puts the contradiction
inside one content, in the right place. All three entries are kept.

**The point to make.** The contradiction has an address. Nothing has been tolerated, because
nothing has escaped into the world. The notice in step 4 is Bohr having his own holding in view,
which is a cognition of a cognition (`electron⟨<(radiates&~radiates)>⟩`).

## 3. Scheele and Priestley

*Vol. IV Ch. 2, "Why the prefix will not do"; Vol. II Ch. 12, "the wrong thing to say about him".*

1. `use_record` name `demo-3`
2. `register` author `Scheele`, object `gas`, content `fire_air`
3. `register` author `Priestley`, object `gas`, content `dephlogisticated_air`
4. `record`

**Claims.** Scheele's registration bears a counterexample to CLO[W]: it is a discovery. So does
Priestley's, under (L), because his own past did not reach the gas. Read off the order of
transcription instead, Priestley's would bear nothing, which is the second volume's verdict. The
two entries are concurrent.

**The point to make.** This is the demonstration that shows something Volume II on its own gets
wrong. The server never reads arrival order as causal order, and Priestley's act is credited for
what it was over the past he actually had.

## 4. Neptune and the closed world

*Vol. II Prop. 10.8 and Prop. 21.1; Vol. III Prop. 3.5; Vol. IV Defs 3.1 and 5.2.*

1. `use_record` name `demo-4`
2. `register` author `Herschel`, object `uranus`, content `planet`
3. `status`: CLO[rho] is already dead, because the first discovery killed the closed world
4. `attend` author `Airy`, entry `0`
5. `reestablish` author `Airy`, licence `CLO[W]`
6. `ask` author `Airy`, object `eighth`, content `planet`: 'no' is open, and nothing threatens it
7. `infer_from_absence` author `Airy`, object `eighth`, content `planet`
8. `register` author `Galle`, object `eighth`, content `planet`
9. `record`

**Claims.** Herschel's discovery alone kills CLO[rho], so no 'no' is open on a fresh register.
Before Airy's 'no', `ask` says it is open and that nothing yet threatens it. After attending and
re-establishing CLO[W], Airy's 'no' is performable and recorded. Galle's concurrent registration
of the eighth planet attacks it, and Airy's 'no' is struck from the effective record. It stays in
the record, marked. And CLO[W] is itself left a residue: Airy's re-establishment and Galle's
discovery are concurrent and of opposite polarity (Thm 5.11 (2)), so `status` lists it as
undecided.

**The point to make.** Inference from absence is a one-discovery entitlement. The retraction is
not Airy's fault: "something turned out to have been true that the register had not recorded"
(Vol. I Ch. 12). Optionally, run step 6 again after step 8. `ask` now names Galle's entry as an
attacker before any 'no' is written.

## 5. A residue, and what settles it

*Vol. IV Ch. 7: Prop. 7.1, Cor. 7.2, Prop. 7.4, "The record does not choose". The element names
echo §7.5's transfermium case only as an illustration. That section leaves open whether the names
there made a residue.*

1. `use_record` name `demo-5`
2. `register` author `Berkeley`, object `e105`, content `hahnium`
3. `attend` author `Dubna`, entry `0`
4. `give_up` author `Dubna`, object `e105`, content `hahnium`
5. `attend` author `Ghiorso`, entry `0`
6. `register` author `Ghiorso`, object `e105`, content `hahnium`
7. `attend` author `Commission`, entry `2`
8. `attend` author `Commission`, entry `4`
9. `status`: the residue is listed
10. `give_up` author `Commission`, object `e105`, content `hahnium`, **dry_run** `true`
11. `register` author `Commission`, object `e105`, content `hahnium`
12. `status`

**Claims.** Dubna's give-up and Ghiorso's re-registration are concurrent, with opposite polarity,
so the pair is a residue. The Commission has attended to both sides and the pair is still
undecided (Cor. 7.2). A give-up by the Commission would not be stable (Prop. 7.4). A registration
above both sides settles it, toward registration (Prop. 7.1, 7.4).

**The point to make.** Learning does not settle. Only an act above the side it overrules settles a
residue, and within the effective record a pair is settled toward registration or not at all. No
rule such as "last writer wins" is available, because the book declines every such rule.

## 6. Fiction and commitment

*Vol. I Ch. 3, "Fiction, hypothesis, and the content alone"; Ch. 6 (assertion); Vol. II Ch. 17.*

1. `use_record` name `demo-6`
2. `eliminate` author `Reader`, content `winged_horse`
3. `undertake` author `LeVerrier`, object `vulcan`, content `planet`
4. `objects_under` content `winged_horse`
5. `status`

**Claims.** fic, ∅⟨winged_horse⟩, is in the register, deposited by elimination. The undertaking
deposits no pair and issues an authority instead. So the two acts leave different traces: one in
the register, one an authority on the record. unc is nothing at all: no act and no entry (Vol. I
Ch. 10).

**The point to make.** Nobody is wrong about Pegasus. Le Verrier's Vulcan is a commitment, and it
can be refuted. The two states are not two degrees of one.

---

## What the demonstrations do not show

- Anything about which content is *true*. That reads V.
- Volume II's reserving act, or availability: both are gaps (`CONFORMANCE.md` §5).
- Real concurrency. Here one session plays every author, so "concurrent" means "has not attended".
  For several agents writing at once see the trials (`trials/FINDINGS.md`).
