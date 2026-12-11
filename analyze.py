"""Analyze completed matched-graph runs; no unpaired tests or invented significance."""
from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent;result=root/'results'
assert (result/'COMPLETE.json').exists(), 'Experiment is incomplete'
rows=list(csv.DictReader((result/'raw.csv').open()))
groups={}
for r in rows:groups.setdefault((int(r['n']),float(r['cross']),r['method']),[]).append(r)
summary=[]
for (n,cross,method),rs in sorted(groups.items()):
    t=np.array([float(r['seconds']) for r in rs]); mem=[int(r['python_peak_bytes']) for r in rs if r['python_peak_bytes']]
    summary.append(dict(n=n,cross=cross,method=method,trials=len(t),median_ms=float(np.median(t)*1000),p95_ms=float(np.quantile(t,.95)*1000),median_python_peak_mib=float(np.median(mem)/2**20),memory_trials=len(mem)))
with (result/'summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
rng=np.random.default_rng(823745);ratios=[]
for a,b in [('WCC_UF','WCC_BFS'),('Reach_DFS','Reach_BFS'),('Cost_BellmanFord','Cost_Dijkstra'),('Cost_Topological','Cost_Dijkstra')]:
    ra={int(r['trial']):float(r['seconds']) for r in groups[20000,.5,a]}
    rb={int(r['trial']):float(r['seconds']) for r in groups[20000,.5,b]}
    x=np.array([np.log(ra[k]/rb[k]) for k in sorted(ra)])
    boot=np.exp(np.mean(rng.choice(x,size=(10000,len(x)),replace=True),axis=1))
    ratios.append(dict(numerator=a,denominator=b,geomean_ratio=float(np.exp(x.mean())),ci95=np.quantile(boot,[.025,.975]).tolist(),trials=len(x)))
(result/'paired_ratios.json').write_text(json.dumps(ratios,indent=2))
structure=[]
for cross in [.1,.5,.9]:
    rs=groups[20000,cross,'Reach_BFS'];structure.append(dict(cross=cross,trials=len(rs),reach_median=float(np.median([int(r['reach_count']) for r in rs])),wcc_extra_median=float(np.median([int(r['wcc_extra']) for r in rs])),local_recall_median=float(np.median([float(r['local_recall']) for r in rs])),generation_median_s=float(np.median([float(r['generation_s']) for r in rs])),setup_median_s=float(np.median([float(r['setup_s']) for r in rs]))))
(result/'structure.json').write_text(json.dumps(structure,indent=2))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,3,figsize=(7,2.7))
for ax,prefix,title in zip(axs,['WCC','Reach','Cost'],['Weak association','Directed tracing','Weighted paths']):
    for method in sorted({s['method'] for s in summary if s['method'].startswith(prefix)}):
        subset=[s for s in summary if s['cross']==.5 and s['method']==method]
        ax.plot([s['n'] for s in subset],[s['median_ms'] for s in subset],'o-',label=method.split('_')[1],markersize=4)
    ax.set_xscale('log');ax.set_yscale('log');ax.set_title(title,fontsize=10);ax.set_xlabel('Events');ax.legend(fontsize=8);ax.grid(alpha=.2)
axs[0].set_ylabel('Median operation time (ms)');fig.tight_layout();fig.savefig(root/'scaling.pdf');fig.savefig(root/'scaling.png',dpi=200);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(8,3))
base=groups[20000,.5,'Reach_BFS'];reach=np.array([int(r['reach_count']) for r in base]);extra=np.array([int(r['wcc_extra']) for r in base]);order=np.argsort(reach)
axs[0].plot(reach[order],label='Directed reachable');axs[0].plot((reach+extra)[order],label='Weakly associated');axs[0].set_xlabel('Trials ordered by reachable count');axs[0].set_ylabel('Candidate events');axs[0].legend(fontsize=8)
axs[1].boxplot([[float(r['local_recall']) for r in groups[20000,p,'Reach_BFS']] for p in [.1,.5,.9]],tick_labels=['0.1','0.5','0.9']);axs[1].set_xlabel('Cross-bank selection probability');axs[1].set_ylabel('Bank-0 coverage');fig.tight_layout();fig.savefig(root/'scope.pdf');fig.savefig(root/'scope.png',dpi=200)
print(json.dumps({'main':[s for s in summary if s['n']==20000 and s['cross']==.5],'ratios':ratios,'structure':structure},indent=2))
