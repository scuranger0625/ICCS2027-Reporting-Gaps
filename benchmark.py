"""Task-specific temporal-event DAG experiment. No fraud classifier or IOTA node.
Run: python benchmark.py --out results
Dependencies: numpy, networkx, psutil. Python 3.13 tested.
"""
import argparse, collections, csv, gc, hashlib, json, os, platform, random, sys, time, tracemalloc
from pathlib import Path
import numpy as np
import networkx as nx
import psutil

def generate(n, seed, cross):
    rng=np.random.default_rng(seed); a=max(100,n//2)
    banks=np.arange(a)%5
    pools=[np.where(banks==b)[0] for b in range(5)]
    send=rng.integers(a,size=n); recv=np.empty(n,dtype=np.int64)
    for i,s in enumerate(send):
        b=int(banks[s]); target=(b+int(rng.integers(1,5)))%5 if rng.random()<cross else b
        r=int(rng.choice(pools[target]))
        while r==s: r=int(rng.choice(pools[target]))
        recv[i]=r
    amount=rng.integers(1,1001,size=n)
    last={}; edges=[]
    for i,(s,r) in enumerate(zip(send,recv)):
        predecessors={last[x] for x in (int(s),int(r)) if x in last}
        for p in sorted(predecessors): edges.append((p,i,int(amount[i])))
        last[int(s)]=i; last[int(r)]=i
    seeds=np.sort(rng.choice(max(5,n//4),size=5,replace=False))
    return send,recv,amount,banks,np.asarray(edges,dtype=np.int64),seeds

def traversal(adj,seeds,dfs=False):
    seen=set(map(int,seeds)); q=collections.deque(seen)
    while q:
        u=q.pop() if dfs else q.popleft()
        for v in adj[u]:
            if v not in seen: seen.add(v); q.append(v)
    return seen

def uf_candidates(n,edges,seeds):
    parent=list(range(n)); size=[1]*n
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for u,v,w in edges:
        x,y=find(u),find(v)
        if x!=y:
            if size[x]<size[y]: x,y=y,x
            parent[y]=x; size[x]+=size[y]
    roots={find(int(s)) for s in seeds}
    return {i for i in range(n) if find(i) in roots}

def topo_dist(n,adj,seeds,weights):
    d={int(s):0 for s in seeds}
    for u in range(n):
        if u in d:
            for v in adj[u]:
                nd=d[u]+weights[u,v]
                if nd<d.get(v,float('inf')): d[v]=nd
    return d

def setup(n,edges,seeds):
    G=nx.DiGraph(); G.add_nodes_from(range(n)); G.add_weighted_edges_from(edges)
    adj=[[] for _ in range(n)]; und=[[] for _ in range(n)]; weights={}
    for u,v,w in edges: adj[u].append(v); und[u].append(v); und[v].append(u); weights[u,v]=w
    H=G.copy(); H.add_node(-1)
    for s in seeds: H.add_edge(-1,int(s),weight=0)
    def shortest(method):
        d=method(H,-1,weight='weight'); d.pop(-1); return d
    methods={
      'WCC_UF':lambda:uf_candidates(n,edges,seeds),
      'WCC_BFS':lambda:traversal(und,seeds),
      'WCC_DFS':lambda:traversal(und,seeds,True),
      'Reach_BFS':lambda:traversal(adj,seeds),
      'Reach_DFS':lambda:traversal(adj,seeds,True),
      'Cost_Dijkstra':lambda:shortest(nx.single_source_dijkstra_path_length),
      'Cost_BellmanFord':lambda:shortest(nx.single_source_bellman_ford_path_length),
      'Cost_Topological':lambda:topo_dist(n,adj,seeds,weights)}
    return G,methods

def test():
    checks=[]
    for n,edges,seeds in [(5,[(0,2,4),(1,2,1),(2,3,2)],[0]),(4,[],[1]),(4,[(0,1,2),(1,2,3)],[0,3])]:
        G,m=setup(n,edges,seeds); out={k:f() for k,f in m.items()}
        expected=set().union(*(nx.node_connected_component(G.to_undirected(),s) for s in seeds))
        assert out['WCC_UF']==out['WCC_BFS']==out['WCC_DFS']==expected
        expected=set(seeds).union(*(nx.descendants(G,s) for s in seeds))
        assert out['Reach_BFS']==out['Reach_DFS']==expected
        assert out['Cost_Dijkstra']==out['Cost_BellmanFord']==out['Cost_Topological']
        assert set(out['Cost_Dijkstra'])==expected
        checks.append({'n':n,'edges':edges,'seeds':seeds,'passed':True})
    # Direction loss: seed 0 cannot reach 1, but both are weakly connected.
    G,m=setup(4,[(0,2,1),(1,2,1),(2,3,1)],[0])
    assert 1 in m['WCC_UF']() and 1 not in m['Reach_BFS']()
    # Signed costs: Bellman-Ford and DAG relaxation remain valid without cycles.
    G,m=setup(4,[(0,1,2),(0,2,5),(2,1,-10),(1,3,1)],[0])
    # This graph is a DAG but integer IDs are not topological; test NetworkX oracle.
    assert nx.single_source_bellman_ford_path_length(G,0)[3]==-4
    G,m=setup(4,[(0,1,2),(0,2,5),(1,2,-10),(2,3,1)],[0])
    assert m['Cost_BellmanFord']()==m['Cost_Topological']()
    return {'fixtures':checks,'direction_counterexample':True,'negative_edge_dag':True}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');p.add_argument('--quick',action='store_true');args=p.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True);(out/'inputs').mkdir(exist_ok=True)
    if (out/'raw.csv').exists(): raise SystemExit('Use a fresh output directory; raw data are never overwritten.')
    env={'python':sys.version,'platform':platform.platform(),'processor':platform.processor(),'logical_cpus':os.cpu_count(),'ram_bytes':psutil.virtual_memory().total,'numpy':np.__version__,'networkx':nx.__version__,'psutil':psutil.__version__,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (out/'environment.json').write_text(json.dumps(env,indent=2));(out/'tests.json').write_text(json.dumps(test(),indent=2))
    design=[(2000,20,.5),(20000,200,.5),(100000,20,.5),(20000,20,.1),(20000,20,.9)] if not args.quick else [(200,2,.5)]
    (out/'design.json').write_text(json.dumps(design))
    fields=['n','trial','cross','method','seconds','python_peak_bytes','result_size','edges','generation_s','setup_s','rss_after_setup','wcc_extra','reach_count','local_recall']
    with (out/'raw.csv').open('w',newline='') as f:
      writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
      for n,reps,cross in design:
       for trial in range(reps):
        seed=20261116+trial; start=time.perf_counter();send,recv,amount,banks,edges,seeds=generate(n,seed,cross); gen=time.perf_counter()-start
        filename=f'n{n}_p{cross}_s{seed}.npz'
        np.savez_compressed(out/'inputs'/filename,sender=send,receiver=recv,amount=amount,bank=banks,edges=edges,seeds=seeds)
        edge_list=[tuple(map(int,row)) for row in edges];start=time.perf_counter();G,methods=setup(n,edge_list,seeds);setup_s=time.perf_counter()-start
        rss=psutil.Process().memory_info().rss
        reach=methods['Reach_BFS']();wcc=methods['WCC_BFS']();dist=methods['Cost_Topological']()
        assert nx.is_directed_acyclic_graph(G)
        # Bank 0 sees events touching its accounts; only observable alert seeds supplied.
        visible=set(np.where((banks[send]==0)|(banks[recv]==0))[0]);local_seeds=set(map(int,seeds))&visible
        local=G.subgraph(visible);loc=set(local_seeds)
        for s in local_seeds:loc.update(nx.descendants(local,s))
        local_recall=len(loc&reach)/len(reach)
        order=list(methods);random.Random(seed+777).shuffle(order)
        for name in order:
          gc.collect();t=time.perf_counter();result=methods[name]();elapsed=time.perf_counter()-t
          expected=wcc if name.startswith('WCC') else reach if name.startswith('Reach') else dist
          assert result==expected,(n,trial,name)
          peak=''
          if trial<3:
            tracemalloc.start();methods[name]();_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
          writer.writerow(dict(n=n,trial=trial,cross=cross,method=name,seconds=elapsed,python_peak_bytes=peak,result_size=len(result),edges=len(edges),generation_s=gen,setup_s=setup_s,rss_after_setup=rss,wcc_extra=len(wcc-reach),reach_count=len(reach),local_recall=local_recall));f.flush()
        if trial%20==0:print(n,cross,trial,'completed',flush=True)
    (out/'COMPLETE.json').write_text(json.dumps({'design':design,'completed_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}))

if __name__=='__main__':main()
