"""Clean rerun of the sealed grid into results/rerun1.

Calls scripts/place_one.py as a subprocess (no producer import) with the locked
environment/.venv interpreter, bytecode writing off (-B, PYTHONDONTWRITEBYTECODE)
and an empty bytecode prefix, so no existing __pycache__ is read.
Grid order matches PROTOCOL.md: seeds 1 to 60, arms warm 0.1, random 0.1, 1, 3.
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))
from prt import integrity  # noqa: E402  (toolkit, not producer code)

RUN_DIR = os.path.join(PKG, "results", "rerun1")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
PLACE_ONE = os.path.join(PKG, "scripts", "place_one.py")
ARMS = (("warm", 0.1), ("random", 0.1), ("random", 1.0), ("random", 3.0))


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit("seal check failed: " + "; ".join(problems))
    if os.path.exists(RUN_DIR):
        raise SystemExit("refusing to overwrite results/rerun1")
    os.makedirs(os.path.join(RUN_DIR, "receipts"))
    prefix = os.path.join(RUN_DIR, "empty-pycache-prefix")
    os.makedirs(prefix)
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": prefix,
           "PYTHONHASHSEED": "0"}
    grid = [(s, a, f) for s in range(1, 61) for a, f in ARMS]
    with integrity.open_new(os.path.join(RUN_DIR, "records.jsonl")) as rec:
        for i, (s, start, frac) in enumerate(grid):
            cmd = [PY, "-B", PLACE_ONE, "4", str(s), str(s), str(frac), start]
            r = integrity.run_with_receipt(cmd, os.path.join(RUN_DIR, "receipts", f"{i:04d}.json.gz"), cwd=PKG,
                                           timeout=3600, env=env, inputs=[os.path.join(PKG, "src", "nmplace.py"), PLACE_ONE])
            status = "ok" if r["returncode"] == 0 else "failed"
            integrity.append_progress(os.path.join(RUN_DIR, "progress.jsonl"),
                                      {"i": i, "status": status, "returncode": r["returncode"], "stderr": r["stderr"][-2000:]})
            if status == "ok":
                row = json.loads(r["stdout"])
                row["seconds"] = r["seconds"]
                rec.write(json.dumps(row) + "\n")
                rec.flush()


if __name__ == "__main__":
    sys.exit(main())
