"""Substitute verified result summaries into the editable manuscript template."""
from pathlib import Path
import json
root=Path(__file__).parent
a=json.loads((root/'investigation_results/analysis.json').read_text())
s=a['visibility_horizon50']['half']
c=json.loads((root/'investigation_results/paired_contrasts.json').read_text())
mapping={'GAIN':f"{s['delta'][0]*100:.1f}",'CI':f"{s['delta'][1]*100:.1f}, {s['delta'][2]*100:.1f}",'HIDDEN':f"{(1-s['visible'][0])*100:.1f}",'FRAGMENT':f"{(s['visible'][0]-s['rebuild'][0])*100:.1f}",'VISIBLE':f"{s['visible'][0]*100:.1f}",'INDUCED':f"{s['induced'][0]*100:.1f}",'REBUILT':f"{s['rebuild'][0]*100:.1f}",
'SENSITIVITY':r'The mean reach gain ranges from 5.6 to 7.9 percentage points across these cells, with overlapping uncertainty intervals. At spacing 50, the 2,000-account condition adds 1.02 candidates on average, compared with 0.53 for 10,000 accounts. These are small frontiers; the data do not establish a general density law.',
'RETRIEVAL':r'At horizon $+50$, directed retrieval remains near 41.3\% as the budget increases, while chronological retrieval increases from 25.0\% to 58.7\%. The paired advantage changes from 16.3 percentage points at budget 10 to $-17.4$ at budget 200; at budget 50 its interval includes zero. Hop and gap-cost retrieval round to the same percentages, so these small frontiers offer little evidence for preferring the cost heuristic. At budget 50, directed retrieval inspects 3.61 events on average with mean target precision 80.1\%, compared with 46.34 inspected events for chronological retrieval. A common budget is a common upper limit, not equal realized work.'}
table=[r'\begin{table}[t]\centering',r'\caption{Target retrieval (\%) under 50\% remote reporting at horizon $+50$. Chronological means after-alert/earliest; paired differences are hop minus chronological in percentage points.}\label{tab:budget}',r'\begin{tabular}{rrrr}\toprule',r'Budget & Hop & Chronological & Difference [95\% CI]\\\midrule']
for b in [10,50,200]:
 h=a['retrieval'][f'50/half/hop/{b}'][0]*100;q=a['retrieval'][f'50/half/after_seed/{b}'][0]*100
 diff,lo,hi=[v*100 for v in c[f'hop_minus_after_seed/{b}']]
 table.append(f'{b} & {h:.1f} & {q:.1f} & ${diff:.1f}$ [${lo:.1f}$, ${hi:.1f}$]'+r'\\')
table += [r'\bottomrule\end{tabular}\end{table}']
(root/'budget_table.tex').write_text('\n'.join(table),encoding='utf-8')
t=(root/'paper_template.tex').read_text(encoding='utf-8')
for k,v in mapping.items():t=t.replace('@@'+k+'@@',v)
assert '@@' not in t
(root/'paper.tex').write_text(t,encoding='utf-8')
