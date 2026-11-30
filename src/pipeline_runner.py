"""
Run the clone-detection pipeline in the background and report its progress.

Used by the Streamlit app's "Run Pipeline" tab, and usable on its own:

    python src/pipeline_runner.py --db agent_skills_release.db --lang java --start
    python src/pipeline_runner.py --lang java --status
    python src/pipeline_runner.py --lang java --stop

A run is a detached worker process that runs src/run_language_pipeline.py and,
when that succeeds (and it was not a dry run), src/verify_outputs.py. Outputs are
written to a staging folder and only replace the files in <results>/<lang>/ once
verification passes. Progress goes to <results>/<lang>/ui_run.log, so a run keeps
going if the browser or the app is closed, and its state can be read back at any time.

With the default thresholds (0.85 / 0.65) outputs go to results/<lang>/, exactly
where the command-line pipeline writes them. Other thresholds go to
results/runs/t2_<x>_t3_<y>/<lang>/ so the committed results are never overwritten.
"""

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DEFAULT_T2, DEFAULT_T3 = 0.85, 0.65
DONE_MARK, STOP_MARK = "### DONE", "### STOPPED"
STAGES = ["Extract", "Type-1", "TF-IDF", "Categorise", "Verify"]
# Windows: run every child without a console window, so none pops up and none can be
# closed (closing one kills the process with 0xC000013A).
NO_WINDOW = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}


def lang_tag(lang: str) -> str:
    return lang.lower().replace("+", "p").replace("#", "sharp")


def results_root(type2: float, type3: float, base: str = "results") -> str:
    """results/ for the default thresholds, a separate folder for anything else."""
    if (round(type2, 4), round(type3, 4)) == (DEFAULT_T2, DEFAULT_T3):
        return base
    return os.path.join(base, "runs", f"t2_{type2:.2f}_t3_{type3:.2f}")


def run_files(root: str, lang: str):
    d = os.path.join(root, lang_tag(lang))
    return d, os.path.join(d, "ui_run.log"), os.path.join(d, "ui_run.json")


def language_counts(db_path: str, limit: int = 40):
    """(language, skill occurrences) per repo language, largest first, via the repo index."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        return conn.execute(
            """SELECT LOWER(r.language) AS lang, COUNT(*) AS n
               FROM artifacts a INDEXED BY idx_artifacts_repo
               JOIN repos r ON a.repo_full_name = r.full_name
               WHERE r.language IS NOT NULL AND r.language != ''
               GROUP BY lang ORDER BY n DESC LIMIT ?""", (limit,)).fetchall()
    finally:
        conn.close()


def pid_alive(pid: int) -> bool:
    try:
        import psutil
        return psutil.pid_exists(pid) and psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
    except ImportError:
        pass
    except Exception:
        return False
    if os.name == "nt":
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


# ------------------------------------------------------------------ worker
def worker(args):
    """Runs in the detached process: pipeline, then verification, then a DONE marker.

    Outputs are written to a staging folder and only moved into <root>/<lang>/ once the
    pipeline has finished and verification has passed, so a stopped, crashed or failing
    run never leaves half-written files in place of good ones.
    """
    out_dir, log_path, _ = run_files(args.root, args.lang)
    staging_root = os.path.join(args.root, ".staging")
    staging_dir = os.path.join(staging_root, lang_tag(args.lang))
    os.makedirs(staging_dir, exist_ok=True)
    for name in os.listdir(staging_dir):  # leftovers from an earlier stopped run
        os.remove(os.path.join(staging_dir, name))
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
    cmd = [sys.executable, os.path.join(HERE, "run_language_pipeline.py"), "--db", args.db, "--lang", args.lang,
           "--out", staging_dir, "--type2", str(args.type2), "--type3", str(args.type3),
           "--max-cells", str(args.max_cells)]
    if args.dry_run:
        cmd.append("--dry-run")
    with open(log_path, "a", encoding="utf-8") as log:
        log.write(f"$ {' '.join(cmd[1:])}\n")
        log.flush()
        t0 = time.time()
        pipeline_rc = subprocess.call(cmd, cwd=REPO, stdout=log, stderr=subprocess.STDOUT, env=env, **NO_WINDOW)
        verify_rc = ""
        if pipeline_rc == 0 and not args.dry_run:
            log.write("[5/5] Verifying outputs ...\n")
            log.flush()
            vcmd = [sys.executable, os.path.join(HERE, "verify_outputs.py"), "--lang", args.lang,
                    "--results", staging_root, "--type2", str(args.type2), "--type3", str(args.type3)]
            verify_rc = subprocess.call(vcmd, cwd=REPO, stdout=log, stderr=subprocess.STDOUT, env=env, **NO_WINDOW)
            if verify_rc == 0:
                moved = 0
                for name in os.listdir(staging_dir):
                    os.replace(os.path.join(staging_dir, name), os.path.join(out_dir, name))
                    moved += 1
                log.write(f"Moved {moved} verified output files into {out_dir}\n")
            else:
                log.write(f"Verification failed: outputs left in {staging_dir}; {out_dir} was not changed\n")
        log.write(f"{DONE_MARK} pipeline_exit={pipeline_rc} verify_exit={verify_rc} "
                  f"elapsed_s={int(time.time() - t0)}\n")


# ------------------------------------------------------------- controller
def start_run(db, lang, type2=DEFAULT_T2, type3=DEFAULT_T3, max_cells=20_000_000, dry_run=False, base="results"):
    """Start a detached worker. Returns the run's state dict; refuses if one is already running."""
    root = results_root(type2, type3, base)
    status = read_status(lang, type2, type3, base)
    if status["running"]:
        raise RuntimeError(f"A run for {lang} is already in progress (pid {status['pid']}).")
    out_dir, log_path, state_path = run_files(root, lang)
    os.makedirs(out_dir, exist_ok=True)
    open(log_path, "w", encoding="utf-8").close()
    cmd = [sys.executable, os.path.abspath(__file__), "--worker", "--db", os.path.abspath(db), "--lang", lang,
           "--root", root, "--type2", str(type2), "--type3", str(type3), "--max-cells", str(max_cells)]
    if dry_run:
        cmd.append("--dry-run")
    kw = {"cwd": REPO, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    else:
        kw["start_new_session"] = True
    proc = subprocess.Popen(cmd, **kw)
    state = {"pid": proc.pid, "lang": lang, "root": root, "db": os.path.abspath(db), "type2": type2,
             "type3": type3, "max_cells": max_cells, "dry_run": dry_run, "started": time.time()}
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f)
    return state


