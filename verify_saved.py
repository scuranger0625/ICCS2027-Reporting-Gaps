"""Verify archived row coverage and deterministic regeneration of selected inputs."""
import csv,json,hashlib
from pathlib import Path
import numpy as np
from benchmark import generate,setup
p=Path(__file__).resolve().parent/'results'
rows=list(csv.DictReader((p/'raw.csv').open()));design=json.loads((p/'design.json').read_text())
assert (p/'COMPLETE.json').exists()
assert len(rows)==8*sum(x[1] for x in design)==2240
assert len(list((p/'inputs').glob('*.npz')))==280
env=json.loads((p/'environment.json').read_text())
assert hashlib.sha256((p.parent/'benchmark.py').read_bytes()).hexdigest()==env['source_sha256']
for n,reps,cross in design:
 for trial in range(reps):
  rs=[r for r in rows if int(r['n'])==n and float(r['cross'])==cross and int(r['trial'])==trial]
  assert len(rs)==8 and len({r['method'] for r in rs})==8
  assert all(float(r['seconds'])>0 for r in rs)
tested=[]
for n,trial,cross in [(2000,0,.5),(20000,199,.5),(100000,19,.5),(20000,19,.1),(20000,19,.9)]:
 seed=20261116+trial;data=np.load(p/'inputs'/f'n{n}_p{cross}_s{seed}.npz')
 generated=generate(n,seed,cross)
 for k,a in zip(['sender','receiver','amount','bank','edges','seeds'],generated):assert np.array_equal(data[k],a),k
 G,m=setup(n,[tuple(map(int,x)) for x in data['edges']],data['seeds'])
 assert m['WCC_UF']()==m['WCC_BFS']()==m['WCC_DFS']()
 assert m['Reach_BFS']()==m['Reach_DFS']()==set(m['Cost_Dijkstra']())
 assert m['Cost_Dijkstra']()==m['Cost_BellmanFord']()==m['Cost_Topological']()
 tested.append({'n':n,'trial':trial,'cross':cross})
report={'rows':len(rows),'graphs':280,'source_hash_matches':True,'regenerated_inputs_match':tested,'passed':True}
(p/'verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
