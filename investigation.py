"""Seeded motif retrieval under missing and delayed cross-bank reports.
No automatic laundering classifier. All interventions/metrics fixed before this run.
"""
from pathlib import Path
import argparse,csv,json,hashlib,time,heapq,collections,platform,sys
import numpy as np
from benchmark import traversal

POLICIES={'local':(0,0),'full':(1,0),'half':(.5,0),'delay25':(1,25),'delay100':(1,100),'half_delay25':(.5,25)}

def generate(n,accounts,seed,motif,gap):
    rng=np.random.default_rng(seed);bank=np.arange(accounts)%5
    sender=rng.integers(accounts,size=n);receiver=rng.integers(accounts,size=n)
    same=sender==receiver
    while same.any():receiver[same]=rng.integers(accounts,size=int(same.sum()));same=sender==receiver
    amount=rng.integers(1,1001,size=n)
    # Motif accounts use existing banks and remain active in the background.
    actors=rng.choice(accounts,size=10,replace=False)
    if motif=='chain':pairs=[(actors[i],actors[i+1]) for i in range(9)]
    elif motif=='cycle':pairs=[(actors[i],actors[(i+1)%9]) for i in range(9)]
    elif motif=='scatter_gather':pairs=[(actors[0],actors[1])]+[(actors[1],actors[i]) for i in range(2,6)]+[(actors[i],actors[6]) for i in range(2,6)]
    else:raise ValueError(motif)
    times=np.arange(n-51-8*gap,n-50,gap);assert len(times)==9
    for t,(s,r) in zip(times,pairs):sender[t]=s;receiver[t]=r;amount[t]=1000 if motif!='scatter_gather' or t==times[0] else 250
    # Publication choices are event-specific and nested across coverage levels.
    report_uniform=rng.random(n)
    return sender,receiver,amount,bank,times,report_uniform

def adjacency(sender,receiver,visible,mode='rebuild'):
    n=len(sender);adj=[[] for _ in range(n)];und=[[] for _ in range(n)];last={};edges=0
    for i,(s,r) in enumerate(zip(sender,receiver)):
        if mode=='rebuild' and not visible[i]:continue
        prev={last[int(a)] for a in (s,r) if int(a) in last}
        if visible[i]:
            for u in prev:
                if visible[u]:adj[u].append(i);und[u].append(i);und[i].append(u);edges+=1
        last[int(s)]=i;last[int(r)]=i
    return adj,und,edges

def hops(adj,seed):
    d={seed:0};q=collections.deque([seed])
    while q:
        u=q.popleft()
        for v in adj[u]:
            if v not in d:d[v]=d[u]+1;q.append(v)
    return d

def weighted(adj,seed):
    # Integer bit length is a coarse logarithmic gap cost, >=1; no labels used.
    d={seed:0};q=[(0,seed)]
    while q:
        du,u=heapq.heappop(q)
        if du!=d[u]:continue
        for v in adj[u]:
            nd=du+(v-u).bit_length()
            if nd<d.get(v,float('inf')):d[v]=nd;heapq.heappush(q,(nd,v))
    return d

