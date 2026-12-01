# Environment

Fresh machine setup (macOS or Linux, uv installed):

    cd environment
    uv sync            # installs Python 3.13 and pytest 8.3.3 from uv.lock
    cd ..
    environment/.venv/bin/python -m pytest -q tests

Run one instance: `environment/.venv/bin/python scripts/place_one.py BITS LAYOUT_SEED SA_SEED BUDGET_FRAC START` with START `random` or `warm`.

The sealed evaluation is `scripts/run_extension.py`. It checks results/freeze.json first and refuses to write into an existing run directory. It reads the toolkit's `prt.integrity` module from `~/workspace/Personal/professor-research/toolkit`; on another machine, copy that module or edit the path in scripts/runlib.py.
