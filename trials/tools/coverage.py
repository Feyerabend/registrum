# Replay every trial record through the server and count the situations it reached. Run from server/.
import json, sys, glob, os, collections
sys.path.insert(0, '.')
from registrum.service import Service
from registrum.core import RESIDUE
out = {}
for f in sorted(glob.glob('../trials/records/*.json')):
    n = os.path.basename(f)[:-5]
    d = json.load(open(f))
    s = Service()
    feats = collections.Counter()
    for k, spec in enumerate(d['specs']):
        r = s.act(dict(spec))
        if not r.get('recorded'):
            feats['replay failed'] += 1; continue
        kept, why = s.rec.effective()
        if s.rec.residue(kept): feats['residue at some point'] += 1
        for v in why.values():
            if 'same pair' in v: feats['concurrent give-ups'] += 1
            elif 'cascade' in v: feats['cascade'] += 1
            elif 'attacked' in v: feats['attacked'] += 1
            elif 'not stable' in v or 'depends on V' in v: feats['unstable/V'] += 1
    kept, why = s.rec.effective()
    feats['residue at end'] = len(s.rec.residue(kept))
    feats['struck at end'] = len(why)
    feats['why'] = '; '.join(f'{k}:{v[:70]}' for k, v in why.items())
    its = s.rec.items
    # a 'no' with a later register of same pair outside its past
    for i, it in enumerate(its):
        if it.act.kind == 'infer from absence':
            feats['no'] += 1
            for j in range(i+1, len(its)):
                if set(its[j].act.deposits) & set(it.act.presupposes_unregistered): feats['find after a no'] += 1
        if it.act.retracts is not None: feats['retract'] += 1
        if it.act.kind.startswith('uptake'): feats['uptake'] += 1
        if it.act.kind.startswith('notice'): feats['notice'] += 1
        if any('V' in str(b) for b in it.act.bears): feats['V bearing'] += 1
    objs = collections.defaultdict(set)
    for it in its:
        for (o, c) in it.act.deposits: objs[str(c)].add(o)
    feats['contents under 2+ objects'] = sum(1 for v in objs.values() if len(v) > 1)
    out[n] = feats
for n, f in out.items(): print(n, dict(f))
