"""Generate an option pool from an existing compact static family manifest."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from dmd_optimizer.corpus import read_revision
from dmd_optimizer.families import read_family_set
from dmd_optimizer.masks import generate, write_option_pool
from scripts.solve_mask_assignment import _profile


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    families = read_family_set(root / "families.json")
    revision = read_revision(root / "corpus", families.revision_digest)
    write_option_pool(generate(families, revision, _profile(), project=root / "corpus"), root / "options.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