def stop_run(lang, type2=DEFAULT_T2, type3=DEFAULT_T3, base="results"):
    status = read_status(lang, type2, type3, base)
    if not status["running"]:
        return False
    if os.name == "nt":
        subprocess.call(["taskkill", "/PID", str(status["pid"]), "/T", "/F"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        import signal
        os.killpg(os.getpgid(status["pid"]), signal.SIGTERM)
    with open(status["log_path"], "a", encoding="utf-8") as log:
        log.write(f"{STOP_MARK} by user\n")
    return True


def read_status(lang, type2=DEFAULT_T2, type3=DEFAULT_T3, base="results"):
    """Parse a run's log into stage, progress, verification lines and final state."""
    root = results_root(type2, type3, base)
    out_dir, log_path, state_path = run_files(root, lang)
    st = {"exists": os.path.exists(state_path), "running": False, "done": False, "stopped": False,
          "out_dir": out_dir, "root": root, "log_path": log_path, "pid": None, "stage": 0, "progress": 0.0,
          "compared": None, "pairs_so_far": None, "pipeline_exit": None, "verify_exit": None,
          "elapsed_s": None, "dry_run": False, "estimates": [], "verify_lines": [], "summary": "", "log_tail": ""}
    if not st["exists"]:
        return st
    with open(state_path, encoding="utf-8") as f:
        state = json.load(f)
    st.update(pid=state["pid"], dry_run=state.get("dry_run", False), started=state.get("started"))
    text = open(log_path, encoding="utf-8", errors="replace").read() if os.path.exists(log_path) else ""
    lines = text.splitlines()
    st["log_tail"] = "\n".join(lines[-15:])
    for i in range(1, 6):
        if f"[{i}/" in text:
            st["stage"] = i
    m = re.findall(r"compared ([\d,]+)/([\d,]+) distinct files, ([\d,]+) pairs", text)
    if m:
        done_n, total_n, pairs = (int(x.replace(",", "")) for x in m[-1])
        st.update(compared=(done_n, total_n), pairs_so_far=pairs, progress=done_n / max(total_n, 1))
    st["estimates"] = [ln.strip() for ln in lines if ln.strip().startswith(("sampled ", "estimated "))]
    st["verify_lines"] = [ln.strip() for ln in lines if ln.strip().startswith(("PASS", "FAIL"))]
    passed = [ln for ln in lines if "checks passed" in ln]
    st["summary"] = passed[-1].strip() if passed else ""
    d = re.search(rf"{DONE_MARK} pipeline_exit=(\S*) verify_exit=(\S*) elapsed_s=(\d+)", text)
    if d:
        st.update(done=True, pipeline_exit=int(d.group(1)) if d.group(1) else None,
                  verify_exit=int(d.group(2)) if d.group(2) else None, elapsed_s=int(d.group(3)))
    st["stopped"] = STOP_MARK in text
    st["running"] = not st["done"] and not st["stopped"] and pid_alive(state["pid"])
    st["crashed"] = not st["running"] and not st["done"] and not st["stopped"]
    return st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True)
    ap.add_argument("--db", default="agent_skills_release.db")
    ap.add_argument("--type2", type=float, default=DEFAULT_T2)
    ap.add_argument("--type3", type=float, default=DEFAULT_T3)
    ap.add_argument("--max-cells", type=int, default=20_000_000)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--root", default=None, help=argparse.SUPPRESS)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--start", action="store_true", help="start a background run")
    mode.add_argument("--status", action="store_true", help="show the run's progress")
    mode.add_argument("--stop", action="store_true", help="stop a running run")
    mode.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.worker:
        worker(args)
    elif args.start:
        s = start_run(args.db, args.lang, args.type2, args.type3, args.max_cells, args.dry_run)
        print(f"started {args.lang} (pid {s['pid']}); log: {run_files(s['root'], args.lang)[1]}")
    elif args.stop:
        print("stopped" if stop_run(args.lang, args.type2, args.type3) else "no run in progress")
    else:
        s = read_status(args.lang, args.type2, args.type3)
        keys = ("exists", "running", "done", "stopped", "crashed", "stage", "progress", "compared",
                "pairs_so_far", "pipeline_exit", "verify_exit", "elapsed_s", "summary")
        print(json.dumps({k: s.get(k) for k in keys}, indent=1))
        print(s["log_tail"])


if __name__ == "__main__":
    main()
