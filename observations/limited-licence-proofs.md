# The limited licence: what can be proved

*16 December 2026. An observation outside the four volumes, beside `limited-licence.md`. It corrects
nothing in them and is not part of the server. Checked by `limited_licence_proofs.py`.*

**Result.** Volume IV's theorems on the effective record hold when the licences CLO[φ] are added,
one for each content φ. Comparing entries two by two is enough; every order of the effective record
is a history; there is one effective record; and what it leaves open is settled as Volume IV says. The
proofs are Volume IV's own, with one case added to one lemma. The reason is simple: those proofs use
of a licence only that its last writer fixes its value, and that what an entry bears on is fixed when
the entry is written. CLO[φ] has both properties, and no underwriter, so it behaves like a pair.

The proofs do not say that the licence is wanted, or what it should be live by default. See the end.

## 1. Definitions

φ is a content in C. (For ⟨φ⟩, which a notice deposits, no licence is defined.) An entry bears on
CLO[φ] in one of these ways:

- it *restores*, if it is a claim of CLO[φ];
- it *withdraws*, if it is a withdrawal of CLO[φ]; or if it registers some x⟨φ⟩, x in W, that is
  unregistered after every linearisation of the entry's own past; or if it gives up x⟨φ⟩ where φ is
  true of x.

By (L), bearings are fixed at writing. CLO[φ] has no underwriter and underwrites nothing.

**(D)** CLO[φ] is live after a replay just when some entry replayed bears on it and the last that
does restores it.

(D) takes the place of the default in Vol. II Def. 2.2, which that definition does not extend to a
licence added later. It has the form of Def. 17.2, authority.

Two acts cross on it. "x is not φ" reads CLO[φ], live, and the pair (x, φ), unregistered. "Nothing is
φ" reads CLO[φ], live, and (w, φ), unregistered, for every w in W. Claims and withdrawals read nothing
but what they cite. All other acts, and the broad licences, are as in the volumes.

"Nothing is φ" may read infinitely many pairs if W is infinite, where Vol. IV §3.1 says finitely many.
That does no harm. A record has finitely many entries, so all but finitely many of the pairs have no
writer and keep their first value throughout.

## 2. What the 'no' is worth

**Proposition 1.** Every answer "x is not φ", given for each x with (x, φ) unregistered, is right if and
only if CLO[φ] is true. CLO[ρ] is true if and only if CLO[φ] is true for every φ.

*Proof.* All the answers are right just when no x with (x, φ) unregistered lies in V(φ), that is, when
everything φ is true of is registered under φ. That is CLO[φ]. CLO[ρ] says the same of all contents. ∎

So CLO[φ] is the weakest assumption on which every such answer is right. This replaces the test on
4,096 models with a proof for all models.

## 3. The lemma that changes

Call a quantity a *switch* when (i) it has a set of writers, each with one of two polarities fixed at
writing, and (ii) after any replay its value is that of its last writer, or a fixed default if none has
been replayed. By (W) a pair is a switch. By (L) and (D), CLO[φ] is a switch with default dead.

**Lemma 2** (Vol. IV Cor. 4.2 and Thm 4.4, for CLO[φ]). Let Q be down-closed, or any finite set with the
order it inherits. Some linearisation of Q leaves CLO[φ] live just when a maximal bearer in Q restores.
Some linearisation leaves it dead just when Q has no bearer or a maximal one withdraws. So it is settled
unless its maximal bearers are of both polarities.

*Proof.* By Vol. IV Lemma 4.1 the possible last bearers are the maximal ones. Apply (D). ∎

There is no cycle condition as in Thm 4.4 (2), since the chain has one member.

**Lemma 3** (Vol. IV Lemma 3.2, a single culprit). The lemma holds as stated when f may also read CLO[φ].

*Proof.* Let f be performable after ↓f in the order of transcription and fail after a linearisation π of
P ⊇ ↓f. Some quantity f reads has the wrong value after π. If it is not a CLO[φ], Volume IV's proof
applies. If it is, it is dead after π. It had a bearer in ↓f, since otherwise it would have been dead
there too, by (D), and f would have failed. So it has a bearer in P, and its last one under π, z,
withdraws. Wherever z comes last among the bearers in a down-closed Q with z ∈ Q ⊆ P, the licence is
dead and f fails. ∎

This is the only place where (D) matters, and the added step is the one Volume IV already takes for an
authority with no undertaking.

## 4. The theorems

**Theorem 4** (as Vol. IV Thms 4.6, 5.1, 5.3, 5.5). Let the acts of a record be those of Volume IV
together with the acts of §1. Then:

1. f is stable just when it is performable in the order of transcription and everything it reads is
   settled over ↓f.
2. f is performable after every linearisation of the record preceding it just when it is stable and no
   entry attacks it.
3. Every linearisation of the effective record is a history.
4. There is exactly one set that satisfies the condition of Thm 5.5, and it is the effective record.

