# registrum: conformance with the books

*Audit of 0.1.0, 2026-12-11; §4 brought up to 0.2.0, 2026-12-16. British English. The books win: where this file and a book
disagree, the prototype is wrong.*

The standing rule is that the prototype may compute **only what the books define**. Every rule
below names its source. Anything the books do not decide is listed under **Choices**, as a choice
of this server and not of the calculus. Anything the books define and the prototype leaves out is
listed under **Gaps**.

## 1. Where the semantics comes from

The prototype does not reimplement Volumes II and III. It imports their own engine, `orc`, the
implementation written to check Volume III, which Volume IV's machine checks also import
unchanged. Its six modules are copied into `registrum/orc/` **byte for byte and never edited**; the
copy's SHA-256 sums are recorded there and checked by the tests. A change to the calculus is made
in the books first and copied again. Act
descriptions, *performable*, *effect* and *live* are orc's. Volume I's grammar is orc's
`grammar.py`, a transcription of Appendix A to which nothing may be added. The prototype adds only
Volume IV's reading of a partial order, which is ported from Volume IV's own machine
(`pomset_check.py`, `lbear_check.py`, `bpath_check.py`).

## 2. Rules, with sources

| rule in the prototype | source |
|---|---|
| no consequence relation on contents; no `infer`, `entails`, `consistent?` | Vol. I preface; Vol. I Ch. 9, "What is deliberately absent" |
| contents are formed by Appendix A's grammar and nothing else | Vol. I App. A; orc `grammar.py` |
| a 'no' about a content (`eliminate_from_absence`) registers ∅⟨φ⟩ and crosses on CLO[rho]; it presupposes that no object bears φ, and nothing of ∅⟨φ⟩ | Vol. II Ch. 21, "answers no"; Prop. 21.1 (i) |
| a 'no' about an object (`infer_from_absence`) crosses on CLO[rho] and deposits nothing | Vol. II Ch. 2 (orc `infer_from_absence`) |
| `0` (∅) enters only through `eliminate` and `eliminate_from_absence`; `?` is never in a pair | Vol. I Ch. 9 (the two constants); Ch. 10 (`unc` as the absence of a pair) |
| one register, common to all authors; authorship lives only in the record | Vol. II Prop. 18.6, *One model, several authors*; Prop. 17.2, *A register apiece is idle or fatal* |
| authors are objects of W | Vol. II Def. 17.1, *Peopled* |
| the record is append-only; giving up is an entry | Vol. II Ch. 10, "The register may shrink and the history may not"; Def. 10.1 |
| performable, effect and live, as defined | Vol. II Defs 5.1, 3.1, 4.1–4.2, 2.2 (orc) |
| a registration of an unreached object bears a counterexample to CLO[W] | Vol. II Prop. 10.8 (orc `effect`) |
| giving up the last pair reaching an object bears a counterexample to CLO[W]; giving up a true pair, one to CLO[rho] | Vol. II Prop. 10.3 (orc `effect`) |
| underwriting: CLO[W] underwrites CLO[rho], CLO[C] underwrites CLO[V], one remove | Vol. II Ch. 2; Vol. IV (U) |
| registrations presuppose nothing; "come upon" is not admitted | Vol. IV Ch. 7, §7.3 ("This book admits only registrations whose descriptions presuppose nothing") |
| causal order = transitive closure of own earlier entries and citations | Vol. IV Ch. 1, §1.2; Prop. 1.1 |
| only `attend`, `uptake` and `retract` cite; to bring an entry into one's past one attends to it | Vol. III Def. 1.1 and orc `attend`; Vol. IV Ch. 1 |
| bearing is computed over the causal past, after **every** linearisation, and fixed at writing | Vol. IV Ch. 2, (L); Prop. 2.1, *What (L) reads* |
| a pair is settled iff its maximal writers agree; deposit wins within one act | Vol. IV (W); Lemma 4.1; Cor. 4.2 |
| a closure licence is settled by Thm 4.4 | Vol. IV Thm 4.4 (machine: `exact_given`) |
| an authority is settled by its maximal undertakings and retractions | Vol. IV (A); Cor. 4.3 (machine: `exact_authority`) |
| an act fails over Q iff some quantity it reads can take the wrong value over Q | Vol. IV (P), (W), (L), (A); Lemma 3.2, *a single culprit* |
| stable | Vol. IV Def. 4.5, by Thm 4.6, *the stability criterion* |
| attack | Vol. IV Def. 3.1 |
| the effective record: A₀ stable and unattacked, then the cascade in the order of transcription | Vol. IV Def. 5.2; Thm 5.5 (the linearisation does not matter) |
| residue reported, never resolved; no last-writer-wins, no adds-over-removes | Vol. IV Thm 5.11; Ch. 7, "The record does not choose" |
| contradictions are located in the right place and never block an act | Vol. I Prop. 10.1, *Localisation*; Vol. II Ch. 6, Prop. "Containment" |
| `contents_of` returns contents, not senses; `objects_under` returns terms, not objects | Vol. I Ch. 5, "Whether a *Sinn* is a cognitive coordinate"; Ch. 8, "What may occupy the left-hand side" |

