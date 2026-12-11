# Reporting Gaps and Temporal Reconstruction in Simulated Cross-Bank Investigations

Research code, synthetic inputs, saved results and the submitted manuscript for **ICCS 2027, Main Track, EasyChair #20**, by **Chen Hong (洪禎)**. This is a submitted research manuscript, not an accepted or published proceedings paper.

## Version and provenance

The EasyChair receipt is dated **2026-11-16 19:08:44 +01:00**, equivalent to **2026-11-17 02:08:44 Asia/Taipei**. It confirms the author, title, track and submission number. The original local delivery record also records Taiwan date November 17.

This repository preserves all 867 files from the archived submission bundle. The PDF and experiment source files are unchanged. See [PROVENANCE.md](PROVENANCE.md) for the evidence and its limits. Preparation dates in `BUNDLE_README.md` describe preparation, not the submission timestamp.

- [Submitted manuscript PDF](paper.pdf) and [LaTeX source](paper.tex)
- [Primary experiment guide](INVESTIGATION_REPRODUCE.md)
- [Separate algorithm-cost experiment guide](REPRODUCE.md)
- [Original file hashes](SUBMISSION_SHA256SUMS.txt)
- [Publication checks](PUBLICATION_CHECKS.md)

## What this study measures

Controlled simulations separate reporting loss, temporal-graph representation loss and finite inspection-budget loss. The primary experiment contains 540 synthetic histories of 20,000 events, 155,520 measurement rows and 19,440 temporal-baseline rows. Thirty shared base seeds are the statistical clusters. The separate algorithm-cost experiment contains 280 histories and 2,240 measurement rows; its design must not be pooled with the primary experiment.

These are synthetic motif-retrieval experiments, not real-bank validation, a calibrated fraud classifier, proof of funds provenance, or a deployed IOTA system. Aggregate event counts do not represent independent empirical transactions. Timing values are hardware-dependent.

## Install and run

The archived environment used Python 3.13.2 and the pinned versions in `requirements.txt`.

```sh
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python investigation.py --quick --out smoke_new
python verify_investigation.py
python verify_saved.py
```

The verifiers check saved evidence and overwrite their respective `verification.json` reports. Run them in a disposable clone if you want an entirely unchanged archival checkout. `verify_investigation.py` regenerates all 540 primary inputs and checks 108 graphs against independent NetworkX/dense-closure oracles. `verify_saved.py` checks all 2,240 cost rows and regenerates five selected inputs.

For a new full primary run:

```sh
python investigation.py --out investigation_results_new
```

Use a fresh output directory. A run is complete only when `COMPLETE.json` exists. Analysis scripts read fixed directories beside the scripts and overwrite derived outputs. Follow the two reproduction guides in a disposable clone before running `analyze_investigation.py`, `analyze.py`, `prepare_tables.py` or `build_manuscript.py`; do not overwrite archived raw data. Rebuilding the manuscript is not necessary to inspect the exact submitted PDF. Compile LaTeX with Tectonic or two pdflatex passes.

## Licensing

- Original Python code and newly added repository documentation: [MIT](LICENSE).
- Synthetic inputs and experiment results in `investigation_results/` and `results/`: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), attribution to Chen Hong and this repository.
- `llncs.cls` remains under Springer's CC BY 4.0-or-later terms; see [LNCS_LICENSE_README.md](LNCS_LICENSE_README.md).
- Manuscript PDF, manuscript LaTeX/templates, tables and manuscript figures retain the author's copyright; their inclusion does not grant a separate open-content license. Code licensing does not imply conference acceptance or publisher endorsement.

No external banking dataset is redistributed. Historical IOTA/UF-FAE/BCRA manuscripts, internal source archives, submission screenshots and account correspondence are excluded.
