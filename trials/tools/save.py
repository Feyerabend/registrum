"""Keep an agent's final summary, verbatim, with the run.

  python3 trials/tools/save.py CASE RUN register|control PHASE AUTHOR < summary.md

Writes trials/CASE/runs/RUN/KIND/PHASE-author.md. For the control it also keeps a copy of the
notes file as it stands, as notes-after-PHASE.md (several authors in one phase: the last call wins).
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))

case, run, kind, phase, author = sys.argv[1:6]
d = os.path.join(REPO, "trials", case, "runs", run, kind)
os.makedirs(d, exist_ok=True)
text = sys.stdin.read().strip() + "\n"
title = f"# {case.capitalize()}, run {run}, {kind} phase {phase}: {author} (summary, verbatim)\n\n"
open(os.path.join(d, f"{phase}-{author.lower()}.md"), "w", encoding="utf-8").write(title + text)
if kind == "control":
    shutil.copy(os.path.join(d, "notes.md"), os.path.join(d, f"notes-after-{phase}.md"))
print(os.path.join(d, f"{phase}-{author.lower()}.md"))
