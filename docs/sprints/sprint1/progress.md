# Sprint 1 Progress

**Goal:** Choose a research question on the GitSkills dataset and build a first pipeline that detects and classifies `SKILL.md` clones in one language.

## Completed
- **Research question.** Chose MSR 2027 Mining Challenge question A1 (skill reuse and propagation), combined with A5, and scoped it to C++ repositories to keep the first analysis manageable ([RESEARCH_QUESTION.md](../../../RESEARCH_QUESTION.md)).
- **Requirements engineering.** Each member wrote questions about the dataset, its limits and the feasibility of clone detection, and the team recorded the answers and its interpretation ([Requirements Engineering Group 5](../../meeting-notes/Requirements%20Engineering%20Group%205.pdf)).
- **Dataset access.** Documented how to download `agent_skills_release.db` from Zenodo and wrote the [data dictionary](../../../data/DataDictionary.md) for its four tables.
- **Extraction.** `data/git_cpp_skill_extractor.py` selects the skills whose repository language is C++ (`c++` or `cpp`): 10,737 occurrences.
- **Clone detection pipeline.** `src/ingest_and_analyze.py` labels Type-1 clones by identical Git blob SHA and Type-2/3 clones by TF-IDF cosine similarity (≥ 0.85 and 0.65–0.85), and exports the similar pairs, the top-10 pairs and a 30-pair validation sample. `figures/C++Clones.py` draws the clone distribution.
- **Manual inspection.** `src/inspect_pair_content.py` shows both texts of a pair side by side. Inspection found many pairs that looked like empty `SKILL.md` templates.
- **Documentation.** [Threats to validity](../../../THREATS_TO_VALIDITY.md), [decisions](../../decisions/ourdecisions.md), the [AI-use log](../../ai-use-log.md) and the [Sprint 1 report](../../../report/Sprint1report.md).

## Results
First C++ distribution, marked as preliminary in the report: 10,737 occurrences, 29.3% Type-1 and 55.6% unique.

## Next steps (carried into Sprint 2)
- Find out what the "empty templates" are and whether they create false clones.
- Re-run the analysis after any pre-processing, and add more languages.