def fixtures():
    # Unseen same-account activity can be bypassed as association, not fund proof.
    s=np.array([0,1,1]);r=np.array([1,2,3]);vis=np.array([1,0,1],dtype=bool)
    strict,_,_=adjacency(s,r,vis,'induced');reb,_,_=adjacency(s,r,vis)
    assert set(hops(strict,0))=={0};assert set(hops(reb,0))=={0,2}
    # An unseen transfer to a new account cannot be reconstructed from chronology.
    s=np.array([0,1,2]);r=np.array([1,2,3]);reb,_,_=adjacency(s,r,vis)
    assert set(hops(reb,0))=={0}
    # Independent library oracle, including varied visibility masks.
    import networkx as nx
    for seed in range(20):
        rng=np.random.default_rng(seed);s=rng.integers(20,size=100);r=rng.integers(20,size=100);v=rng.random(100)>.3;v[0]=True
        a,_,_=adjacency(s,r,v);g=nx.DiGraph();g.add_nodes_from(np.where(v)[0])
        for u,ns in enumerate(a):
            for w in ns:g.add_edge(u,w,weight=(w-u).bit_length())
        assert hops(a,0)==nx.single_source_shortest_path_length(g,0)
        assert weighted(a,0)==nx.single_source_dijkstra_path_length(g,0)==nx.single_source_bellman_ford_path_length(g,0)
    return {'gap_bypass':True,'hidden_transfer_not_inferred':True,'networkx_oracle_graphs':20,'passed':True}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='investigation_results');p.add_argument('--quick',action='store_true');args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    if (out/'raw.csv').exists():raise SystemExit('Fresh output directory required')
    (out/'inputs').mkdir();(out/'tests.json').write_text(json.dumps(fixtures(),indent=2))
    design={'n':20000,'accounts':[2000,10000],'motifs':['chain','cycle','scatter_gather'],'gaps':[1,10,50],'trials':30,'horizons':[0,50],'budgets':[10,50,200],'policies':POLICIES,'base_seed':731000,'weight':'(event_gap).bit_length()','tie_break':'ascending event id','scope':'seeded planted-motif retrieval; not classification'}
    if args.quick:design.update(n=1000,accounts=[200],motifs=['chain'],gaps=[10],trials=1)
    (out/'design.json').write_text(json.dumps(design,indent=2));(out/'environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},indent=2))
    cols=['accounts','motif','gap','trial','horizon','policy','mode','method','budget','target_count','visible_target','reachable_target','candidates','retrieved_target','retrieval_precision','retrieval_recall','visible_events','edges','build_s','query_s']
    with (out/'raw.csv').open('w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
      for accounts in design['accounts']:
       for motif in design['motifs']:
        for gap in design['gaps']:
         for trial in range(design['trials']):
          s,r,amount,bank,times,uniform=generate(design['n'],accounts,design['base_seed']+trial,motif,gap);seed=int(times[0]);truth=set(map(int,times[1:]));local=(bank[s]==0)|(bank[r]==0)
          np.savez_compressed(out/'inputs'/f'a{accounts}_{motif}_g{gap}_t{trial}.npz',sender=s,receiver=r,amount=amount,bank=bank,motif_events=times,report_uniform=uniform)
          for horizon in design['horizons']:
           cutoff=int(times[-1])+horizon;past=np.arange(len(s))<=cutoff
           for policy,(coverage,delay) in POLICIES.items():
            visible=past&(local|((uniform<coverage)&(np.arange(len(s))+delay<=cutoff)));visible[seed]=True
            vistruth=sum(bool(visible[t]) for t in truth);prevreach=None
            for mode in ['induced','rebuild']:
             start=time.perf_counter();adj,und,edges=adjacency(s[:cutoff+1],r[:cutoff+1],visible[:cutoff+1],mode);build=time.perf_counter()-start
             start=time.perf_counter();hd=hops(adj,seed);wd=weighted(adj,seed);weak=traversal(und,[seed]);query=time.perf_counter()-start
             reach=set(hd)-{seed};assert set(hd)==set(wd);assert reach<=weak
             assert (reach&truth)<=set(np.where(visible)[0])
             if policy=='full':assert truth<=reach
             if mode=='induced':prevreach=reach
             else:assert prevreach<=reach
             # Rankings use observable structure only. Most-recent is a non-graph baseline.
             rankings={'hop':sorted(reach,key=lambda v:(hd[v],v)),'gap_cost':sorted(reach,key=lambda v:(wd[v],v)),'association_recent':sorted(weak-{seed},reverse=True),'recent':sorted((set(np.where(visible[:cutoff+1])[0])-{seed}),reverse=True)}
             for method,ranking in rankings.items():
              for budget in design['budgets']:
               selected=set(ranking[:budget]);tp=len(selected&truth)
               w.writerow(dict(accounts=accounts,motif=motif,gap=gap,trial=trial,horizon=horizon,policy=policy,mode=mode,method=method,budget=budget,target_count=8,visible_target=vistruth,reachable_target=len(reach&truth),candidates=len(ranking),retrieved_target=tp,retrieval_precision=tp/len(selected) if selected else 0,retrieval_recall=tp/8,visible_events=int(visible.sum()),edges=edges,build_s=build,query_s=query))
            f.flush()
          if trial==0:print(accounts,motif,gap,'started',flush=True)
    (out/'COMPLETE.json').write_text(json.dumps({'completed_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'design':design}))

if __name__=='__main__':main()