*Proof.* (1) Volume IV's proof uses only that an act is performable just when everything it reads has its
one required value.

(2) Let f fail after the down-closed set P placed before it. If it fails already after ↓f as transcribed,
it is not stable. Otherwise Lemma 3 gives a quantity x and a writer z of it, last in P under that order, so maximal in P. If
z ⊏ f, then z is maximal among the writers in ↓f, some linearisation of ↓f puts it last (Lemma 4.1), f
fails there, and f is not stable. Otherwise z ∥ f, since z precedes f. In K(z, f) = ↓f ∪ ↓z ∪ {z}, z is
maximal among the writers: a writer above z would lie in ↓f, which would put z in ↓f, or below z. So
some linearisation puts z last. K(z, f) is down-closed and lies in P, since P holds z and ↓f and is
down-closed. So Lemma 3 applies to it, f fails there, and z attacks f. Conversely, each linearisation of ↓f or
K(e, f) extends to one of the whole record.

(3) Let f in A fail after a prefix P of a linearisation of A. What f cites is in A, by the cascade, and
so in P. f is performable after every linearisation of ↓f ∩ A, so Lemma 3 applies within A and gives z
maximal in P. If z ⊏ f, f fails after some linearisation of ↓f ∩ A, against the definition of A. If
z ∥ f, then z is maximal among the writers in K(z, f), by the argument in (2), which does not need the
other writers to be in A. K(z, f) is taken in the whole record and need not lie in P, as the lemma asks,
but the lemma's reason does not depend on that: whatever set is replayed, if z comes last among the
writers of its quantity, it fixes the value or kills the licence, and f fails. So z attacks f, and f is not in A₀.

(4) Volume IV's proof uses only that the record is finite and that f is judged on ↓f ∩ S. ∎

Nothing in (2) to (4) asks what the quantities are. They hold for any family of switches added to the
calculus, if each act requires one value of each switch it reads, and if what an entry writes is fixed
when it is written.

**Theorem 5** (the residue, as Thm 5.11). Two linearisations of the effective record can also differ on
CLO[φ], just when its maximal bearers there include a claim and a withdrawing entry. No kept act rests
on a licence so left open.

*Proof.* Lemma 2. For the last sentence, as Cor. 5.12. ∎

So there are still two kinds of residue, a pair and a closure licence.

**Theorem 6** (as Props 7.1, 7.4, 7.5 and Cor. 7.2). Let CLO[φ] be unsettled over Q and let g be a new
entry with ↓g ⊆ Q.

1. If g bears on CLO[φ], it settles it, in its own sense, just when g lies above every maximal bearer of
   the other sense. If g does not bear on it, it stays unsettled.
2. If the past of g lies in the effective record and g claims CLO[φ] or withdraws it by name, g is kept.

*Proof.* (1) The maximal bearers after g are g and the old ones not below g. Apply Lemma 2. Without a
bearing they are unchanged. (2) g reads only its citations. As Prop. 7.4 (2). ∎

Claiming and withdrawing are symmetrical here. With CLO[ρ] they are not, since a claim of it leaves CLO[W]
as it was. It was this that made agents in the trials claim CLO[W] as well.

## 5. What is new

**Theorem 7** (only what is about φ can strike). Let f be a stable 'no' made on CLO[φ]. Then f is attacked
if and only if some entry concurrent with f withdraws CLO[φ] or deposits a pair that f reads. Every
attacker of f is such an entry or has one below it.

*Proof.* Let e attack f. As in Theorem 4 (2), with P = K(e, f), there is a culprit z, and z ∥ f since f is
stable. z is in ↓e ∪ {e}, because it is not in ↓f, and it has the polarity that makes f fail: it withdraws
CLO[φ] or deposits a pair f reads. Conversely, let z be such an entry. It is maximal among the writers of
its quantity in K(z, f), as in Theorem 4 (2). So some linearisation puts it last, and z attacks f. ∎

This is the property the sketch was made for. Under CLO[ρ] the corresponding entries include the first
registration of any object under any content.

**Proposition 8** (neither licence is the safer). There is a record in which an unseen entry strikes the
'no' made on CLO[ρ] and not the one made on CLO[φ], and a record in which it is the other way round.

*Proof.* Let ψ be a content other than φ, and y an object other than x. A claims CLO[φ] and answers that x is not φ, once on each licence. In the first record B, unseen,
registers y⟨ψ⟩, y reached by nothing: CLO[W] is withdrawn, CLO[φ] is not. In the second the register holds
y⟨ψ⟩ from the start and B, unseen, registers y⟨φ⟩: y was already reached, so CLO[W] and CLO[ρ] stand, but
CLO[φ] is withdrawn. Since y is not x, the pair is not one that either 'no' reads. ∎

**Proposition 9** (as Thm 2.6, with one shape fewer). Let (L) decide CLO[φ], with a verdict other than the
one that bearings read off the order of transcription give. Then either a claim is followed, above it, by
a registration that counts against the licence only over its own past (shape I), or the last bearer in
transcription counts against it only over the transcribed prefix (shape III). Shape II, hidden loss,
cannot occur.

