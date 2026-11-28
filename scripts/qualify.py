"""Write a machine-readable Task 14 qualification report."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from dmd_optimizer.qualification import qualify

parser = argparse.ArgumentParser()
parser.add_argument("--build", required=True, type=Path)
parser.add_argument("--fixtures", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
parser.add_argument("--budget-seconds", default=1800, type=float)
args = parser.parse_args()
report = qualify(args.build, args.fixtures, args.output, budget_seconds=args.budget_seconds)
print(json.dumps({"status": report.status, "gates": report.gates}, sort_keys=True))
