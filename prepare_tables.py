from pathlib import Path
import csv,json
p=Path(__file__).resolve().parent
summary=list(csv.DictReader((p/'results/summary.csv').open()))
ratios=json.loads((p/'results/paired_ratios.json').read_text())
scope=json.loads((p/'results/structure.json').read_text())
names={'WCC_UF':'Union--Find (association)','WCC_BFS':'BFS (association)','WCC_DFS':'DFS (association)','Reach_BFS':'BFS (directed)','Reach_DFS':'DFS (directed)','Cost_Dijkstra':'Dijkstra (cost)','Cost_BellmanFord':'Bellman--Ford (cost)','Cost_Topological':'Topological (cost)'}
text=r'''\begin{table}[t]
\centering\small
\caption{Main condition: 200 graphs of 20,000 events. Memory is incremental traced Python peak, median of three separately instrumented trials, excluding retained graph storage.}
\label{tab:main}
\begin{tabular}{lrrr}\toprule
Operation & Median ms & P95 ms & Memory MiB\\\midrule
'''
for s in summary:
 if int(s['n'])==20000 and float(s['cross'])==.5:
  text+=f"{names[s['method']]} & {float(s['median_ms']):.3f} & {float(s['p95_ms']):.3f} & {float(s['median_python_peak_mib']):.3f}"+r'\\'+'\n'
text+=r'''\bottomrule\end{tabular}\end{table}
\begin{table}[t]\centering\small
\caption{Paired operation-time ratios at the main condition. Values above one mean the numerator took longer. Descriptive percentile bootstrap intervals use 10,000 resamples; no multiplicity-adjusted significance is claimed.}
\label{tab:ratios}
\begin{tabular}{lrr}\toprule
Numerator / denominator & Geometric mean & 95\% interval\\\midrule
'''
for s in ratios:
 a=names[s['numerator']].replace(' (association)','').replace(' (directed)','').replace(' (cost)','');b=names[s['denominator']].replace(' (association)','').replace(' (directed)','').replace(' (cost)','')
 task='association' if s['numerator'].startswith('WCC') else 'directed' if s['numerator'].startswith('Reach') else 'cost'
 text+=f"{a} / {b} ({task}) & {s['geomean_ratio']:.2f} & [{s['ci95'][0]:.2f}, {s['ci95'][1]:.2f}]"+r'\\'+'\n'
text+=r'''\bottomrule\end{tabular}\end{table}
\begin{table}[t]\centering\small
\caption{Medians at 20,000 events. Extra association candidates are $|W\setminus R|$; local coverage is $|R_{local}\cap R|/|R|$. These are not fraud classification metrics.}
\label{tab:scope}
\begin{tabular}{rrrrr}\toprule
$p$ & Trials & Directed events & Extra association & Local coverage\\\midrule
'''
for s in scope:text+=f"{s['cross']:.1f} & {s['trials']} & {s['reach_median']:.1f} & {s['wcc_extra_median']:.1f} & {s['local_recall_median']:.3f}"+r'\\'+'\n'
text+=r'\bottomrule\end{tabular}\end{table}'
(p/'results_tables.tex').write_text(text)