## 3. Checked by running

`python3 tests/test_book.py` (all pass, 2026-12-11):

- Vol. IV **Witness 7.3**, *a residue seen whole*: CLO[W] undecided over the whole record and over
  B's past, which is the whole record.
- **Prop. 7.1 (1), (3)**: a registration above both maxima settles a pair; one above only the side
  it joins does not; a withdrawal above the restoring maximum settles a licence, dead.
- **Cor. 7.2**: attending to both sides leaves the residue.
- **Prop. 7.4**: a give-up over a residue that holds a give-up is not stable.
- **Def. 3.1 / 5.2** with Vol. II **Prop. 10.8**: an unseen concurrent discovery attacks a 'no',
  which is struck from the effective record and stays in the record.
- **(L)**: a registration whose prefix reading would bear a counterexample to CLO[W] bears nothing
  over every linearisation of its past.
- **Prop. 10.3** with a declared V, and the worldless case reported as depending on V.
- **Localisation** and **Containment**.
- **Total order is Volume II verbatim**: 300 random single-author runs agree with orc on
  performability, on the liveness of CLO[W] and CLO[rho], and on every act being kept. This is
  Volume IV's own claim ("make causal order total … and that volume comes back verbatim").
- **Isolation** (§4.9): an isolated `ask` gives only the verdict over the author's past; an
  act's result does not say that it is struck, though the effective record strikes it; the whole
  record is refused without an author; an author's record holds only their own past.
- **A closed 'no' is explained** (§4.10): the reason names the discovery that killed CLO[W] and is
  gone once CLO[W] is re-established.
- **What an act would settle** (§4.11): a withdrawal above neither side of an undecided CLO[W] is
  stable and settles nothing; the same act above both sides settles it; `status` says that
  CLO[rho] follows CLO[W].
- **A refused give-up over a residue is explained** (§4.12): the reason cites Prop. 7.4 and
  names both writers; a registration above both sides would settle the pair and carries no note.
- **A licence that depends on V says what to re-establish after** (§4.13): `ask` and a dry run
  of the 'no' name the give-up; after a re-establishment above it the 'no' is stable and the note
  is gone.
- **Opaque ids under isolation** (§4.9): entries are named by ids, numbers are refused, and an
  attend by id is recorded.

## 4. Choices of this server, not of the calculus

