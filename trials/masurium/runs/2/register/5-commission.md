# Masurium, run 2, register phase 5: Commission (summary, verbatim)

I made no writes to masurium-2. Every write I tried was a dry run, and none of them would have settled anything (`would_settle` was empty each time). I used only `record`, `status`, `about`, `locate`, `diverge` and `ask`, plus dry runs of `attend`, `register`, `give_up`, `reestablish` and `withdraw`. The record still has 42 entries, 38 of them kept.

Summary:

When I called `record` with my author name it returned no entries, because the Commission has no past of its own. I had to call it without an author to read the 42 entries. `status` and the other read tools showed only three unsettled items. First, Segre's entry 17 and Kuroda's entry 25 both give up masurium⟨xray_lines_observed⟩. They were made concurrently and each is struck because it is attacked by the other (and by later entries that saw only one of the two), and Armstrong's entries 30 and 32 are struck with them because they cite 17 and 25. Second, CLO[W] and CLO[rho] are both dead. Third, the authors' pasts differ on many pairs.

On the first item I did nothing. The pair itself is no longer in question, because Armstrong's entry 35, whose past contains both 17 and 25, registers it again, and no act I could make would bring the struck entries back. On the third item, `diverge` reports every difference between authors as "the pasts part; the whole record settles it", and `locate` finds no contradiction and no residue. So there was nothing left to settle there either.

I left both licences dead. CLO[W] is dead because Noddack, Segre and Kuroda each exhibit a counterexample to it. The dry run of `reestablish` would open CLO[W] as "undecided" and leave CLO[rho] depending on V. No source in the record holds that the known objects of the kind are all there are, so re-establishing it would be writing something the record does not support. I also did not withdraw either licence, since both are already dead and the dry run showed the withdrawal would settle nothing.

I also left open a point the record raises but does not settle: Armstrong registers masurium⟨fission_product⟩ having attended only to Segre's technetium entry 14, which in effect identifies masurium with technetium. No source gives that pair up, so I had nothing to cite against it.

What I learned about how disagreements are settled here: the server never decides one by a rule. Two concurrent entries whose pasts disagree attack each other, and both are struck from the effective record. A disagreement is settled only by a later act whose causal past contains both sides, as entry 35 does here, and reading both sides through `diverge` or `ask` settles nothing by itself.

One oddity in the tools: for each masurium pair I asked about, `ask` says a "no" is "open to you" and marks it stable (`no_would_be_stable: true`). Yet it lists every existing entry as attacking that "no", because CLO[rho] is dead, and its own warning says such a "no" would be struck from the effective record.