*Proof.* Only a registration's bearing can differ between the two readings: a claim and a withdrawal by
name bear by what they are, and a give-up by whether the pair is true. And since (L) decides CLO[φ], its
verdict is the same after every linearisation, the order of transcription among them.

Suppose the licence is live by the prefix and dead under (L). By (D) the last bearer by the prefix is a
claim r. If no bearer under (L) lay above r, r would be maximal and the licence could be live. So some e
above r bears under (L). It comes after r in transcription and does not bear by the prefix, so it is a
registration of the kind described.

Suppose it is dead by the prefix and live under (L). Then some claim bears, under both readings, so the prefix has a last
bearer w, and w withdraws. If w withdrew under (L) too, the last bearer under (L) in transcription
would be w or an entry after it. It is not w, since the licence would then be dead. So it would be a claim
after w, and that claim would bear by the prefix too, after the last bearer there, which is impossible.
So w bears by the prefix only.

Shape II needs a licence that is live with nothing bearing on it, which (D) excludes. ∎

The last proposition is about what an author can tell from what they have seen. The *view* here is
the author's own earlier entries, what those cite, what the cited entries cite in turn, and so on, together
with the entries f cites (Vol. IV §6.1). ↓f can hold more, since the view follows another author's citations
but not that author's earlier entries. The author *knows* the verdict on CLO[φ] over ↓f when it is the same
whatever the entries of ↓f outside the view did to the licence: withdrew it, restored it, or neither (Vol. IV
Def. 6.2). What lies in view, and the order of ↓f, are held fixed.

**Proposition 10** (as Prop. 6.3). If CLO[φ] is settled over ↓f, the author of f knows its verdict just when
every entry of ↓f outside their view lies below one in view that bears on CLO[φ].

*Proof.* Volume IV's, with the licence without bearers counted as dead. Suppose every unseen entry lies
below a seen bearer. Then no unseen entry is a maximal bearer, whatever it did, and the maximal bearers are
those of the seen ones. So the verdict does not vary. If there are no seen bearers, there are no unseen
entries either, and the verdict is dead. Conversely, let an unseen g lie below no seen bearer, and let every
other unseen entry bear on nothing. If g bears, it is maximal. If it withdraws, the licence is not settled
live. If it restores, it is not settled dead. One of the two differs from the actual verdict. ∎

So an author who has seen nothing that bears on CLO[φ], but has unseen entries in their past, does not know
that the licence is dead. The proposition says nothing of entries concurrent with f.

## 6. What the machine checked

`limited_licence_proofs.py` compares each statement with a replay of every order. It computes all the
states an order can end in and does not use maximal writers for that. The records mix broad and limited
licences and start from registers that may hold something.

| statement | compared | differ |
|---|---|---|
| Lemma 2 | 278,600 | 0 |
| Theorem 4 (2) | 39,000 acts, 2,949 of which fail in some order | 0 |
| Theorem 4 (3) | 192,766 steps | 0 |
| Theorem 4 (4) | 3,000 records, every subset of the candidates | 0 |
| Theorem 6 | 99,044 acts added at 2,435 residues | 0 |
| Theorem 7 | 2,548 stable 'no's, 1,097 attacked | 0 |
| Proposition 9 | 7,015 verdicts; 19 of shape I, 7 of shape III | 0 |
| Proposition 10 | 38,860, with unseen entries in the past in 1,835 | 0 |

A third run of the checks makes the licence live before any claim. It is included in the numbers, except for
Proposition 9, which assumes (D). The theorems hold there too. When an assumption is dropped on purpose,
the checks fail, as they should: without attack, without stability, and with bearings recomputed in replay
instead of fixed by (L).

A check can refute a proof and cannot replace one. The proofs were written by the model that also
wrote the checks, and the author has gone through them. All but Propositions 9 and 10 also stand in
Appendix A of the full paper.

## 7. What the proofs do not give

1. **They do not choose the default.** With a licence live from the start, Lemma 2 and the theorems of §4
   hold as well. That CLO[φ] must be claimed is a choice, made because a source has to claim it. Only
   Proposition 9 depends on it.
2. **They do not choose the rule for withdrawal.** Any other rule fixed at writing would do. The open
   questions at the end of the sketch, about whose licence it is and what a give-up should do, are
   therefore questions of meaning, not of proof.
3. **They do not remove the costs.** The licence still hangs on spelling and can still be drawn to fit the
   answer. Theorem 7 states the gain and the cost at once: what is not spelled φ cannot strike.
4. **The answers stand and fall together only for one content.** With CLO[ρ], Volume II has them all fall at
   once. That is given up, and no proof can give it back.
5. **Not examined:** Vol. IV Ch. 8, the readings with refusal in Ch. 5, and reserving (Vol. II Ch. 16).
