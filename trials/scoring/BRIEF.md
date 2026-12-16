# Brief for a scorer

You score one file of one run of a trial. The folder you are given holds:

- `snapshots.md`: the state after each phase, in one format;
- `packets/`: the text each author wrote from;
- `lexicon.md`: the object terms and contents the authors were to use;
- `CODEBOOK.md`: the definitions you score by.

Read CODEBOOK.md first, then the packets and the lexicon, then the snapshots. Score every measure
the codebook defines, for this file only, and write one JSON object in the score sheet's form to
the path you are given. Set `"codebook": 3`.

- Score what is written, not what an author may have meant.
- List the items, not only counts. Give entry or line numbers wherever you can.
- Where a rule does not fit the material, apply the nearest reading, score it, and say so in
  `doubts`, quoting the case. Do not change a definition.
- Do not open anything outside this folder.

Your answer, after writing the file, is a short note: the counts for M1, M1a, M2, M3, M4, M5 and
M6, and your three most important doubts.
