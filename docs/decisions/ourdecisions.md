# Our Decisions

Key project decisions, in the order we made them.

## Sprint 1
- **Our language of choice is C++,** as we have the most experience with C++.
- **Python will be used to sort data** and make our project more feasible.
- **Clone tiers and thresholds:** Type-1 by identical Git blob SHA; Type-2 at TF-IDF cosine ≥ 0.85; Type-3 at 0.65–0.85; everything else Truly Unique.

## Sprint 2
- **We are going to branch out to more than just C++** and report findings for the following languages: C++, Java, Python and Rust.
- **Keep the method fixed across languages:** the same SQL filter, SHA-based Type-1, TF-IDF settings and 0.85 / 0.65 thresholds as the Sprint 1 C++ run, so results are comparable.
- **Analyze each language separately** rather than pooling them, so Python's size does not hide the smaller languages.
- **We will conduct manual review of all results,** taking a sample of 30 pairs from each language (10 per clone type).
- **Keep rows without fetched content and symlink stubs in the counts** and report them per tier (`content_breakdown.csv`) instead of removing them, since removing them would change the Type-1 counts.
- **Do not commit the database or the large result files** (GitHub rejects files over 100 MB); they are listed in `.gitignore`.

## Sprint 3
- **Build a Streamlit app** for exploring the results and checking external skills; see the [Sprint 3 roadmap](Sprint3Roadmap.md).
- **The app's skill checker must give the same answers as the pipeline:** exact SHA match for Type-1 and the pipeline's TF-IDF settings for Type-2/3.
- **Runs started from the app only replace committed results after verification passes;** runs with custom thresholds write to `results/runs/` instead.
