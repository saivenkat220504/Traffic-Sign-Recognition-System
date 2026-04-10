#!/usr/bin/env python3
"""
Run data quality checks on the GTSRB dataset.
Usage:
    python scripts/data_quality.py --data-dir data/raw
"""
import sys, argparse
sys.path.insert(0, ".")
from preprocessing.quality_checker import DataQualityChecker

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/raw")
    args = parser.parse_args()
    checker = DataQualityChecker(args.data_dir)
    checker.run_all()
