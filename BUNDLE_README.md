# Reproducibility bundle

Paper: Reporting Gaps and Temporal Reconstruction in Simulated Cross-Bank Investigations

Author: Chen-Hong. Prepared 2026-11-16. The PDF is eight LNCS pages.

Start with `INVESTIGATION_REPRODUCE.md` for the primary reporting-gap experiment. `investigation_results/` contains 540 generated histories, 155,520 primary measurement rows and 19,440 temporal-baseline rows. `verification.json` records exact regeneration of every input and 108 saved-graph oracle checks. Statistical analysis clusters the 18 structural cells by 30 shared base seeds.

`REPRODUCE.md` documents the separate algorithm-cost checks in `results/` (280 histories). They use different generators, seeds and costs and must not be pooled with the primary experiment.

Install `requirements.txt` in a separate Python environment. The delivered runs use Python 3.13.2 on Windows 11. Run the verification and analysis commands in the guides. Raw data are immutable evidence; run new experiments into new directories. The output marker `COMPLETE.json` distinguishes a completed run from an interrupted one.

`paper.tex` is directly editable. `paper_template.tex` and `build_manuscript.py` regenerate it using numerical summaries. Compile with Tectonic or two pdflatex passes. The included Springer LNCS 2.26 class has its license notice in `LNCS_LICENSE_README.md`. The bundle checksum manifest covers every included file except itself.

This is synthetic, seeded motif retrieval, not a calibrated AML classifier, fund-provenance system or IOTA implementation. No private banking records or historical rejected manuscripts are included. Historical prototype and thesis outputs are not reused as new evidence.

## Methodological sources

The event-graph representation follows the external temporal-network literature cited in the paper. The underlying algorithms are standard. The contribution is the controlled reporting/representation/budget analysis, not a new Union-Find or shortest-path algorithm. Source-history and overlap checks are maintained separately from this reproducibility bundle.
