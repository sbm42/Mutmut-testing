#!/usr/bin/env python3
"""Check mutmut CI statistics against a minimum mutation score."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def mutation_score(stats: dict) -> float:
    total = int(stats.get("total", 0))
    skipped = int(stats.get("skipped", 0))
    tested = total - skipped
    if tested <= 0:
        return 0.0
    killed = int(stats.get("killed", 0))
    timeout = int(stats.get("timeout", 0))
    return (killed + timeout) / tested * 100


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stats",
        type=Path,
        default=Path("TheAlgorithms-Python/mutants/mutmut-cicd-stats.json"),
        help="path to mutmut-cicd-stats.json",
    )
    parser.add_argument("--min-score", type=float, default=85.0)
    args = parser.parse_args(argv)

    if not args.stats.is_file():
        print(f"error: stats file not found: {args.stats}")
        return 2

    stats = json.loads(args.stats.read_text(encoding="utf-8"))
    score = mutation_score(stats)
    tested = int(stats.get("total", 0)) - int(stats.get("skipped", 0))

    print(f"killed: {stats.get('killed', 0)}")
    print(f"survived: {stats.get('survived', 0)}")
    print(f"timeout: {stats.get('timeout', 0)}")
    print(f"tested: {tested}")
    print(f"mutation score: {score:.1f}%")
    print(f"minimum score: {args.min_score:.1f}%")

    if score < args.min_score:
        print("result: FAIL")
        return 1

    print("result: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