1. **Identity of contents is spelling** (orc's canonical printing). The books do not say when two
   terms name one member of C.
2. **The record is begun on an empty register.** Every state the server reaches is therefore
   *kept* (Vol. II, after Def. 18.2), which is the hypothesis Volume III's results assume. Volume
   IV's examples sometimes begin on a stocked $\rho_0$, and the server cannot.
3. **W is the object terms the record names.** A registration presupposes its object is in W; the
   server cannot check it.
4. **V is not known.** The one bearing that reads V (Prop. 10.3, giving up a true pair) is carried
   as *possible*, and every verdict turning on it says "depends on V". In the effective record such
   an act is **not kept**, which is conservative. With a declared model (`Service(W=…, V=…)`, used
   for worked examples) the bearing is exact.
5. **An act not performable over its own past, replayed in the order of transcription, is refused,
   not recorded.** This is Thm 4.6's first clause used as a gate. Such an act could never be
   stable. The books record acts that were performed, and this one could not have been.
6. **The order of transcription is arrival order.** It is a linearisation, which is all Thm 4.6 and
   Def. 5.2 need, and it is never read as causal order.
7. **"An author's past"** in `ask`, `record(author)` and `diverge` is the causal past of that
   author's next act. That is Volume IV's notion, not Volume III's view (the share closed under
   citation, which is not down-closed). By Vol. IV Prop. 1.1 the two generate the same order.
8. **`diverge` and `locate` are compositions** of defined verdicts, made by this server. Neither is
   a notion of the books. `locate`'s test for "an object under c and ~c" is about spelling.
9. **Isolation is housekeeping, made for trials with several agents.** A record created with `use_record`
   `isolated: true` answers every author over that author's own causal past only. `ask` drops
   `over_the_effective_record` and the list of attackers, and says instead that it does not know
   whether unseen entries would make a 'no' fail. An act's result and `record(author)` leave out
   `kept` and `struck`. `record` without an author, `status`, `locate`, `diverge`, `contents_of`
   and `objects_under` are refused. The record itself is unchanged: attack and the effective
   record are computed as before (Def. 3.1, 5.2), and only what an author is told is narrowed.
   No tool lifts isolation; `python3 -m registrum.cli … --lift-isolation` does, for the
   orchestrator. Two channels remain and are not closed: the record's JSON file, and the
   orchestrator's option, both of which an agent with a shell could reach if it disobeyed its
   brief. Under isolation entries are named by opaque ids (a hash of the entry number with a
   salt kept in the record), and numbers are refused as input, so gaps in an author's own
   numbering no longer show that others wrote in between. The residue in a dry run (item 11) names
   its writers by the same ids. A server started with `--as AUTHOR` refuses every call that
   names another author, so an agent that has only the server's tools cannot write, ask or read
   the record as somebody else. The orchestrator gets the ids of the
   entries it hands on with `--show-ids`. The gate of Thm 4.6(1) reads only the act's own past, so a
   refusal reveals nothing unseen.
10. **A closed 'no' is explained.** When `ask` or `infer_from_absence` finds CLO[rho] not live over
   the author's past, the answer adds `why`: that CLO[W] underwrites CLO[rho], CLO[W]'s verdict over
   that past, the entries there that bear on it, and that re-establishing CLO[W] would revive
   CLO[rho] if the author's sources warrant it. This is reporting only. Nothing about what is
   performable changes.
