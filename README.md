# GitSkills Multi-Language Clone Detection & Analysis Pipeline

- **Course:** SWE 380 / CSC 580, Group 5
- **Dataset:** GitSkills, `agent_skills_release.db` ([Zenodo](https://doi.org/10.5281/zenodo.21875637))
- **Languages studied:** C++, Java, Rust and Python

## Overview
This project measures how agent skills (`SKILL.md` files) are copied and reused across GitHub repositories, inspired by the MSR 2027 Mining Challenge. Each skill occurrence is classified as a verbatim copy (Type-1), a parameterized copy (Type-2), a semantic near-duplicate (Type-3) or truly unique. The work grew over three sprints:

| Sprint | Focus | Outcome | Report |
|---|---|---|---|
| 1 | Can we detect and classify skill clones in one language (C++)? | A C++ pipeline (SHA matching for Type-1, TF-IDF cosine similarity for Type-2/3) on 10,737 skill occurrences | [Sprint 1](report/Sprint1report.md) |
| 2 | Does the method scale to other languages, and are the clone labels correct? | One pipeline for any language, run on C++, Java, Rust and Python (1.74 million occurrences); a manual review of 120 pairs; the discovery that 30–57% of rows have no fetched content | [Sprint 2](report/Sprint2Report.md) |
| 3 | Can others explore and re-run the analysis? | A Streamlit app (dashboard, pair explorer, skill checker, pipeline runner) and the final report | [Final report (PDF)](report/SWE_380_Final_Report___GitSkills_Clone_Detection.pdf) |

**Main findings.** Python is dominated by verbatim copies (62.0% Type-1), while C++, Java and Rust are mostly unique (50–58%). Type-2 matches are reliable (35 of 40 reviewed pairs are genuine clones); most Type-3 matches are different skills built from the same template. Rows whose content was never fetched make up most Type-1 matches, so we report every distribution both over all rows and over rows with content only.

## Quick links

| | Document |
|---|---|
| Research question | [RESEARCH_QUESTION.md](RESEARCH_QUESTION.md) |
| Motivation | [Motivation.md](Motivation.md) |
| Data dictionary | [data/DataDictionary.md](data/DataDictionary.md) |
| Threats to validity | [THREATS_TO_VALIDITY.md](THREATS_TO_VALIDITY.md) |
| Reports | [Sprint 1](report/Sprint1report.md), [Sprint 2](report/Sprint2Report.md), [Final report (PDF)](report/SWE_380_Final_Report___GitSkills_Clone_Detection.pdf) |
| Results and output files | [results/README.md](results/README.md) |
| Manual review | [results/manual_review_summary.md](results/manual_review_summary.md) |
| Progress and retrospectives | [docs/sprints/](docs/sprints/README.md) |
| Decisions | [Our decisions](docs/decisions/ourdecisions.md), [Sprint 3 roadmap](docs/decisions/Sprint3Roadmap.md) |
| Requirements engineering | [Group 5 questions and answers](docs/meeting-notes/Requirements%20Engineering%20Group%205.pdf) |
| Contributions and reflections | [Contributions.md](Contributions.md), [Reflections/](Reflections/) |
| AI use | [docs/ai-use-log.md](docs/ai-use-log.md) |
| Citing the dataset | [data/CitationforNow.md](data/CitationforNow.md) |

## Getting started
Pick what you need. Only re-running the pipeline needs the 44 GB database.

| Goal | What you need |
|---|---|
| **Read the results** | This repository only: the [final report](report/SWE_380_Final_Report___GitSkills_Clone_Detection.pdf), the per-language summaries in [`results/`](results/README.md) and the charts in [`figures/`](figures/) |
| **Open the app** | [Setup](#setup), then [the Streamlit app](#streamlit-app-sprint-3). The dashboard works from the committed summary files; the pair explorer and skill checker need local pipeline outputs (C++ falls back to a committed sample) |
| **Re-run the analysis** | [Setup](#setup), the database ([Dataset](#dataset)) and [Running the pipeline](#running-the-pipeline). C++, Java and Rust run on a normal laptop; Python needs a 64 GB machine |

## Team

| Name | Role |
|---|---|
| Roy (`Oranges-Roy`) | Product Owner / Scrum Master |
| Roshkrishna (*Lucifix*, `LUCIFER5671`) | Developer |
| William | Developer |
| Pranjal | Developer |

Individual contributions are listed in [Contributions.md](Contributions.md).

## Repository structure

| Path | Contents |
|---|---|
| `src/` | The pipeline (`run_language_pipeline.py`), output checks (`verify_outputs.py`), review tools (`inspect_pair_content.py`, `draw_review_sample.py`), the app's background runner (`pipeline_runner.py`), and the Sprint 1 C++ pipeline (`ingest_and_analyze.py`, `ProjectSprint1.ipynb`) |
| `app.py` | The Streamlit app (Sprint 3); `src/App.zip` holds its first version |
| `data/` | Data dictionary, dataset citation, the original extraction script (`git_cpp_skill_extractor.py`) and a C++ sample (`samples/extracted_skills_sample.zip`) |
| `results/` | Per-language outputs (`cpp/`, `java/`, `rust/`, `python/`) and the manual review; see [results/README.md](results/README.md) |
| `figures/` | Clone distribution charts for each language; `C++ Clones.png` and `C++Clones.py` are the Sprint 1 chart |
| `report/` | Sprint reports and the final report |
| `docs/` | Sprint progress and retrospectives, decisions, meeting notes, AI-use log |
| `Reflections/` | Each member's end-of-project reflection |

## Setup
We used Python 3.12 and 3.13. Run the commands from the repository root.

1. Clone the repository:
   ```bash
   git clone https://github.com/Oranges-Roy/SWE-380-Group-Project
   cd SWE-380-Group-Project
   ```

2. Create and activate a virtual environment.

   macOS and Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   Windows (PowerShell):
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install the dependencies (pandas, NumPy, scikit-learn, matplotlib and Streamlit):
   ```bash
   pip install -r requirements.txt
   ```

## Dataset
The analysis uses the GitSkills SQLite release, `agent_skills_release.db` (about 44 GB), from [Zenodo](https://zenodo.org/records/21875637) (DOI `10.5281/zenodo.21875637`). Its tables and columns are described in the [data dictionary](data/DataDictionary.md).

1. Download `agent_skills_release.db` from Zenodo.
2. Put it in the repository root, or pass its path with `--db`.

`.gitignore` excludes `*.db` and the large pipeline outputs, so they are never committed. Run `git status` after a pipeline run: it should not list the database or any `extracted_skills_*.csv` file.

## Running the pipeline
`src/run_language_pipeline.py` runs the whole analysis for one language and writes its outputs to `results/<lang>/`:

```bash
python src/run_language_pipeline.py --db agent_skills_release.db --lang c++
python src/run_language_pipeline.py --db agent_skills_release.db --lang java
python src/run_language_pipeline.py --db agent_skills_release.db --lang rust
python src/run_language_pipeline.py --db agent_skills_release.db --lang python --max-cells 300000000
```

It works in four steps:

1. **Extract.** Selects every `SKILL.md` row whose repository's primary language matches (`LOWER(repos.language) IN (...)`; C++ also matches `cpp`), streamed in chunks of 50,000 rows. Each row is flagged when its content was never fetched (`content_fetched = 0`) or is a Git symlink stub.
2. **Type-1.** Groups rows with the same Git blob SHA (`file_sha`); these are byte-identical copies.
3. **Type-2/3.** Builds one TF-IDF vector per distinct SHA (English stop words removed) and computes cosine similarity in memory-bounded blocks (`--max-cells`), keeping every pair that scores at least 0.65.
4. **Categorize.** Assigns each occurrence to the first tier it meets: Type-1, then Type-2 (≥ 0.85), then Type-3 (0.65–0.85), otherwise Truly Unique. Writes the summary tables, the chart, the top-10 pairs and a 30-pair validation sample.

Rows without content and symlink stubs are **not removed**. They keep their SHA, so they still count toward Type-1, and they are reported per tier in `content_breakdown.csv`.

| Option | Default | Purpose |
|---|---|---|
| `--type2`, `--type3` | 0.85, 0.65 | Similarity thresholds (keep the defaults to compare with our results) |
| `--max-cells` | 20,000,000 | Similarity cells computed per block; larger is faster but uses more memory |
| `--dry-run` | off | Estimates pairs, memory and time from a sample, then stops (the time estimate is a lower bound) |
| `--out` | `results/<lang>` | Output folder |

**Run time and memory.** C++ takes about 3 minutes on a 16 GB laptop. Python has 1.66 million rows: it needs about 13.5 GB of memory and took about 19.5 hours on a 64 GB lab machine. On a 16 GB laptop it runs out of memory.

**Check the outputs.** `src/verify_outputs.py` re-derives every summary from the raw outputs and checks it against the written files (about 20 checks; all four languages pass):

```bash
python src/verify_outputs.py --lang java
```

**Manual review tools.** `src/inspect_pair_content.py` shows the full text of both skills in a pair. `src/draw_review_sample.py --lang java --seed 2026` draws a new 30-pair sample that does not overlap the reviewed one.

## Clone tiers and thresholds

| Tier | Rule | Meaning |
|---|---|---|
| **Type-1 (Verbatim)** | Same `file_sha` as another row | Byte-identical files |
| **Type-2 (Parameterized)** | Cosine similarity ≥ 0.85 with another file | Same text with renamed parameters, paths or platform tags |
| **Type-3 (Semantic)** | 0.65 ≤ cosine < 0.85 | Shared wording and purpose, with substantial edits |
| **Truly Unique** | Cosine < 0.65 with every other file | Overlap limited to general Markdown boilerplate |

**Why these thresholds.** TF-IDF gives common words low weight and rare, specific words high weight, so cosine similarity reflects how much specific wording two skills share. At 0.85 or more, the instructions, structure and headings match and only names, paths or adapter tags differ (for example `<codex_skill_adapter>` vs. `<cursor_skill_adapter>`). Below 0.65, matches mostly come from shared boilerplate: Markdown formatting, stop words and front-matter keys such as `name:` and `description:`. The thresholds were set in Sprint 1 on C++ and kept the same for every language, so the results are comparable. The [manual review](results/manual_review_summary.md) supports 0.85 for Type-2; the 0.65–0.85 band mostly captures shared templates rather than copying.

## Results

| Tier | C++ | Java | Rust | Python |
|---|---|---|---|---|
| Type-1 (Verbatim) | 3,147 (29.3%) | 7,955 (39.5%) | 17,092 (30.3%) | 1,028,116 (62.0%) |
| Type-2 (Parameterized) | 643 (6.0%) | 988 (4.9%) | 4,428 (7.9%) | 225,534 (13.6%) |
| Type-3 (Semantic) | 710 (6.6%) | 1,117 (5.6%) | 5,937 (10.5%) | 93,600 (5.6%) |
| Truly Unique | 6,237 (58.1%) | 10,058 (50.0%) | 28,934 (51.3%) | 310,190 (18.7%) |
| **Total** | **10,737** | **20,118** | **56,391** | **1,657,440** |
| Rows without content | 30.0% | 44.2% | 36.9% | 57.2% |

Counted over rows with content only, the unique share is 72.2% (C++), 72.4% (Java), 62.3% (Rust) and 39.1% (Python). Per-language details, pair counts and run notes are in [results/README.md](results/README.md).

## Streamlit app (Sprint 3)
Start the app from the repository root:

```bash
streamlit run app.py
```

* **Corpus Dashboard:** clone distribution, chart and content breakdown (rows with no content and symlink stubs) for each language, from the committed summary files; plus unique repositories and total star reach, with each repository's stars counted once.
* **Similarity & Stars Explorer:** filter similar pairs by clone type and minimum score (0.65–1.0), and sort them by similarity or star reach.
* **External Skill Checker:** upload a `SKILL.md` file. It is **Type-1** if a byte-identical file (same Git SHA) is already in the corpus; otherwise TF-IDF cosine similarity with the pipeline's settings gives **Type-2**, **Type-3** or **Truly Unique**, and lists the 5 closest skills. Available for languages with up to 100,000 occurrences (C++, Java and Rust).
* **Run Pipeline:** pick a language, thresholds, chunk size and an optional dry run, then start the pipeline in the background. The tab shows each stage with a progress bar and the log, can stop the run, and afterwards shows the verification checks and the new distribution. Outputs only replace `results/<lang>/` once verification passes; custom thresholds write to `results/runs/` instead. Runs can also be controlled from the command line:
  ```bash
  python src/pipeline_runner.py --db agent_skills_release.db --lang java --start
  python src/pipeline_runner.py --lang java --status
  python src/pipeline_runner.py --lang java --stop
  ```

**Data the app needs.** Star metrics, the explorer and the skill checker read the local pipeline outputs `results/<lang>/<lang>_similar_pairs.csv` and `results/<lang>/extracted_skills_<lang>.csv`, which are too large to commit. Without them, C++ falls back to `data/samples/extracted_skills_sample.zip`. Python's large files are loaded only when **Load large Python files** is ticked in the sidebar. The size warning for large languages (over 200,000 occurrences) pre-selects a dry run but does not check the machine's memory.

## Limitations
- **Missing content.** 30–57% of rows per language were never fetched into the database. They still count toward Type-1 and, if not Type-1, end up Truly Unique, because empty text scores 0.0. Both distributions are reported.
- **Symlink stubs.** In Java, 2,948 of 7,955 Type-1 rows (37%) are Git symlinks pointing to the same target, not copied skills.
- **Language assignment.** A skill's language is its repository's primary language on GitHub; the skill text itself is plain English.
- **Lexical similarity.** TF-IDF compares wording, not meaning, and 0.65–0.85 mostly finds template siblings. Line-ending differences (CRLF vs. LF) move identical files from Type-1 to Type-2.

See [THREATS_TO_VALIDITY.md](THREATS_TO_VALIDITY.md) for the full discussion.
