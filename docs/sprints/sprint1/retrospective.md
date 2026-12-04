# Sprint 1 Retrospective

## What went well
- Scoping the question to one language (C++) gave us a complete, working pipeline early in the project.
- Using the Git blob SHA for Type-1 made exact copies cheap and certain to detect, so TF-IDF only had to handle near-duplicates.
- Manually inspecting pairs, rather than trusting the scores, surfaced the "empty template" problem in the first sprint.

## Challenges
- The database is very large (44 GB), so even extracting one language took time, and paths had to be adjusted between local machines and Colab.
- The thresholds (0.85 and 0.65) were based on literature and inspection rather than measured precision, so we could not yet say how reliable each tier was.
- The numbers were preliminary: the scripts were changing while the report was being written.

## Changes for Sprint 2
- Investigate the apparently empty `SKILL.md` files before drawing conclusions.
- Extend the analysis from C++ to Java, Python and Rust with the same method, so the languages can be compared.
- Review a sample of pairs per language by hand to measure how often each tier holds real clones.