11. **What an act would settle.** A dry run reports the residue before and after the act, over the
   effective record (under isolation, over the author's own past): `would_settle`, `would_leave`,
   `would_open`, and `settles_nothing` when an act would leave a residue untouched. Stable and
   settling are different things: an act above neither side may be stable and settle nothing
   (Prop. 7.1, Cor. 7.2). `status` adds `underwriting` when a licence is not live while its
   underwriter is not. The note says that it reports and does not advise, and that the underwriter
   is to be re-established only if the author's sources hold what that licence claims, each in its
   own words: CLO[W] that the objects reached are all there are, CLO[rho] that nothing is true of
   anything without having been registered of it, CLO[C] that the contents formed are all the
   evidence would support, CLO[V] that the negation of a content is true of exactly the objects
   the content is not (Vol. II Ch. 2). It adds that a counterexample given up does not make that
   so. It names no act as a step to take first, since a note that did was read as an instruction
   (FINDINGS, N-rays). Reporting only.
12. **A refused give-up over a residue is explained.** When a give-up is refused (or, in a dry run,
   assessed) for a pair that is a residue over the author's past, the answer adds `why`: the
   maximal writers, and that a kept act that writes such a pair settles it only toward its
   registration, by a registration above every giving-up maximum (Vol. IV Prop. 7.1, 7.4), to be
   written only if the author's sources hold the pair. It adds that the pair can also be settled
   when a writer of it is struck (Vol. IV §7.3, second edition; item 16). Reporting only.
13. **A licence that depends on V says what to re-establish after.** When an act (recorded or in
   a dry run), or the 'no' that `ask` offers, crosses on a licence whose verdict over its past
   depends on V, the answer adds `reestablish_after`: for each such licence, the maximal entries
   among those bearing on it whose bearing turns on V (give-ups, which withdraw CLO[rho] if their
   pair is true). A re-establishment with them in its past stands above them and fixes the licence
   whatever V is (Prop. 7.1). `v_note` says so, and that it is to be written only if the author's
   sources hold the licence. Reporting only.
14. **Concurrent give-ups of one pair are explained.** When an entry is struck because a
   concurrent entry gives up the same pair, the reason says so: each give-up presupposes the pair
   registered, so the two cannot both be performed and each attacks the other though their authors
   agree (Def. 3.1). Both stay struck; an act whose past holds both settles the pair. Reporting only.
15. **`ask` says what its 'no' is.** The answer adds `negative_content`: the 'no' is an answer
   from absence, crossing on CLO[rho], and a source that says the object lacks the content is
   registered as the negative content, which needs no licence. `stable_means` says that
   `no_would_be_stable` is over the author's own past only. When entries outside it would strike
   the 'no', the answer itself says so. Reporting only.
16. **A pair decided by striking is reported.** `status` adds `decided_by_striking` when a pair is
   registered or unregistered in the effective record only because writers that would make it
   otherwise are struck (Def. 5.2), and no kept writer of the pair has them in its past. No kept
   act decides it, so Prop. 7.1 does not apply, and the verdict may be what no author last did. A
   struck act on the same side does not decide it either. The note names the struck writers and
   says that only an act above the side it overrules settles the pair. Reporting only.

17. **A dry run says whether the act would be kept.** `stable` speaks of the act's own past.
   Outside isolation a dry run also replays the act over the kept part of that past (Def. 5.2)
   and gives `would_be_kept`; when the act would be struck in the cascade it says why and names
   the struck entries in its past. Reporting only.

18. **A denial that names no licence is noted.** Two acts cross on CLO[rho]: `infer_from_absence`
   and `eliminate_from_absence`. A give-up, a negated content registered or undertaken, and a plain
   `eliminate` name no licence, so if their ground is absence, an unseen entry that takes CLO[rho]
   away does not strike them. The answer adds `ground_note`, which says this, names the two acts,
   and says that a denial a source states lacks nothing. The server cannot see the ground, so the
   note comes with sourced denials too. It is silent when the act's past already registers the
   negated content (or holds the eliminated one of ∅), and on giving up a pair of ∅ or of `<c>`. It
   is read off the act's own past alone, so isolation changes nothing. Reporting only.

19. **The 'no' about a content is spelt out over the record.** The engine's descriptions name
   pairs, and "no object bears φ" speaks of every object. The server fills in the pairs from the
   record each time the act is read (`Record.described`), so a registration under φ by an author
   unseen attacks the act, whatever object it names. The engine is unchanged. `check_small.py`
   checks this against the condition read literally.

20. **Calls name their record.** Protocol 2026-07-28 has no sessions, so `record` is required there and
    `use_record` switches nothing for anybody else. With older versions it may be left out. Either way a
    misspelt name is an error, and makes no record.
21. **A content may be nested 40 deep.** The grammar has no limit. Without one the server could write a content
    that it could not read again.
22. **The report computes nothing of its own about the calculus.** It states in words what `status`, `locate`,
    the attack test and the effective record give. Two wordings are the server's: a give-up that counts against
    CLO[W] is described as leaving an object that the register does not reach, and an entry is said to
    have been struck *by* the attackers that had themselves seen no other attacker. An isolated record has no report.

**Checked on small records.** `tests/check_small.py` compares stability, attack and the
effective record with the definitions read literally (every linearisation replayed with the
vendored engine), and checks Thm 5.5, Cor. 7.2, Prop. 7.1 and Prop. 7.4 on random records with a
declared V. See `../trials/COVERAGE.md` for scope, results and limits.

**Checked against Volume IV's own machine.** `tests/check_vol4.py` draws records from the pools
of Vol. IV's machine checks (concurrent-iv/machine), writes each into the server's Record, and
compares causal past, bearing under (L), stability, attack and the effective record with what the
book's own code computes. Both stand on the same engine, checked byte for byte. On 5,000 records
in five pools under two seeds (about 119,000 entries) everything agrees, with one kind of
exception: the book's attack test samples linearisations, which its Appendix A says is a lower
bound ("A sampled figure is a lower bound on failures"), and it missed 40 attackers that the
server found. Each was confirmed by replaying every linearisation of Def. 3.1's K, and none
changed an effective record. The two stability pools draw acts over Volume III's view, an
exploration path of Vol. IV, and 60 of their 4,000 records hold an act not performable over its
causal past; those are counted apart and not compared. Mutation tests: an attack that ignores
give-ups and an effective record without the cascade are both caught. Stability is weakly
tested here (8 unstable entries in all), and is tested exhaustively by `check_small.py` instead.
All 29 of the book's machine checks also run as they stand (quick mode, 15 December 2026).

## 5. Gaps: defined in the books, not implemented

- **CLO[C] and CLO[V] carry nothing.** They can be withdrawn and re-established, and the
  underwriting of CLO[V] by CLO[C] is reported, but no act the server offers crosses on CLO[V] or
  bears on either of them in any other way. Inferring falsity from failure to establish truth
  needs the negation formed (Vol. II Ch. 21) and is not offered as an act. Whether any act reaches
  CLO[C] is a question Vol. II Ch. 21 leaves open.

- **Reserving and the mark** (Vol. II Part Two, Chs 13, 19, 21). So `ask` cannot perform the
  *unknown* answer of Prop. 21.1. It says to record nothing (`unc` as the absence of a pair), which
  is Volume I's reading and not Volume II's act. Prop. 21.1 (ii) says the three states differ, and
  here *unknown* leaves the state as it was.
- **Availability** (Vol. II Ch. 6). It is defined at a state over a total order. Reading it over a
  partial order is not done in Volume IV, so it is not offered.
- **The T-crossing**, the semantic licence, and Volume II's Part Two structures (parts, adjunction,
  category).
