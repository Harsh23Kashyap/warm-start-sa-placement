"""Shared runner plumbing: one receipt per instance, write-once outputs, JSONL progress."""
import json
import os
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))
from prt import integrity  # noqa: E402

PLACE_ONE = os.path.join(PKG, "scripts", "place_one.py")


def run_grid(run_dir, grid):
    """grid: list of (bits, layout_seed, sa_seed, budget_frac, start). Refuses to reuse an existing run_dir."""
    out_dir = os.path.join(PKG, run_dir)
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite existing results in {run_dir}")
    os.makedirs(os.path.join(out_dir, "receipts"))
    progress = os.path.join(out_dir, "progress.jsonl")
    with integrity.open_new(os.path.join(out_dir, "records.jsonl")) as rec:
        for i, (bits, ls, ss, frac, start) in enumerate(grid):
            cmd = [sys.executable, PLACE_ONE, str(bits), str(ls), str(ss), str(frac), start]
            r = integrity.run_with_receipt(cmd, os.path.join(out_dir, "receipts", f"{i:04d}.json.gz"), cwd=PKG,
                                           timeout=3600, env={"PATH": "/usr/bin:/bin"},
                                           inputs=[os.path.join(PKG, "src", "nmplace.py"), PLACE_ONE])
            if r["returncode"] != 0:
                integrity.append_progress(progress, {"i": i, "status": "failed", "returncode": r["returncode"], "stderr": r["stderr"][-2000:]})
                continue
            row = json.loads(r["stdout"])
            row["seconds"] = r["seconds"]
            rec.write(json.dumps(row) + "\n")
            rec.flush()
            integrity.append_progress(progress, {"i": i, "status": "ok", "t": time.time(), "psi_r": row["psi_r"], "seconds": r["seconds"]})
    return out_dir
