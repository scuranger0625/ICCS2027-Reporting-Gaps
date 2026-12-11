"""Saved-input verification independent of timing; does not alter raw evidence."""
from pathlib import Path
import csv,json,hashlib,collections
import numpy as np
import networkx as nx
from investigation import generate,adjacency,hops,weighted,POLICIES

D=Path(__file__).parent/'investigation_results'
assert (D/'COMPLETE.json').exists()
env=json.loads((D/'environment.json').read_text())
assert env['source_sha256']==hashlib.sha256((D.parent/'investigation.py').read_bytes()).hexdigest()
rows=list(csv.DictReader((D/'raw.csv').open()));assert len(rows)==155520
keys=set();pairs=collections.defaultdict(dict)
for r in rows:
 key=tuple(r[k] for k in ['accounts','motif','gap','trial','horizon','policy','mode','method','budget'])
 assert key not in keys;keys.add(key)
 v=int(r['visible_target']);a=int(r['reachable_target']);t=int(r['retrieved_target']);b=int(r['budget']);c=int(r['candidates'])
 assert 0<=a<=v<=8 and 0<=t<=min(v,b,c)
 assert float(r['retrieval_recall'])==t/8
 assert abs(float(r['retrieval_precision'])-(t/min(b,c) if c else 0))<1e-12
 if r['method'] in ('hop','gap_cost'):assert t<=a
 if r['policy']=='full':assert a==v==8
 if r['method']=='hop' and b==50:pairs[key[:6]][r['mode']]=a
assert all(x['induced']<=x['rebuild'] for x in pairs.values())
count=0;oracle=0
for f in sorted((D/'inputs').glob('*.npz')):
 head,tail=f.stem.rsplit('_g',1);account,motif=head.split('_',1);gap,trial=tail.split('_t');ac=int(account[1:]);gap=int(gap);trial=int(trial)
 z=np.load(f);new=generate(20000,ac,731000+trial,motif,gap)
 for name,a in zip(['sender','receiver','amount','bank','motif_events','report_uniform'],new):assert np.array_equal(z[name],a)
 count+=1
 if trial!=0:continue
 s,r,_,bank,ts,u=new;seed=int(ts[0]);ids=np.arange(len(s));local=(bank[s]==0)|(bank[r]==0)
 full,_,_=adjacency(s,r,np.ones(len(s),dtype=bool));rf=set(hops(full,seed))
 for policy,(coverage,delay) in POLICIES.items():
  vis=local|((u<coverage)&(ids+delay<=19999));vis[seed]=True
  a,_,_=adjacency(s,r,vis);g=nx.DiGraph();g.add_nodes_from(np.where(vis)[0])
  for q,vs in enumerate(a):
   for v in vs:g.add_edge(q,v,weight=(v-q).bit_length())
  hd=hops(a,seed);wd=weighted(a,seed)
  assert hd==nx.single_source_shortest_path_length(g,seed)
  assert wd==nx.single_source_dijkstra_path_length(g,seed)
  assert set(hd)<=rf&set(np.where(vis)[0])
  # Dense all-later-same-account graph oracle: reachable closure is invariant
  # when consecutive visible links replace all pairwise chronological links.
  participants=collections.defaultdict(list)
  for q in np.where(vis)[0]:
   participants[int(s[q])].append(int(q));participants[int(r[q])].append(int(q))
  dense=nx.DiGraph();dense.add_nodes_from(np.where(vis)[0])
  for events in participants.values():
   for j,q in enumerate(events):dense.add_edges_from((q,v) for v in events[j+1:])
  assert set(hd)==nx.descendants(dense,seed)|{seed}
  oracle+=1
assert count==540
result={'passed':True,'rows_checked':len(rows),'inputs_regenerated_exactly':count,'saved_graph_oracle_checks':oracle,'source_sha256':env['source_sha256'],'dense_temporal_closure_checked':True}
(D/'verification.json').write_text(json.dumps(result,indent=2));print(result)