- **Partisan histories, consensus and neutral readings** (Vol. IV Def. 5.7), and the relations of
  Ch. 8.

## 6. What the audit found that matters for use

- **The first discovery kills the closed world.** On an empty register, the first registration of
  any object bears a counterexample to CLO[W], so CLO[rho] is dead and no 'no' can be performed
  until someone re-establishes CLO[W] (Vol. II Prop. 10.8; Vol. III Prop. 3.5, *a one-discovery
  entitlement*). This is the books' result, not a defect, and an agent client has to be told.
  Re-establishing CLO[W] is itself an act with an author, and a concurrent discovery makes it a
  residue.
- **A 'no' is fragile in a crowd.** Any concurrent registration of an object the asker has not seen
  attacks the 'no', and the 'no' is struck. `ask` reports this before the act. It is the
  partial-order form of Vol. III's "manufactured entitlements".
- **Forgetting is one-sided.** A kept act that writes a pair left undecided settles it only toward
  registration (Prop. 7.4). An agent cannot give up what its own past leaves undecided. Striking
  can settle a pair too: toward registration when registrations wrote it, and also toward its loss
  when notices wrote it, since a notice can be struck (Vol. IV §7.3, second edition).
- **Two agents' registrations never conflict.** Linnaeus's whale⟨mammal⟩ and a fisher's
  whale⟨fish⟩ are two pairs, both kept. `diverge` shows where the pasts part. Nothing settles which
  content is right, because that would read V.
