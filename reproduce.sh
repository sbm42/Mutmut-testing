#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/pip install -r requirements-demo.txt
fi

if [ ! -d TheAlgorithms-Python ]; then
  unzip -q Python-master.zip
  mv Python-master TheAlgorithms-Python
fi

if ! grep -q '^\[tool.mutmut\]' TheAlgorithms-Python/pyproject.toml; then
  cp showcase/pyproject.toml TheAlgorithms-Python/pyproject.toml
fi

if ! grep -q 'pragma: no mutate start' TheAlgorithms-Python/maths/prime_check.py; then
  cp showcase/prime_check.py TheAlgorithms-Python/maths/prime_check.py
fi

mkdir -p TheAlgorithms-Python/tests
if [ ! -f TheAlgorithms-Python/tests/test_mutation_gaps.py ]; then
  cp showcase/test_mutation_gaps.py TheAlgorithms-Python/tests/test_mutation_gaps.py
fi

cd TheAlgorithms-Python
find . -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
rm -rf .pytest_cache

../.venv/bin/python -m pytest -q \
  searches/binary_search.py \
  sorts/bubble_sort.py \
  maths/factorial.py \
  maths/prime_check.py \
  data_structures/linked_list/is_palindrome.py \
  maths/test_factorial.py \
  maths/test_prime_check.py \
  tests/test_sorts.py \
  tests/test_mutation_gaps.py

../.venv/bin/mutmut run
../.venv/bin/mutmut results
../.venv/bin/mutmut export-cicd-stats
