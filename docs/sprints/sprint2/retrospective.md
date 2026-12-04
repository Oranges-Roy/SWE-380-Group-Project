# Sprint 2 Retrospective

## What went well
- Keeping the method identical across languages made the results directly comparable, and re-running C++ proved the new pipeline matches Sprint 1 exactly.
- The manual review turned a vague concern ("empty templates") into a measured finding: unfetched content and symlink stubs, counted per tier.
- Automated output checks (`verify_outputs.py`) caught inconsistencies before they reached the report.

## Challenges
- **Scale.** Python has 1.65 million rows. The first attempt ran out of memory on a 16 GB laptop, and the full run took about 19.5 hours on a 64 GB lab machine.
- **File size.** The Python outputs (over 8 million pairs) are too large for GitHub, so only summaries and compressed files are committed.
- **Correcting earlier numbers.** The Sprint 1 chart figures could not be reproduced from the committed Sprint 1 pairs, so they had to be corrected.
- **Interpreting the results.** Missing content changed the meaning of the raw distributions: much of what looked like copying or uniqueness comes from rows with no text.

## Changes for Sprint 3
- Report the distributions over all rows and over rows with content only, side by side.
- Describe the 0.65–0.85 band as template relatedness rather than copying.
- Build the Streamlit app planned in the Sprint 3 roadmap, using the committed summary files so it works without the full database.
