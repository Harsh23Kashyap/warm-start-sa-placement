"""Run one placement instance and print its record as JSON. Usage: place_one.py BITS LAYOUT_SEED SA_SEED BUDGET_FRAC START"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import nmplace  # noqa: E402

bits, layout_seed, sa_seed, frac, start = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
print(json.dumps(nmplace.run_instance(bits, layout_seed, sa_seed, frac, start)))
