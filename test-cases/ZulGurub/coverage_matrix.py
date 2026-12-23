#!/usr/bin/env python3
"""Zul'Gurub coverage matrix wrapper; the logic is in ../_common/coverage_matrix.py.

    python coverage_matrix.py            # writes COVERAGE.md, reads the latest runs from the runs folder
    python coverage_matrix.py --no-runs  # leaves the run column out
    python coverage_matrix.py --check    # exits 1 if COVERAGE.md is not what the script would write
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))

from coverage_matrix import Config, run

GAPS = {}

CONFIG = Config(
    folder=HERE,
    prefix="zg-",
    title="ZG coverage matrix: SHEET rows against the zg-* card steps",
    raid_name="Zul'Gurub",
    generator_name="zg_cards.py",
    gaps=GAPS,
)

if __name__ == "__main__":
    run(CONFIG, sys.argv[1:])
