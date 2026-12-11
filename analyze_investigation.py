"""Analysis of the completed factorial experiment; resample base seeds, not rows."""
from pathlib import Path
import csv,json,collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).parent; D=ROOT/'investigation_results'
def read():
 assert (D/'COMPLETE.json').exists(), 'Incomplete experiment'
 rows=list(csv.DictReader((D/'raw.csv').open()))
 ints=['accounts','gap','trial','horizon','budget','target_count','visible_target','reachable_target','candidates','retrieved_target','visible_events','edges']
 for r in rows:
  for k in ints:r[k]=int(r[k])
  for k in ['retrieval_precision','retrieval_recall','build_s','query_s']:r[k]=float(r[k])
 return rows

def interval(values):
 a=np.array(values,dtype=float);assert len(a)==30
 ix=np.random.default_rng(20261117).integers(0,30,size=(10000,30))
 return [float(a.mean()),*map(float,np.quantile(a[ix].mean(axis=1),[.025,.975]))]

def estimate(rows,metric,**filters):
 groups=collections.defaultdict(list)
 for r in rows:
  if all(r[k]==v for k,v in filters.items()):groups[r['trial']].append(r[metric])
 assert len(groups)==30
 assert len(set(map(len,groups.values())))==1
 return interval([np.mean(groups[t]) for t in range(30)])

