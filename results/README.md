# Results

Outputs of `src/run_language_pipeline.py` for each language, plus the manual review. All four languages were run with the same method and thresholds (Type-2 ≥ 0.85, Type-3 0.65–0.85), and all pass `src/verify_outputs.py`.

## Folders

| Path | Contents |
|---|---|
| `cpp/`, `java/`, `rust/`, `python/` | One folder per language, with the files listed below |
| `manual_review_summary.md` | Verdicts for all 120 reviewed pairs, across the four languages |
| `cpp_similar_pairs.csv`, `top10_similar_pairs.csv`, `validation_sample_30.csv` | The Sprint 1 C++ outputs from `src/ingest_and_analyze.py`. The C++ re-run in `cpp/` reproduces the same pairs |

## Files in each language folder

| File | Contents | Committed? |
|---|---|---|
| `RUN_NOTES.md` | Date, machine, run time, memory and settings of the run, with the results and notes | Yes |
| `clone_distribution.csv` | Number and share of occurrences in each clone tier | Yes |
| `content_breakdown.csv` | Per tier: rows with and without fetched content, symlink stubs, and the content-only share | Yes |
| `<lang>_clones.png` | Bar chart of the clone distribution (also in `figures/`) | Yes |
| `<lang>_type1_pairs.csv` | Every Type-1 pair (same SHA), one per consecutive copy | Yes (Python: compressed `.csv.gz`) |
| `<lang>_similar_pairs.csv` | Every Type-2 and Type-3 pair with its cosine similarity score | Yes, except Python (too large) |
| `top10_similar_pairs.csv` | The 10 highest-scoring non-identical pairs | Yes |
| `validation_sample_30.csv` | The reviewed sample: 10 Type-1, 10 Type-2 and 10 Type-3 pairs (`random_state=42`) | Yes |
| `validation_sample_30_seed2026.csv` | A second sample that does not overlap the first, for a later review round (not reviewed yet) | Yes |
| `manual_review.md` | The verdict and reason for each of the 30 reviewed pairs | Yes |
| `run_python.log` | Python only: the console log of the full run | Yes |
| `extracted_skills_<lang>.csv` | Every extracted row with its content (input for the app and review tools) | No, too large; created by the pipeline |

Pair files share the columns `skill_a_sha`, `skill_a_name`, `skill_b_sha`, `skill_b_name`, `similarity_score` and `clone_type`.

## Summary

| | C++ | Java | Rust | Python |
|---|---|---|---|---|
| Skill occurrences | 10,737 | 20,118 | 56,391 | 1,657,440 |
| Distinct files (SHAs) | 8,593 | 13,880 | 45,710 | 769,920 |
| Type-1 | 3,147 (29.3%) | 7,955 (39.5%) | 17,092 (30.3%) | 1,028,116 (62.0%) |
| Type-2 | 643 (6.0%) | 988 (4.9%) | 4,428 (7.9%) | 225,534 (13.6%) |
| Type-3 | 710 (6.6%) | 1,117 (5.6%) | 5,937 (10.5%) | 93,600 (5.6%) |
| Truly Unique | 6,237 (58.1%) | 10,058 (50.0%) | 28,934 (51.3%) | 310,190 (18.7%) |
| Rows without content | 3,223 (30.0%) | 8,888 (44.2%) | 20,793 (36.9%) | 947,882 (57.2%) |
| Symlink stubs | 12 | 2,951 | 87 | 9,832 |
| Type-1 pairs | 2,144 | 6,238 | 10,681 | 887,520 |
| Type-2 pairs | 430 | 811 | 5,668 | 1,819,692 |
| Type-3 pairs | 1,654 | 1,481 | 24,929 | 6,245,382 |
| Run time | 2 min 53 s | 2 min 55 s | 5 min 53 s | about 19.5 hours |
| Machine | 16 GB laptop | 16 GB laptop | 16 GB laptop | 64 GB lab machine |

### Over rows with fetched content only

| Tier | C++ | Java | Rust | Python |
|---|---|---|---|---|
| Type-1 | 9.8% | 8.9% | 8.6% | 15.9% |
| Type-2 | 8.6% | 8.8% | 12.4% | 31.8% |
| Type-3 | 9.4% | 9.9% | 16.7% | 13.2% |
| Truly Unique | 72.2% | 72.4% | 62.3% | 39.1% |
| Rows with content | 7,514 | 11,230 | 35,598 | 709,558 |

Most Type-1 rows have no content: 76.7% in C++, 87.5% in Java, 82.1% in Rust and 89.0% in Python.

## Manual review
120 pairs were reviewed by reading both files in full (30 per language, 10 per tier). Type-2 holds genuine clones in 35 of 40 pairs; Type-3 holds genuine clones in only 5 of 40, with 22 template siblings and 12 false positives; 18 of 40 Type-1 pairs could not be checked because their content was never fetched. See [manual_review_summary.md](manual_review_summary.md).
