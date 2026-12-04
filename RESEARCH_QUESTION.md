# Research Question & Framing: Skill Reuse & Propagation

## Primary Research Question
**Research Question A1: Skill reuse and propagation (a combination of A1 and A5)**

Within Python, Rust, Java and C++ repositories, how are `SKILL.md` artifacts reused and propagated, how do near-duplicate clones cluster across the Type-1, Type-2 and Type-3 tiers, and how do database content availability and manual validation affect the observed clone distributions?

In short: for each language, we match skills, label them as clones, rank them by type, analyze their populations, and identify which ones are the most popular.

## Our specific analytical objectives are to:
1. **Match & Rank Artifacts:** Ingest raw skill records from `agent_skills_release.db` and compute lexical similarity within each language corpus.
2. **Clone Classification:** Categorize artifact relationships into tiers:
   * **Type-1 (Verbatim Clones):** Exact byte matches (same `file_sha`).
   * **Type-2 (Parameterized Clones):** Near-total lexical overlap ($\text{Score} \ge 0.85$) with variances limited to paths, variables, or platform adapter tags.
   * **Type-3 (Semantic Near-Duplicates):** Moderate overlap ($0.65 \le \text{Score} < 0.85$) capturing shared functional intent above the noise floor.
   * **Truly Unique:** Distinct implementations ($\text{Score} < 0.65$).
3. **Population & Popularity Analysis:** Quantify clone distribution shares, content breakdown hygiene (reporting rows without fetched content and symlink stubs per tier), and aggregate repository popularity (star reach and copy counts).
4. **Validation:** Manually review a stratified sample of pairs (30 per language) to measure how often each tier holds genuine clones.

## Key Variables & Metrics

- **Unit of Analysis:** A single `SKILL.md` artifact occurrence within a public repository.
- **Independent Variables:** Repository programming language (`language`), file content hash (`file_sha`), content availability (`content_fetched`), and TF-IDF cosine similarity score.
- **Dependent / Outcome Measures:**
  * **Copy Count / Frequency:** Number of occurrences or repository instances sharing content signatures.
  * **Star Reach:** Aggregate GitHub stargazers of host repositories.
  * **Clone Category Distribution:** Percentage share of occurrences classified under Type-1, Type-2, Type-3, and Unique tiers, over all rows and over rows with content only.
  * **Validation Precision:** Share of reviewed pairs in each tier that are genuine clones.

## Answer (final results)
- **Reuse differs by language.** Python is dominated by verbatim copies (62.0% Type-1, 18.7% unique); C++, Java and Rust are mostly unique (50–58%).
- **Content availability changes the picture.** 30–57% of rows have no fetched content, and these make up most Type-1 matches. Counting only rows with content, the unique share rises to 72.2% (C++), 72.4% (Java), 62.3% (Rust) and 39.1% (Python).
- **Type-2 finds real copies; Type-3 mostly finds templates.** 35 of 40 reviewed Type-2 pairs are genuine clones, while 22 of 40 Type-3 pairs are different skills built from the same template.

Details are in the [final report](report/SWE_380_Final_Report___GitSkills_Clone_Detection.pdf) and [results/README.md](results/README.md).
