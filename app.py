"""
GitSkills Multi-Language Pipeline & Clone Inspector UI
Course: SWE 380 / CSC 580

Run from the repository root:
    streamlit run app.py

Reads the outputs of src/run_language_pipeline.py in results/<lang>/. The
dashboard works from the committed summary files for every language; the
explorer, star metrics and skill checker also need the large local files
(<lang>_similar_pairs.csv and extracted_skills_<lang>.csv), which are created by
running the pipeline and are not committed.
"""

import hashlib
import os
import re
import sys
import time

import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer

TYPE1, TYPE2, TYPE3, UNIQUE = ("Type-1 (Verbatim)", "Type-2 (Parameterized)",
                               "Type-3 (Semantic)", "Truly Unique")
TYPE2_MIN, TYPE3_MIN = 0.85, 0.65          # same thresholds as the pipeline
CHECKER_MAX_ROWS = 100_000                 # skill checker limit (Python has 1.66 M rows)
PIPELINE_CMD = "python src/run_language_pipeline.py --db agent_skills_release.db --lang {lang}"
LARGE_RUN_ROWS = 200_000                   # above this, the Run tab defaults to a dry run

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import pipeline_runner as runner  # noqa: E402

st.set_page_config(
    page_title="Multi-Language GitSkills Visualizer", layout="wide"
)

st.title("🛡️ Multi-Language GitSkills Pipeline & Clone Inspector")
st.markdown(
    "Explore extracted repository skills across **Python, C++, Java, and Rust**,"
    " analyze clone distributions, inspect star popularity, and test custom"
    " skills."
)

# --- SIDEBAR CONFIGURATION ---
st.sidebar.header("Pipeline & Language Selection")
lang_option = st.sidebar.selectbox(
    "Select Target Language", ["cpp", "python", "java", "rust"]
)
tag = lang_option
pipeline_lang = {"cpp": "c++"}.get(tag, tag)
results_dir = os.path.join("results", tag)


def first_existing(*paths):
    return next((p for p in paths if p and os.path.exists(p)), None)


default_pairs_path = os.path.join(results_dir, f"{tag}_similar_pairs.csv")
# Each language uses its own extraction; C++ falls back to the committed Sprint 1 sample.
default_raw_path = first_existing(
    os.path.join(results_dir, f"extracted_skills_{tag}.csv"),
    os.path.join("data", "samples", "extracted_skills_sample.zip") if tag == "cpp" else None,
) or os.path.join(results_dir, f"extracted_skills_{tag}.csv")

pairs_path = st.sidebar.text_input("Similar Pairs CSV Path", value=default_pairs_path, key=f"pairs_{tag}")
raw_path = st.sidebar.text_input("Raw Skills CSV Path", value=default_raw_path, key=f"raw_{tag}")


def clean(path):
    return path.strip().strip("'\"")


# --- DATA LOADING WITH ERROR HANDLING ---
@st.cache_data(show_spinner="Loading extracted skills ...")
def load_raw(r_path, with_content):
    """One row per skill occurrence. Content is only loaded when the skill checker needs it."""
    r_path = clean(r_path)
    if not os.path.exists(r_path):
        return None
    cols = ["repo_full_name", "name", "file_sha", "stars"] + (["content"] if with_content else [])
    return pd.read_csv(r_path, usecols=cols, dtype={"file_sha": str, "repo_full_name": str, "name": str})


@st.cache_data(show_spinner="Loading similar pairs ...")
def load_pairs(p_path, r_path):
    p_path = clean(p_path)
    if not os.path.exists(p_path):
        return None
    pairs_df = pd.read_csv(p_path, float_precision="round_trip")
    raw_df = load_raw(r_path, with_content=False)
    if raw_df is not None:
        # Map maximum stars per file_sha
        sha_stars = raw_df.groupby("file_sha")["stars"].max().to_dict()
        pairs_df["skill_a_stars"] = pairs_df["skill_a_sha"].map(sha_stars).fillna(0)
        pairs_df["skill_b_stars"] = pairs_df["skill_b_sha"].map(sha_stars).fillna(0)
        pairs_df["combined_stars"] = pairs_df["skill_a_stars"] + pairs_df["skill_b_stars"]
    return pairs_df


def missing_data_notice(what):
    if tag == "python" and not python_ok and os.path.exists(clean(pairs_path)):
        st.info(f"{what} need the large Python files. Tick **Load large Python files** in the sidebar.")
        return
    st.warning(
        f"⚠️ {what} for **{lang_option}** need the large pipeline outputs, which are not on this "
        "computer. They are not committed (GitHub's file-size limit); generate them by running the pipeline:"
    )
    cmd = PIPELINE_CMD.format(lang=pipeline_lang)
    if tag == "python":
        cmd += " --max-cells 300000000"
        st.info("Python needs a 64 GB machine and about 19 hours for the full run.")
    st.code(cmd, language="bash")


