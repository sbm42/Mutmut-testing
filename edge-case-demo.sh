#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$ROOT/TheAlgorithms-Python"
VENV="$ROOT/.venv"
LOGDIR="$ROOT/artifacts/edge-case"
SOURCE="data_structures/linked_list/is_palindrome.py"
MUTANT="data_structures.linked_list.is_palindrome.x_is_palindrome__mutmut_14"

OLD_TESTS=(
  searches/binary_search.py
  sorts/bubble_sort.py
  maths/factorial.py
  maths/prime_check.py
  data_structures/linked_list/is_palindrome.py
  maths/test_factorial.py
  maths/test_prime_check.py
  tests/test_sorts.py
)

ALL_TESTS=(
  "${OLD_TESTS[@]}"
  tests/test_mutation_gaps.py
)

clear_caches() {
  find "$REPO" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
  rm -rf "$REPO/.pytest_cache"
}

cleanup() {
  git -C "$REPO" checkout -- "$SOURCE" 2>/dev/null || true
  clear_caches
}

trap cleanup EXIT INT TERM

if [ ! -x "$VENV/bin/mutmut" ] || [ ! -x "$VENV/bin/python" ]; then
  echo "error: virtual environment not found at $VENV" >&2
  exit 1
fi

if [ ! -f "$REPO/mutants/$SOURCE.meta" ]; then
  echo "error: mutmut cache not found; run 'mutmut run' in $REPO first" >&2
  exit 1
fi

if ! git -C "$REPO" diff --quiet -- "$SOURCE" || ! git -C "$REPO" diff --cached --quiet -- "$SOURCE"; then
  echo "error: $SOURCE has uncommitted changes; commit or restore it first" >&2
  exit 1
fi

rm -rf "$LOGDIR"
mkdir -p "$LOGDIR"
cd "$REPO"

echo "== Baseline status =="
grep -F "$MUTANT: survived" "$ROOT/artifacts/before/mutmut-results.txt" | tee "$LOGDIR/baseline-status.log"
echo
echo "NOTE: this mutant is killed by the new tests today."
echo "      In the baseline run it survived; we re-apply it to simulate that failure mode."
echo

echo "== 1. Mutant diff =="
"$VENV/bin/mutmut" show "$MUTANT" | tee "$LOGDIR/mutant.diff"
echo

echo "== 2. Apply the mutant =="
"$VENV/bin/mutmut" apply "$MUTANT"
git diff -- "$SOURCE" | tee "$LOGDIR/applied.diff"
echo

clear_caches

echo "== 3. Old tests against the mutated source =="
"$VENV/bin/python" -m pytest -q "${OLD_TESTS[@]}" | tee "$LOGDIR/old-tests-green.log"
echo

echo "== 4. Reproduce the wrong behaviour =="
BUG_OUTPUT="$("$VENV/bin/python" - <<'PY'
from data_structures.linked_list.is_palindrome import ListNode, is_palindrome

head = ListNode(1, ListNode(2, ListNode(3, ListNode(1))))
print(is_palindrome(head))
PY
)"
printf '%s\n' "$BUG_OUTPUT" | tee "$LOGDIR/bug-reproduced.log"
if [ "$BUG_OUTPUT" != "True" ]; then
  echo "error: expected the mutant to return True for the non-palindrome" >&2
  exit 1
fi
echo

echo "== 5. New regression tests against the mutated source =="
set +e
"$VENV/bin/python" -m pytest -q tests/test_mutation_gaps.py > "$LOGDIR/new-tests-red.log" 2>&1
NEW_STATUS=$?
set -e
cat "$LOGDIR/new-tests-red.log"
if [ "$NEW_STATUS" -eq 0 ]; then
  echo "error: new tests did not detect the mutant" >&2
  exit 1
fi
echo

echo "== 6. Restore the source and verify the suite =="
cleanup
git status --short -- "$SOURCE" > "$LOGDIR/restore-check.log"
"$VENV/bin/python" -m pytest -q "${ALL_TESTS[@]}" >> "$LOGDIR/restore-check.log" 2>&1
cat "$LOGDIR/restore-check.log"
echo

echo "Edge-case demo complete. Logs: $LOGDIR"