def seed_window_baseline(rows):
 # Added during protocol review before aggregate results were examined.
 # Same supplied alert and visibility; no graph or target-label access in ranking.
 records=[]
 for f in sorted((D/'inputs').glob('*.npz')):
  head,tail=f.stem.rsplit('_g',1);account,motif=head.split('_',1);gap,trial=tail.split('_t')
  z=np.load(f);s=z['sender'];r=z['receiver'];bank=z['bank'];ts=z['motif_events'];u=z['report_uniform'];seed=int(ts[0]);truth=set(map(int,ts[1:]));local=(bank[s]==0)|(bank[r]==0)
  from investigation import POLICIES
  for h in [0,50]:
   cutoff=int(ts[-1])+h;ids=np.arange(len(s))
   for p,(coverage,delay) in POLICIES.items():
    vis=(ids<=cutoff)&(local|((u<coverage)&(ids+delay<=cutoff)));vis[seed]=True
    ranking=np.where(vis&(ids>seed))[0]
    for b in [10,50,200]:
     selected=set(map(int,ranking[:b]));tp=len(selected&truth)
     records.append(dict(accounts=int(account[1:]),motif=motif,gap=int(gap),trial=int(trial),horizon=h,policy=p,mode='rebuild',method='after_seed',budget=b,retrieval_recall=tp/8,retrieval_precision=tp/len(selected) if selected else 0,candidates=len(ranking),retrieved_target=tp))
 with (D/'seed_window_baseline.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
 return rows+records

def main():
 raw=read();assert len(raw)==155520
 rows=seed_window_baseline(raw)
 summary={}
 policies=['local','half','half_delay25','delay100','delay25','full']
 for p in policies:
  sel=dict(policy=p,horizon=50,method='hop',budget=50)
  vis=estimate(raw,'visible_target',mode='rebuild',**sel)
  ind=estimate(raw,'reachable_target',mode='induced',**sel)
  reb=estimate(raw,'reachable_target',mode='rebuild',**sel)
  paired={}
  for r in raw:
   if all(r[k]==v for k,v in sel.items()):paired.setdefault((r['trial'],r['accounts'],r['motif'],r['gap']),{})[r['mode']]=r
  per=collections.defaultdict(list)
  for key,v in paired.items():per[key[0]].append((v['rebuild']['reachable_target']-v['induced']['reachable_target'])/8)
  delta=interval([np.mean(per[t]) for t in range(30)])
  summary[p]={'visible':(np.array(vis)/8).tolist(),'induced':(np.array(ind)/8).tolist(),'rebuild':(np.array(reb)/8).tolist(),'delta':delta}
 methods=['hop','gap_cost','association_recent','recent','after_seed']
 retrieval={}
 for h in [0,50]:
  for p in ['full','half']:
   for m in methods:
    for b in [10,50,200]:
     retrieval[f'{h}/{p}/{m}/{b}']=estimate(rows,'retrieval_recall',horizon=h,policy=p,method=m,budget=b,mode='rebuild')
 (D/'analysis.json').write_text(json.dumps({'visibility_horizon50':summary,'retrieval':retrieval,'unit':'30 base seeds, each equally averaging 18 factorial cells; paired 10000 bootstrap, seed20261117'},indent=2))
 # Complete cell-level results: no selective exclusion of motifs or densities.
 groups=collections.defaultdict(list)
 for r in rows:groups[tuple(r[k] for k in ['accounts','motif','gap','horizon','policy','mode','method','budget'])].append(r['retrieval_recall'])
 with (D/'cell_summary.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['accounts','motif','gap','horizon','policy','mode','method','budget','mean','lo','hi'])
  for key,v in sorted(groups.items()):w.writerow([*key,*interval(v)])
 tex=['\\begin{table}[t]\\centering','\\caption{Mean percentages of eight target events at horizon $+50$, equally weighted over 18 simulation cells. Gain is in percentage points; its intervals resample 30 base seeds.}\\label{tab:visibility}','\\begin{tabular}{lrrrr}\\toprule','Reporting policy & Visible & Induced reach & Rebuilt reach & Gain [95\\% CI]\\\\\\midrule']
 names={'local':'Local only','half':'50\\% remote','half_delay25':'50\\%, delay 25','delay100':'Delay 100','delay25':'Delay 25','full':'Full reporting'}
 for p in policies:
  s=summary[p];d=s['delta'];tex.append(f"{names[p]} & {100*s['visible'][0]:.1f} & {100*s['induced'][0]:.1f} & {100*s['rebuild'][0]:.1f} & {100*d[0]:.1f} [{100*d[1]:.1f}, {100*d[2]:.1f}]\\\\")
 tex+=['\\bottomrule\\end{tabular}','\\end{table}']
 (ROOT/'visibility_table.tex').write_text('\n'.join(tex))
 plt.rcParams.update({'font.size':9,'pdf.fonttype':42})
 fig,axes=plt.subplots(2,2,figsize=(6.2,4.0),sharex=True,sharey=True,layout='constrained')
 labels={'hop':'Hop distance','gap_cost':'Gap cost','association_recent':'Weak component / recent','recent':'All visible / recent','after_seed':'After alert / earliest'}
 for i,h in enumerate([0,50]):
  for j,p in enumerate(['full','half']):
   ax=axes[i,j]
   for m in methods:
    vals=np.array([retrieval[f'{h}/{p}/{m}/{b}'] for b in [10,50,200]])*100
    style={'hop':('o','-'),'gap_cost':('x','--'),'association_recent':('s',':'),'recent':('+','--'),'after_seed':('d','-')}[m]
    ax.plot([10,50,200],vals[:,0],marker=style[0],linestyle=style[1],markersize=4,label=labels[m]);ax.fill_between([10,50,200],vals[:,1],vals[:,2],alpha=.08)
   ax.set_xscale('log');ax.set_xticks([10,50,200],['10','50','200']);ax.set_ylim(-3,103);ax.grid(alpha=.2);ax.set_title(f'{p.capitalize()} reporting, horizon +{h}')
   if i==1:ax.set_xlabel('Inspection budget (events)')
   if j==0:ax.set_ylabel('Target retrieval (%)')
 handles,labels_=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels_,loc='outside lower center',ncol=2,fontsize=8)
 fig.savefig(ROOT/'retrieval.pdf');fig.savefig(ROOT/'retrieval.png',dpi=180);plt.close(fig)
 # Density and gap sensitivity, half sharing: candidate enlargement and reach gain.
 fig,axes=plt.subplots(1,2,figsize=(6.2,2.5),layout='constrained')
 sensitivity=[]
 for ac in [2000,10000]:
  gain=[];expansion=[];gain_ci=[];expansion_ci=[]
  for gap in [1,10,50]:
   filt=dict(accounts=ac,gap=gap,policy='half',horizon=50,method='hop',budget=50)
   a=estimate(raw,'reachable_target',mode='rebuild',**filt)[0]-estimate(raw,'reachable_target',mode='induced',**filt)[0]
   b=estimate(raw,'candidates',mode='rebuild',**filt)[0]-estimate(raw,'candidates',mode='induced',**filt)[0]
   matched=collections.defaultdict(dict)
   for row in raw:
    if all(row[k]==v for k,v in filt.items()):matched[(row['trial'],row['motif'])][row['mode']]=row
   byseed=collections.defaultdict(list);bycand=collections.defaultdict(list)
   for key,v in matched.items():
    byseed[key[0]].append((v['rebuild']['reachable_target']-v['induced']['reachable_target'])/8*100)
    bycand[key[0]].append(v['rebuild']['candidates']-v['induced']['candidates'])
   gain_ci.append(interval([np.mean(byseed[t]) for t in range(30)]));expansion_ci.append(interval([np.mean(bycand[t]) for t in range(30)]))
   gain.append(a/8*100);expansion.append(b);sensitivity.append({'accounts':ac,'gap':gap,'reach_gain_pp':a/8*100,'candidate_increase':b})
  for ax,ci in zip(axes,[gain_ci,expansion_ci]):
   vals=np.array(ci);ax.errorbar([1,10,50],vals[:,0],yerr=[vals[:,0]-vals[:,1],vals[:,2]-vals[:,0]],fmt='o-',capsize=3,label=f'{ac:,} accounts')
 for ax in axes:ax.set_xscale('log');ax.set_xticks([1,10,50],['1','10','50']);ax.set_xlabel('Motif gap (global event steps)');ax.grid(alpha=.2)
 axes[0].set_ylabel('Reconstruction gain (pp)');axes[1].set_ylabel('Additional reachable events');axes[0].legend(fontsize=8);axes[0].set_ylim(bottom=0);axes[1].set_ylim(bottom=0)
 fig.savefig(ROOT/'sensitivity.pdf');fig.savefig(ROOT/'sensitivity.png',dpi=180)
 (D/'sensitivity.json').write_text(json.dumps(sensitivity,indent=2))
 # Paired ranking contrasts preserve the same base-seed clustering.
 contrasts={}
 for budget in [10,50,200]:
  base=[r for r in rows if r['policy']=='half' and r['horizon']==50 and r['budget']==budget]
  matched=collections.defaultdict(dict)
  for r in base:matched[(r['trial'],r['accounts'],r['motif'],r['gap'])][(r['mode'],r['method'])]=r
  for name,left,right in [('rebuild_minus_induced',('rebuild','hop'),('induced','hop')),('hop_minus_after_seed',('rebuild','hop'),('rebuild','after_seed')),('cost_minus_hop',('rebuild','gap_cost'),('rebuild','hop'))]:
   byseed=collections.defaultdict(list)
   for key,v in matched.items():byseed[key[0]].append(v[left]['retrieval_recall']-v[right]['retrieval_recall'])
   contrasts[f'{name}/{budget}']=interval([np.mean(byseed[t]) for t in range(30)])
  for method in methods:
   subset=[dict(r,inspected=min(r['budget'],r['candidates'])) for r in base if r['mode']=='rebuild' and r['method']==method]
   contrasts[f'inspected/{method}/{budget}']=estimate(subset,'inspected')
   contrasts[f'precision/{method}/{budget}']=estimate(subset,'retrieval_precision')
 (D/'paired_contrasts.json').write_text(json.dumps(contrasts,indent=2))
 print(json.dumps({'visibility':summary,'retrieval_budget50':{k:v for k,v in retrieval.items() if k.endswith('/50')}},indent=2))
if __name__=='__main__':main()
