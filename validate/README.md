# validate
- validate_extension.py: stdlib-only validator of results/extension-run1 against PROTOCOL.md and results/freeze.json, with 7 corruption tests. Pass `--out <new file>` to rerun it, since it never overwrites.
- rerun_clean.py: clean rerun into results/rerun1.
- compare_rerun.py: compares results/rerun1 with results/extension-run1 and writes results/rerun.json (refuses to overwrite).
