# Reporting-gap experiment: reproduction

Run from this directory with Python 3.13.2 and the pinned requirements. The primary experiment is `investigation.py`; `benchmark.py` is also required for the weak-component traversal helper.

```
python investigation.py --quick --out smoke_new
python investigation.py --out investigation_results_new
```

Output directories must be fresh. A raw CSV without `COMPLETE.json` is incomplete. The full design is 540 histories, each of 20,000 events. It is not a four-million-event single-graph run. Generated input arrays, report draws, motifs, raw metrics, design and source checksum are saved. No private banking data are used.

The analysis and verifier read `investigation_results/` beside the scripts. To analyze a new completed run, preserve the delivered directory first and use the new results under that name.

```
python verify_investigation.py
python analyze_investigation.py
```

The analysis creates `analysis.json`, `cell_summary.csv`, `seed_window_baseline.csv`, `sensitivity.json`, `visibility_table.tex`, `retrieval.pdf/png`, and `sensitivity.pdf/png`. The chronological baseline was added during protocol review while the main experiment was still running and before aggregate outcome analysis. This is an exploratory computational study, not a preregistered trial.

## Exact semantics

Five banks have equally sized account populations of 2,000 or 10,000 accounts total. Background sender/recipient pairs are uniform and distinct, giving approximately 80% cross-bank events. Event IDs are unique global times. Motif events replace nine scheduled background records; all other activity remains, including activity of motif accounts. There is one motif per history. Its last event is at 19,949; its first is the known alert; eight remaining events are targets. Spacings are 1,10,50 global events. Query horizons are 0 and 50 after the known simulated motif end, not real-world stopping rules. Amounts are not ranking inputs; balances are not enforced.

For the observer bank 0, own-account events are immediately visible. Remote events have shared uniform publication draws, thresholded at q=0,0.5,1, and delays of 0,25,100 global events. These numbers are not seconds. The alert is always supplied, overriding publication status. Hidden initial alerts are intentionally excluded.

Induced graphs delete hidden events from a complete-history consecutive-participant graph. This is an oracle diagnostic requiring the latent graph, not a deployable bank-local baseline. Rebuilt graphs recompute consecutive links using only visible records. Both sender and receiver participation can carry association forward. Edges do not prove the movement of the same money, and reconstruction cannot infer a hidden transfer to a new account. The complete-history graph is retained conceptually only for testing and the diagnostic contrast.

Rankings: BFS hop distance; Dijkstra sum of `1+floor(log2(event_gap))`; newest events in the weak component; newest events in all visible records; earliest visible events strictly after the supplied alert. Ties for the first two use increasing event ID. Budgets are 10,50,200. Target labels never enter ranking. Retrieval recall is retrieved targets/8. Precision is retrieved targets/number actually inspected (0 for empty). No supervised classifier or calibrated fraud probability is estimated.

## Statistical unit

Seeds 731000 through 731029 are reused across all 18 account/motif/gap cells and across policies/rankings/budgets. These rows are dependent. For headline means, average equally across the 18 cells within each seed, then average the 30 seed-level values. For contrasts, subtract matched results first. Resample 30 base-seed clusters 10,000 times using seed 20261117 and percentile 95% intervals. Cell summaries likewise have 30 seeds. No p-values, multiplicity-adjusted tests or external bank-population intervals are reported.

The primary raw CSV has 155,520 rows. The added temporal baseline has 19,440 rows. A data row is not an independent trial. The aggregate 10.8m event count includes structurally matched histories with shared background randomness; it is not 10.8m independent empirical observations.

## Verification and timing

Small fixtures distinguish same-account bypass from hidden cross-account transfers. Twenty random small graphs are compared with NetworkX shortest path routines. Each primary run checks full-report target reach, reach/weak-component inclusion, and induced/rebuilt containment. The post-run verifier checks every row's arithmetic, regenerates all 540 saved inputs exactly, and compares 108 saved observation graphs (18 cells x 6 policies, trial 0, horizon50) with NetworkX and dense temporal-closure oracles.

`build_s` excludes query computation. `query_s` combines hop distances, weighted distances and weak traversal. Both timings are repeated in rows for each method/budget; do not treat repeated values as independent measurements or as per-ranking runtime. Sorting and graph storage are not a complete pipeline memory measurement. Separate computational performance/scaling evidence lives in `results/`; see `REPRODUCE.md`. That experiment uses a different generator/alert/cost design and must not be pooled with this experiment.

Compile `paper.tex` with Tectonic or two pdflatex passes. The delivered class is official Springer LNCS 2.26. All inputs, raw results and derived graphics are preserved; numerical statements should be checked against the generated analysis JSON and table.
