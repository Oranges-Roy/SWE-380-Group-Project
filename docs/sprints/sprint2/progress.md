# Sprint 2 Progress

**Goal:** Run the same clone analysis for more languages, check that the clone labels are correct, and find out what the "empty templates" from Sprint 1 are.

## Completed
- **One pipeline for any language.** `src/run_language_pipeline.py` applies the Sprint 1 method (same SQL filter, SHA-based Type-1, TF-IDF settings and 0.85 / 0.65 thresholds) to any repository language, with `--dry-run` estimates and memory-bounded similarity blocks (`--max-cells`).
- **Four languages analyzed.** C++ (10,737 occurrences), Java (20,118), Rust (56,391) and Python (1,657,440). Python ran out of memory on a 16 GB laptop, so extraction was changed to stream in chunks of 50,000 rows and pairs are stored compactly; the full run took about 19.5 hours on a 64 GB lab machine and produced 8,065,074 Type-2/3 pairs. Each run is documented in `results/<lang>/RUN_NOTES.md`.
- **Manual review.** 120 pairs (30 per language, 10 per tier) were reviewed by reading both files in full ([summary](../../../results/manual_review_summary.md)).
- **Content audit.** Found that the "empty templates" are rows whose content was never fetched (`content_fetched = 0`): 30–57% of rows per language. Added `content_breakdown.csv`, which reports these rows and symlink stubs per tier.
- **Output checks.** `src/verify_outputs.py` re-derives every summary from the raw outputs and checks it against the written files; all four languages pass.
- **C++ re-run.** Running C++ through the new pipeline reproduced the Sprint 1 pairs exactly and corrected the Sprint 1 chart figures (Type-2 643, Type-3 710, Unique 6,237).
- **Documentation.** Threshold justifications in the README, [Motivation.md](../../../Motivation.md), updated threats to validity and research question, [Contributions.md](../../../Contributions.md), the [Sprint 3 roadmap](../../decisions/Sprint3Roadmap.md) and the [Sprint 2 report](../../../report/Sprint2Report.md).

## Results
- Python is dominated by verbatim copies (62.0% Type-1); C++, Java and Rust are mostly unique (50–58%).
- Type-2 is reliable (35 of 40 reviewed pairs are genuine clones). Type-3 mostly finds skills built from the same template (22 of 40) rather than copies (5 of 40).
- Rows without content make up most Type-1 matches, and 37% of Java Type-1 rows are Git symlink stubs.

## Next steps (carried into Sprint 3)
- Build an interactive app so others can explore the results and check their own skills.
- Report every distribution both over all rows and over rows with content only.