# Large Python files are only loaded on request.
python_ok = tag != "python" or st.sidebar.checkbox(
    "Load large Python files (≈7 GB on disk, several minutes)", value=False,
    help="Needed for star metrics and the explorer. The dashboard works without it.")
raw_df = load_raw(raw_path, with_content=False) if python_ok else None

# --- TABS NAVIGATION ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Corpus Dashboard", "🔍 Similarity & Stars Explorer", "🧪 External Skill Checker",
     "▶️ Run Pipeline"]
)

# --- TAB 1: CORPUS DASHBOARD ---
with tab1:
    st.header(f"Dataset Overview & Categorization: {lang_option.upper()}")

    dist_path = os.path.join(results_dir, "clone_distribution.csv")
    breakdown_path = os.path.join(results_dir, "content_breakdown.csv")

    if os.path.exists(dist_path):
        dist_df = pd.read_csv(dist_path, index_col=0)
        total_occurrences = int(dist_df.loc["Total", "count"])

        # Pair counts come from the distribution-independent pairs file when it is present.
        pairs_df = load_pairs(pairs_path, raw_path) if python_ok else None

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Skill Occurrences", f"{total_occurrences:,}")
        if pairs_df is not None:
            t2_count = int((pairs_df["clone_type"] == TYPE2).sum())
            t3_count = int((pairs_df["clone_type"] == TYPE3).sum())
            col2.metric("Total Similar Pairs", f"{len(pairs_df):,} ({t2_count:,} T2 + {t3_count:,} T3)")
        else:
            col2.metric("Total Similar Pairs", "N/A")
        if raw_df is not None:
            repos = raw_df.drop_duplicates("repo_full_name")
            col3.metric("Unique Repositories", f"{len(repos):,}")
            # Each repository's stars counted once, not once per skill file it contains
            col4.metric("Total Star Reach", f"{int(repos['stars'].fillna(0).sum()):,}")
        else:
            col3.metric("Unique Repositories", "N/A")
            col4.metric("Total Star Reach", "N/A")

        st.subheader("Clone Distribution Summary")
        st.bar_chart(dist_df.drop("Total", errors="ignore")["count"])
        st.dataframe(dist_df, width="stretch")

        if os.path.exists(breakdown_path):
            st.subheader("Data Hygiene & Content Breakdown Audit")
            st.caption("Rows with no content were never fetched into the database (content_fetched = 0); "
                       "symlink stubs are files that only hold a symlink's target path.")
            breakdown_df = pd.read_csv(breakdown_path, index_col=0)
            st.dataframe(breakdown_df, width="stretch")
        if raw_df is None or pairs_df is None:
            missing_data_notice("Star metrics and pair counts")
    else:
        missing_data_notice("The clone distribution and charts")

# --- TAB 2: SIMILARITY & STARS EXPLORER ---
with tab2:
    st.header("Filtered Clone Pairs & Star Popularity Explorer")
    st.markdown("Filter clone pairs by similarity and sort them by repository star reach.")

    pairs_df = load_pairs(pairs_path, raw_path) if python_ok else None
    if pairs_df is None:
        missing_data_notice("The pair explorer and star sorting")
    else:
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            available_types = ["All"] + sorted(pairs_df["clone_type"].unique())
            selected_type = st.selectbox("Filter by Clone Type", available_types)
        with col_f2:
            # Pairs are only stored at or above the Type-3 threshold
            min_score = st.slider("Minimum Similarity Score", TYPE3_MIN, 1.0, 0.75, 0.01)
        with col_f3:
            sort_by_option = st.selectbox(
                "Sort By",
                ["Highest Stars (Popularity)", "Highest Similarity Score"]
            )

        # Filter dataset
        filtered_df = pairs_df[pairs_df["similarity_score"] >= min_score]
        if selected_type != "All":
            filtered_df = filtered_df[filtered_df["clone_type"] == selected_type]

        # Apply sorting
        if sort_by_option == "Highest Stars (Popularity)" and "combined_stars" in filtered_df.columns:
            filtered_df = filtered_df.sort_values(by="combined_stars", ascending=False)
        else:
            filtered_df = filtered_df.sort_values(by="similarity_score", ascending=False)

        st.write(f"Showing {len(filtered_df):,} matching pairs:")

        display_cols = [
            c
            for c in [
                "skill_a_name",
                "skill_b_name",
                "similarity_score",
                "clone_type",
                "combined_stars",
                "skill_a_stars",
                "skill_b_stars",
            ]
            if c in filtered_df.columns
        ]
        st.dataframe(filtered_df[display_cols].head(5000), width="stretch")
        if len(filtered_df) > 5000:
            st.caption("Showing the first 5,000 rows.")


