# Threats to Validity

These threats apply to the final results for C++, Java, Rust and Python. Each one lists what it affects and how we handled it. The [final report](report/SWE_380_Final_Report___GitSkills_Clone_Detection.pdf) (Section 8) discusses them in more detail.

## Construct validity

### Unfetched content and empty templates
* **Threat:** Many rows in `agent_skills_release.db` have a SHA but no text, because their content was never fetched (`content_fetched = 0`): 30.0% of C++, 44.2% of Java, 36.9% of Rust and 57.2% of Python rows. In Sprint 1 these looked like empty `SKILL.md` templates. They keep a valid SHA, so identical ones count as Type-1 copies, and any that are not Type-1 become all-zero TF-IDF vectors that score 0.0 and end up as Truly Unique. Both counts are inflated.
* **How we handled it:** These rows are **not** removed before vectorization. Removing them would change the Type-1 counts, which are correct by SHA. Instead, `run_language_pipeline.py` flags every row during extraction (`has_content`), and `content_breakdown.csv` reports, per clone tier, how many rows have content. We report every distribution twice: over all rows and over rows with content only. The manual review confirmed the issue: 18 of 40 reviewed Type-1 pairs had no content.

### Git symlink stubs
* **Threat:** A Git symlink is stored as a blob that holds only its target path (for example `../../../.workspace-rules/skills/x/SKILL.md`). Every link to the same target shares one SHA, so it counts as a Type-1 copy without being a copied skill. In Java, 2,948 of 7,955 Type-1 rows (37%) are symlinks; in the other languages it is under 1%.
* **How we handled it:** The pipeline flags symlink stubs (`looks_like_symlink`) and counts them per tier in `content_breakdown.csv`. They are kept in the counts and reported, not silently dropped.

### Line endings and boilerplate
* **Threat:** SHA-1 hashing treats files that differ only in line endings (CRLF vs. LF) as different, which moves otherwise identical copies from Type-1 to Type-2 (score 1.0). TF-IDF measures shared wording, so skills generated from the same template share a lot of vocabulary even when their tasks differ.
* **How we handled it:** The manual review measured the effect: most Type-3 pairs (22 of 40) are template siblings rather than copies, so we describe the 0.65–0.85 band as template relatedness, not copying. Normalizing line endings and stripping template wrappers is listed as future work.

## Internal validity

### Threshold boundaries and sample size
* **Threat:** The 0.85 and 0.65 thresholds were chosen in Sprint 1 from literature and C++ inspection, not tuned per language. The 0.85 cutoff is slightly fuzzy in both directions: 7 of 80 reviewed Type-2/3 pairs were genuine clones assigned to the neighbouring tier. The review covers 120 pairs (30 per language), which shows clear patterns but gives indicative rather than exact percentages.
* **How we handled it:** The thresholds are kept the same for every language so results are comparable. The review sample was drawn with a fixed seed (`random_state=42`), stratified by tier and language, and every verdict is recorded in `results/<lang>/manual_review.md`. A second, non-overlapping sample (`validation_sample_30_seed2026.csv`) is ready for a later review round.

## External validity

### GitHub indexing and extraction limits
* **Threat:** GitSkills was collected through the GitHub Code Search API, which excludes files larger than **384 KB**, non-default branches, private repositories and most forks. Skills outside those limits are not in the dataset.
* **How we handled it:** We cannot recover these files, so our findings describe public, indexed repositories only.

### Language scope and language assignment
* **Threat:** We studied C++, Java, Rust and Python only, and a skill's language is its repository's primary language on GitHub, not something in the skill itself (the skill text is plain English). Skills copied between repositories of different languages are therefore not compared, and some repositories host skills about other languages (for example `golang-testing` inside a Rust repository).
* **How we handled it:** Each language is analyzed and reported separately rather than pooled, so Python's size (1.66 million rows) does not hide the smaller languages. The pipeline accepts any language (`--lang`), so the analysis can be extended.

### Data loss from dataset reduction
* **Threat:** Filtering to four language subsets reduces the sample, and missing content removes many rows from the text comparison. If missing content is not spread evenly across repositories, the content-only distributions could be biased.
* **How we handled it:** The exact number of rows without content and of symlink stubs is reported per language and tier in `content_breakdown.csv` and `clone_distribution.csv`, and rows without content stay in the Type-1 totals so verbatim reuse is counted in full.

## Reliability and reproducibility
* **Threat:** A pipeline this large could contain silent errors, and results could drift between runs or machines.
* **How we handled it:** Every step is deterministic. `src/verify_outputs.py` re-derives every summary from the raw outputs and checks it against the written files (about 20 checks per language; all four languages pass). Re-running C++ through the language pipeline reproduced the Sprint 1 pairs exactly. Each language's `RUN_NOTES.md` records the hardware, run time and settings used.
