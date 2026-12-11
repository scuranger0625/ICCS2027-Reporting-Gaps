# Publication checks (2026-12-11)

## Submission identity

The confirmation receipt, delivery hashes, original ZIP CRC and all 866 manifest entries were checked. See PROVENANCE.md for evidence boundaries. No alternative manuscript was substituted.

## Secrets and privacy

All original bundle members were scanned for private-key headers, GitHub tokens, AWS access keys, Google API keys and quoted assignments to common secret-variable names. No matches were found. Python imports and file/network operations were reviewed. This is a bounded pattern scan, not a guarantee that arbitrary secrets cannot exist. Only the dedicated submission bundle was selected; account screenshots, email content, personal working folders and historical source archives are excluded. The author's publication identity and manuscript contact information are intentionally retained.

## Data and third-party licensing

The experiment generators produce synthetic transaction histories. Their saved inputs can be regenerated from fixed seeds. No real-bank or licensed third-party dataset is included. Original Python code is released under MIT and the synthetic data/results under CC BY 4.0 by the author's open-source publication request. The Springer class retains its separate notice. Manuscript copyright is retained. External Python packages are referenced through requirements, not vendored or relicensed.

## Reproducibility checks rerun

The installed package versions match the archived requirements: NumPy 2.2.4, NetworkX 3.4.2, psutil 6.1.1 and Matplotlib 3.10.0.

- `investigation.py --quick --out <fresh directory>`: passed and produced COMPLETE.json.
- `verify_investigation.py`: passed; 155,520 rows checked, all 540 saved inputs regenerated exactly, 108 saved-graph oracle checks including dense temporal closure.
- `verify_saved.py`: passed; 2,240 rows and 280 archived graphs covered; five selected inputs regenerated with matching graph-algorithm results.

Verification report files were compared with the archive and any rewritten report restored before publication, preserving the submission bundle byte for byte. Full timed experiments and manuscript regeneration were not rerun. Historical timings remain measurements from the archived environment, not new measurements from this release.

## Excluded or unavailable

No current server-side EasyChair PDF download was obtained; the receipt contains no PDF attachment. All files in the archived submission bundle are present. The original 260 MB ZIP is omitted as a duplicate container, not missing evidence. Historical manuscripts and private submission/account records are intentionally excluded.