# --- TAB 3: EXTERNAL SKILL CHECKER ---
def git_blob_sha(data: bytes) -> str:
    """The SHA git stores for a file's contents: the same value as file_sha in the database."""
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


@st.cache_resource(show_spinner="Fitting the TF-IDF model for this language ...")
def checker_model(r_path):
    """Same set-up as the pipeline: one document per distinct file (first fetched
    content of each SHA), TfidfVectorizer(stop_words='english', min_df=1)."""
    raw = load_raw(r_path, with_content=True)
    if raw is None:
        return None
    raw = raw.assign(content=raw["content"].fillna("").astype(str))
    # First occurrence of each SHA, empty ones included: they count towards IDF in the pipeline too.
    docs = (raw.drop_duplicates("file_sha")
            .reset_index(drop=True)[["file_sha", "name", "repo_full_name", "content"]])
    stars = raw.groupby("file_sha")["stars"].max()
    docs["stars"] = docs["file_sha"].map(stars).fillna(0).astype(int)
    vectorizer = TfidfVectorizer(stop_words="english", min_df=1)
    matrix = vectorizer.fit_transform(docs["content"].tolist())
    known = raw.groupby("file_sha").agg(copies=("file_sha", "size"),
                                        repos=("repo_full_name", "nunique"))
    return vectorizer, matrix, docs, known


def classify(score):
    return TYPE2 if score >= TYPE2_MIN else TYPE3 if score >= TYPE3_MIN else UNIQUE


with tab3:
    st.header("Bring Your Own Skill (BYOS)")
    st.markdown(
        "Upload or paste a custom `SKILL.md` file to check its similarity"
        f" against your **{lang_option.upper()}** corpus."
    )
    st.caption(
        "Uses the pipeline's method: **Type-1** means a byte-identical file (same git SHA) already exists; "
        f"otherwise TF-IDF cosine similarity gives **Type-2** (≥ {TYPE2_MIN}), **Type-3** (≥ {TYPE3_MIN}) "
        "or **Truly Unique**. Upload the file for an exact Type-1 check: pasted text can change line "
        "endings, which changes the SHA."
    )

    uploaded_file = st.file_uploader("Upload custom skill file", type=["md", "txt"])
    raw_text = st.text_area("...or paste skill text content here:")

    target_bytes = b""
    if uploaded_file is not None:
        target_bytes = uploaded_file.getvalue()
    elif raw_text.strip():
        target_bytes = raw_text.encode("utf-8")

    rows = (int(pd.read_csv(os.path.join(results_dir, "clone_distribution.csv"), index_col=0).loc["Total", "count"])
            if os.path.exists(os.path.join(results_dir, "clone_distribution.csv")) else None)
    too_big = rows is not None and rows > CHECKER_MAX_ROWS

    if too_big:
        st.info(f"The skill checker is limited to languages with up to {CHECKER_MAX_ROWS:,} skill occurrences; "
                f"{lang_option.upper()} has {rows:,}, which needs far more memory than a laptop to model.")
    elif st.button("Run Similarity Analysis"):
        if not target_bytes:
            st.warning("Please upload a file or paste content first.")
        else:
            model = checker_model(raw_path)
            if model is None:
                missing_data_notice("The skill checker")
            else:
                vectorizer, matrix, docs, known = model
                with_text = int((docs["content"].str.strip() != "").sum())
                st.success(f"Analyzing against {lang_option.upper()} extracted corpus "
                           f"({len(docs):,} distinct skill files, {with_text:,} with content)...")

                sha = git_blob_sha(target_bytes)
                if sha in known.index:
                    copies, repos = int(known.at[sha, "copies"]), int(known.at[sha, "repos"])
                    st.error(
                        f"🔴 **{TYPE1}**: this exact file already exists in the corpus "
                        f"({copies:,} {'copy' if copies == 1 else 'copies'} in "
                        f"{repos:,} {'repository' if repos == 1 else 'repositories'})."
                    )

                target_text = target_bytes.decode("utf-8", errors="replace")
                sims = (matrix @ vectorizer.transform([target_text]).T).toarray().ravel()
                top = docs.assign(similarity_score=sims).nlargest(5, "similarity_score")
                top = top[(top["file_sha"] != sha) & (top["similarity_score"] > 0)]  # identical file reported above
                max_score = float(top["similarity_score"].iloc[0]) if len(top) else 0.0

                st.metric("Highest Similarity Score", f"{max_score:.4f}")
                if sha not in known.index:
                    verdict = classify(max_score)
                    if verdict == TYPE2:
                        st.warning(f"🟠 **{TYPE2}**: High structural similarity detected.")
                    elif verdict == TYPE3:
                        st.info(f"🔵 **{TYPE3}**: Shared concepts or logic detected.")
                    else:
                        st.success(f"🟢 **{UNIQUE}**: Low similarity with existing corpus items.")

                st.subheader("Closest Matches in Corpus")
                top = top.assign(clone_type=top["similarity_score"].map(classify))
                st.dataframe(
                    top[["name", "repo_full_name", "stars", "similarity_score", "clone_type"]]
                    .rename(columns={"name": "skill_name", "repo_full_name": "repository"}),
                    width="stretch", hide_index=True)


