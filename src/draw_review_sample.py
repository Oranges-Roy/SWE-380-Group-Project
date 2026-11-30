"""
Draw a new validation sample for manual review, excluding pairs already reviewed.

Takes 10 Type-1, 10 Type-2 and 10 Type-3 pairs (by default) from a language's
pipeline outputs with a fixed seed, skipping every pair in the earlier samples
(and, for Type-1, every SHA already reviewed), so the new sample does not
overlap the first one.

Usage:
    python src/draw_review_sample.py --lang java --seed 2026
    -> results/java/validation_sample_30_seed2026.csv
"""

import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_language_pipeline import TYPE1, TYPE2, TYPE3  # noqa: E402

COLS = ["skill_a_sha", "skill_a_name", "skill_b_sha", "skill_b_name", "similarity_score", "clone_type"]


def read_csv(path, **kw):
    return pd.read_csv(path, float_precision="round_trip", **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--n", type=int, default=10, help="pairs per clone type")
    ap.add_argument("--results", default="results")
    ap.add_argument("--exclude", nargs="*", default=None,
                    help="earlier sample CSVs to exclude (default: the folder's validation_sample_30.csv, "
                         "plus results/validation_sample_30.csv for C++)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    tag = args.lang.lower().replace("+", "p").replace("#", "sharp")
    d = os.path.join(args.results, tag)
    exclude = args.exclude
    if exclude is None:
        exclude = [os.path.join(d, "validation_sample_30.csv")]
        if tag == "cpp":
            exclude.append(os.path.join(args.results, "validation_sample_30.csv"))  # Sprint 1 sample
    exclude = [p for p in exclude if os.path.exists(p)]
    seen = pd.concat([read_csv(p) for p in exclude]) if exclude else pd.DataFrame(columns=COLS)
    seen_pairs = set(zip(seen["skill_a_sha"], seen["skill_b_sha"]))
    seen_t1_shas = set(seen.loc[seen["clone_type"] == TYPE1, "skill_a_sha"])

    t1_path = next(p for p in (os.path.join(d, f"{tag}_type1_pairs.csv"),
                               os.path.join(d, f"{tag}_type1_pairs.csv.gz")) if os.path.exists(p))
    t1 = read_csv(t1_path)
    t1 = t1[~t1["skill_a_sha"].isin(seen_t1_shas)]
    pairs = read_csv(os.path.join(d, f"{tag}_similar_pairs.csv"))
    pairs = pairs[[k not in seen_pairs for k in zip(pairs["skill_a_sha"], pairs["skill_b_sha"])]]

    parts = [t1.sample(n=min(args.n, len(t1)), random_state=args.seed)]
    for kind in (TYPE2, TYPE3):
        p = pairs[pairs["clone_type"] == kind]
        parts.append(p.sample(n=min(args.n, len(p)), random_state=args.seed))
    sample = pd.concat(parts)[COLS].reset_index(drop=True)

    out = args.out or os.path.join(d, f"validation_sample_30_seed{args.seed}.csv")
    sample.to_csv(out, index=False)
    overlap = sum(k in seen_pairs for k in zip(sample["skill_a_sha"], sample["skill_b_sha"]))
    print(f"{tag}: wrote {out} ({sample['clone_type'].value_counts().to_dict()}), "
          f"excluded {len(seen_pairs)} earlier pairs from {len(exclude)} file(s); overlap with them: {overlap}")


if __name__ == "__main__":
    main()
