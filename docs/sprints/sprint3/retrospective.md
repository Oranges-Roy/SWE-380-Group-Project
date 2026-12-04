# Sprint 3 Retrospective

## What went well
- The app turns the results into something people can use: they can browse the clone distributions, look up pairs and check their own `SKILL.md` without running any code.
- Making the skill checker follow the pipeline exactly means the app and the report give the same answers.
- The final report presents the raw and content-only results side by side, so readers can see how much missing content affects the numbers.

## Challenges
- **Data the app needs.** The full pipeline outputs are too large to commit, so the app needed fallbacks: committed summaries for the dashboard and a C++ sample for the explorer and checker.
- **Bugs found late.** The first version of the app used the C++ data for every language, and verification runs were killed on Windows until child processes were started without a console window. Some edge cases were still being fixed in the final week.
- **Time and workload.** One semester was short for three sprints of data mining, and the work was not evenly spread across the team.
- **Correcting earlier claims.** Earlier documents said rows without content were removed before vectorization; the final report and documentation had to be corrected to say they are kept and reported.

## What we would do differently
- Check data quality and review a small sample before running the full analysis, not after.
- Agree on the exact numbers and wording once, in one place, and reuse them in the report, slides and README.
- Split the work more evenly and set earlier internal deadlines.