# --- TAB 4: RUN PIPELINE ---
@st.cache_data(show_spinner="Counting skills per language in the database ...")
def db_languages(db_path):
    return runner.language_counts(db_path)


STAGE_LABELS = ["Extract skills from the database", "Type-1 (identical SHA)",
                "Type-2 / Type-3 (TF-IDF cosine)", "Categorise and plot", "Verify outputs"]


def run_results(s, lang):
    """What a finished run produced: dry-run estimates, or verification and the new distribution."""
    out_dir = s["out_dir"].replace(os.sep, "/")
    if s["crashed"]:
        st.error("The run ended without finishing (the process is gone). Existing results were not changed; "
                 "see the log below.")
        return
    if s["pipeline_exit"] != 0:
        st.error(f"The pipeline failed (exit code {s['pipeline_exit']}). Existing results in `{out_dir}/` "
                 "were not changed; see the log below.")
        return
    if s["dry_run"]:
        est = {}
        for line in s["estimates"]:
            m = re.match(r"estimated (pairs|memory for pairs|comparison time)[^:]*: (.+)", line)
            if m:
                est[m.group(1)] = m.group(2)
        st.success("Dry run finished: estimates below. Untick dry run to do the full run.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Estimated similar pairs", est.get("pairs", "?"))
        c2.metric("Memory for pairs", est.get("memory for pairs", "?"))
        c3.metric("Comparison time", est.get("comparison time", "?").split(" (")[0])
        st.caption("Time estimates are a lower bound: the Python run took about 75% longer than estimated.")
        return

    checks = [re.match(r"(PASS|FAIL)\s+(.+?)(?:\s{2}\((.*)\))?$", ln) for ln in s["verify_lines"]]
    table = pd.DataFrame([{"result": "✅ PASS" if m.group(1) == "PASS" else "❌ FAIL", "check": m.group(2),
                           "detail": m.group(3) or ""} for m in checks if m])
    if s["verify_exit"] == 0:
        st.success(f"Finished and verified: {s['summary']}. The outputs are in `{out_dir}/`.")
    else:
        st.error(f"Verification failed ({s['summary']}). The new outputs were kept in staging; "
                 f"`{out_dir}/` was not changed.")
    with st.expander("Verification checks", expanded=s["verify_exit"] != 0):
        st.dataframe(table, width="stretch", hide_index=True)

    dist_path = os.path.join(s["out_dir"], "clone_distribution.csv")
    if s["verify_exit"] == 0 and os.path.exists(dist_path):
        st.markdown("**Clone distribution from this run**")
        dist = pd.read_csv(dist_path, index_col=0)
        c1, c2 = st.columns([1, 1])
        c1.dataframe(dist, width="stretch")
        c2.bar_chart(dist.drop("Total", errors="ignore")["count"])
        if s["root"] == "results":
            st.caption(f"Pick **{runner.lang_tag(lang)}** in the sidebar to explore these results in the other tabs.")


