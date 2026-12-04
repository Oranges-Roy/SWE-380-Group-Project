# Sprint 3 Progress

**Goal:** Make the analysis usable by others through an interactive app, and finish the final report and presentation.

## Completed
- **Streamlit app (`app.py`).** Following the [Sprint 3 roadmap](../../decisions/Sprint3Roadmap.md), the app has four tabs:
  - **Corpus Dashboard:** clone distribution, content breakdown, unique repositories and star reach for each language.
  - **Similarity & Stars Explorer:** filter pairs by clone type and score, and sort by similarity or star reach.
  - **External Skill Checker:** classifies an uploaded `SKILL.md` as Type-1, Type-2, Type-3 or Truly Unique with the pipeline's own method, and lists the closest skills.
  - **Run Pipeline:** starts the pipeline in the background (`src/pipeline_runner.py`) with live progress, and only replaces committed results after verification passes.
- **App fixes.** Each language now uses its own data instead of the C++ file, star reach counts each repository once, and the skill checker gives the same answers as the pipeline.
- **Multi-language extraction.** The original extraction script was extended to other languages.
- **Second validation sample.** `src/draw_review_sample.py` drew a non-overlapping 30-pair sample per language (`validation_sample_30_seed2026.csv`) for a later review round.
- **Final report.** Written in LaTeX with tables and figures for every language, the content-only distributions and the manual review ([PDF](../../../report/SWE_380_Final_Report___GitSkills_Clone_Detection.pdf)).
- **Presentation** of the project, its results and a live demo of the app in class.
- **Documentation.** `requirements.txt`, an updated README, threats to validity, contributions, and each member's [reflection](../../../Reflections/).

## Results
The final results are summarized in the [README](../../../README.md#results) and [results/README.md](../../../results/README.md).

## Future work
- Review the second validation sample.
- Normalize line endings and strip template wrappers before hashing and vectorization.
- Extend the analysis to TypeScript, Go and C#, which the pipeline already supports.