@st.fragment(run_every=2)
def run_panel(db, lang, t2, t3, cells, dry):
    """Start button plus a live view of the background run, refreshed every 2 seconds."""
    s = runner.read_status(lang, t2, t3)
    if not s["running"] and st.button("Start run", type="primary", key="run_start"):
        state = runner.start_run(db, lang, t2, t3, cells, dry)
        st.success(f"Started {'a dry run' if dry else 'a full run'} for **{lang}** (pid {state['pid']}).")
        s = runner.read_status(lang, t2, t3)
    st.divider()
    if not s["exists"]:
        st.caption(f"No run has been started for {lang} with these thresholds yet.")
        return
    label = f"{lang}" + (" (dry run)" if s["dry_run"] else "")
    if s["running"]:
        st.subheader(f"Running: {label}")
    elif s["stopped"]:
        st.subheader(f"Stopped: {label}")
    elif s["crashed"]:
        st.subheader(f"Ended unexpectedly: {label}")
    else:
        st.subheader(f"Last run: {label}")

    n_stages = 3 if s["dry_run"] else 5
    ok = s["done"] and s["pipeline_exit"] == 0 and (s["dry_run"] or s["verify_exit"] == 0)
    for i, name in enumerate(STAGE_LABELS[:n_stages], start=1):
        if ok or s["stage"] > i:
            icon = "✅"
        elif s["stage"] == i:
            icon = "⏳" if s["running"] else "⏹️" if s["stopped"] else "❌"
        else:
            icon = "⬜"
        st.markdown(f"{icon} **{i}. {name}**")
        if i == 3 and s["compared"] and (s["running"] or s["stage"] == 3):
            done_n, total_n = s["compared"]
            st.progress(min(s["progress"], 1.0),
                        text=f"compared {done_n:,} / {total_n:,} distinct files, {s['pairs_so_far']:,} pairs so far")

    if s["done"] or s["crashed"]:
        run_results(s, lang)

    if s.get("started"):
        if s["running"]:
            seconds = int(time.time() - s["started"])
        elif s["done"] and s["elapsed_s"] is not None:
            seconds = s["elapsed_s"]
        else:  # stopped or ended unexpectedly: the log's last write is when it ended
            seconds = int(os.path.getmtime(s["log_path"]) - s["started"])
        st.caption(f"Elapsed: {seconds // 3600} h {seconds % 3600 // 60} min {seconds % 60} s"
                   + (f" | pid {s['pid']}" if s["running"] else ""))
    if s["running"] and st.button("Stop run", key=f"stop_{lang}"):
        runner.stop_run(lang, t2, t3)
        st.rerun(scope="fragment")
    with st.expander("Log", expanded=s["running"]):
        st.code(s["log_tail"] or "(empty)", language="text")


with tab4:
    st.header("Run the Pipeline")
    st.markdown(
        "Run `src/run_language_pipeline.py` for a language in the background, then check the outputs "
        "with `src/verify_outputs.py`. The run keeps going if you close this page."
    )

    db_path = st.text_input("Database path", value="agent_skills_release.db", key="run_db")
    if not os.path.exists(clean(db_path)):
        st.warning("Database not found. Download `agent_skills_release.db` (see the README) and give its path here.")
    else:
        counts = dict(db_languages(clean(db_path)))
        names = list(counts)
        default = names.index(pipeline_lang) if pipeline_lang in names else 0
        run_lang = st.selectbox("Language", names, index=default,
                                format_func=lambda n: f"{n} ({counts[n]:,} skill occurrences)", key="run_lang")
        rows = counts[run_lang]

        col_a, col_b = st.columns(2)
        with col_a:
            run_t2 = st.number_input("Type-2 threshold", 0.65, 1.0, runner.DEFAULT_T2, 0.01, key="run_t2")
            run_t3 = st.number_input("Type-3 threshold", 0.0, 1.0, runner.DEFAULT_T3, 0.01, key="run_t3")
        with col_b:
            run_cells = st.selectbox(
                "Chunk size (--max-cells)", [20_000_000, 100_000_000, 300_000_000],
                format_func=lambda c: f"{c:,}" + {20_000_000: " (16 GB laptop)", 100_000_000: "",
                                                   300_000_000: " (64 GB machine)"}.get(c, ""), key="run_cells")
            large = rows > LARGE_RUN_ROWS
            run_dry = st.checkbox("Dry run (estimate pairs, memory and time, then stop)", value=large,
                                  key=f"run_dry_{run_lang}")

        if large:
            st.warning(f"**{run_lang}** has {rows:,} skill occurrences. A full run needs a large-memory machine "
                       "(Python: 64 GB and about 19 hours). Start with a dry run to see the estimate.")
        if run_t3 >= run_t2:
            st.error("The Type-3 threshold must be lower than the Type-2 threshold.")
        else:
            out_root = runner.results_root(run_t2, run_t3)
            st.caption(f"Outputs go to `{out_root.replace(os.sep, '/')}/{runner.lang_tag(run_lang)}/`"
                       + ("" if out_root == "results" else " (custom thresholds: the committed results are not touched)")
                       + ". They only replace existing files there once verification passes.")
            run_panel(clean(db_path), run_lang, run_t2, run_t3, run_cells, run_dry)
