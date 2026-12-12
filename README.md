# Mutation Testing Showcase: mutmut and TheAlgorithms/Python

This repository contains a complete mutation-testing showcase for five pure-Python modules
from [TheAlgorithms/Python](https://github.com/TheAlgorithms/Python), using
[mutmut](https://github.com/boxed/mutmut).

The short version:

| Metric | Baseline | After targeted tests |
|---|---:|---:|
| Mutants | 453 | 453 |
| Killed | 368 | 398 |
| Survived | 73 | 45 |
| Timeout | 12 | 10 |
| Mutation score | **83.9%** | **90.1%** |
| Selected tests passing | 486 | 493 |

The full write-up is in [`REPORT.md`](REPORT.md). The 20–25 minute demonstration and
defence script is in [`DEFENSE.md`](DEFENSE.md) (English) and [`DEFENSE.ru.md`](DEFENSE.ru.md)
(Russian walkthrough). The ordered command runbook is [`DEMO_COMMANDS.ru.md`](DEMO_COMMANDS.ru.md). A Russian quick guide for the team is in [`README.ru.md`](README.ru.md).

## What is in the workspace

```text
mutmut-project/
├── Python-master.zip                 original TheAlgorithms/Python archive
├── TheAlgorithms-Python/             extracted checkout with mutmut configuration
├── .venv/                            Python virtual environment
├── artifacts/
│   ├── before/                       baseline logs, coverage, survivors, badge
│   ├── after/                        after-test logs, coverage, survivors, badge
│   ├── incremental/                  cached-run and test-change measurements
│   ├── edge-case/                    live survivor-mutant demo logs
│   ├── mutation-dashboard.html       self-contained visual dashboard
│   ├── mutation-dashboard.png        dashboard screenshot
│   ├── function-stats.json           per-function mutation counts
│   ├── survivor-categories.json      classified remaining survivors
│   └── per-module-stats.json         machine-readable per-module table
├── ci/                                threshold checker, its tests, CI workflow example
├── tools/generate_dashboard.py        dashboard generator
├── showcase/                          files needed to recreate the configured checkout
├── REPORT.md                         English results report
├── DEFENSE.md                        English demo/defence plan
├── DEFENSE.ru.md                     Russian demo/defence walkthrough
├── DEMO_COMMANDS.ru.md               ordered commands and what to show
├── README.md                         this file
├── README.ru.md                      Russian team quick guide
├── edge-case-demo.sh                 live survivor-mutant demo with restore
├── Makefile                          developer shortcuts (test/mutate/edge/ci)
├── reproduce.sh                      one-command test + mutation run
└── requirements-demo.txt             pinned tool versions
```

The selected modules are:

| Requested module | File |
|---|---|
| binary_search | `searches/binary_search.py` |
| bubble_sort | `sorts/bubble_sort.py` |
| factorial | `maths/factorial.py` |
| is_palindrome | `data_structures/linked_list/is_palindrome.py` |
| prime_check | `maths/prime_check.py` |

`is_palindrome` is the linked-list implementation because that is the file with the exact
requested name in this repository snapshot. `factorial` is the `maths/` implementation.

## Quick start

From the workspace root:

```bash
./reproduce.sh
```

The script:

1. creates `.venv` if it does not exist and installs the pinned tools;
2. extracts `Python-master.zip` if the checkout is missing;
3. applies the showcase configuration from `showcase/`;
4. runs the selected test suite;
5. starts `mutmut run` and prints the results.

The first run may take a minute because it installs dependencies. A full mutation run on the
five selected modules takes roughly 20–30 seconds on the 14-core machine used here.

## What makes this a project, not just a script

Running `mutmut` is only the execution step. The project also contains:

- a **baseline vs after experiment** on 453 mutants (83.9% → 90.1%);
- **seven new regression tests** that kill 30 mutants;
- a **classification of every remaining survivor** (equivalent, performance-only,
  error-message-only, or real gap);
- an **incremental-cache measurement** (2.5 seconds for a cached run instead of ~20 seconds);
- a **CI gate** (`ci/check_mutation_score.py`) with unit tests;
- a **self-contained dashboard** (`artifacts/mutation-dashboard.html`) for the defence;
- a **live edge-case demo** (`edge-case-demo.sh`) that shows an old test suite passing on a
  broken mutant, then the new tests catching it;
- a **Makefile** that exposes `test`, `mutate`, `edge`, `dashboard`, `ci`, and `reproduce`
  shortcuts;
- a **reproducible setup** and a **20–25 minute defence plan** (`DEFENSE.md`).

The script is only the “reproduce everything” shortcut. The analysis and the added tests are
the actual result.

## Makefile shortcuts

The root `Makefile` is also the configuration file used in the defence walkthrough:

```bash
make help
make test        # 493 tests
make mutate      # mutmut run (cached)
make results     # surviving/timeout mutants
make stats       # export mutmut-cicd-stats.json
make edge        # live survivor-mutant demo
make dashboard   # regenerate the HTML dashboard
make badge       # regenerate the badge JSON
make ci          # enforce the 90% threshold + test the gate
make reproduce   # full environment + tests + mutation run
```

## Live edge-case demo

This is the required “abnormal situation” for a mutation-testing showcase: a surviving mutant
from the baseline. The old tests stay green even though the code is wrong, and the new
regression tests catch it.

From the project root:

```bash
./edge-case-demo.sh
```

The script safely:

1. shows the baseline status of the mutant (it was `survived`);
2. shows and applies the mutant;
3. runs the old suite without the new regression tests — expected `486 passed`;
4. reproduces the wrong result: `is_palindrome([1,2,3,1])` prints `True`;
5. runs the new regression tests — expected failure;
6. restores the source and verifies the full suite — expected `493 passed`.

Logs are written to `artifacts/edge-case/`. The script checks that the source file is clean
before starting and restores it with `git checkout` even if something fails.

## How to run mutation testing manually

All commands below assume the workspace root as the current directory.

### 1. Activate or use the virtual environment directly

```bash
.venv/bin/python --version
cd TheAlgorithms-Python
../.venv/bin/mutmut --version
cd ..
```

No activation is required; calling `.venv/bin/...` directly is enough.

### 2. Run the tests

```bash
cd TheAlgorithms-Python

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
```

Expected result:

```text
493 passed
```

### 3. Run mutation testing

```bash
cd TheAlgorithms-Python
../.venv/bin/mutmut run
```

`mutmut` stores its working state and cache in `TheAlgorithms-Python/mutants/`. If a previous
run exists, `mutmut run` will reuse cached verdicts. To force a complete run from scratch:

```bash
cd TheAlgorithms-Python
rm -rf mutants
../.venv/bin/mutmut run
```

Deleting `mutants/` is safe; it is a generated workspace. The saved evidence is in
`artifacts/`.

### 4. Inspect the results

```bash
cd TheAlgorithms-Python

# all non-killed mutants (survived + timeout)
../.venv/bin/mutmut results

# show the exact source diff for one mutant
../.venv/bin/mutmut show maths.factorial.x_factorial__mutmut_17

# show which tests are associated with a mutant
../.venv/bin/mutmut tests-for-mutant maths.factorial.x_factorial__mutmut_17

# interactive terminal browser
../.venv/bin/mutmut browse
```

### 5. Re-run only selected mutants

```bash
cd TheAlgorithms-Python
../.venv/bin/mutmut run "sorts.bubble_sort*"
../.venv/bin/mutmut run "maths.factorial.x_factorial__mutmut_17"
```

This is useful during a live demonstration because it finishes in a second or two.

### 6. Export statistics and a badge

```bash
cd TheAlgorithms-Python
../.venv/bin/mutmut export-cicd-stats
cat mutants/mutmut-cicd-stats.json

../.venv/bin/mutmut badge --output ../artifacts/after/mutation-badge.json
cat ../artifacts/after/mutation-badge.json
```

### 7. Check the CI threshold and open the dashboard

```bash
# Validate the stats with the same gate used by the CI example.
.venv/bin/python ci/check_mutation_score.py --stats artifacts/after/cicd-stats.json --min-score 90

# Unit tests for the gate itself.
.venv/bin/python -m pytest -q ci/test_check_mutation_score.py

# Regenerate the dashboard after a new mutation run.
.venv/bin/python tools/generate_dashboard.py
xdg-open artifacts/mutation-dashboard.html
```

The GitHub Actions example is in `ci/github-actions-mutation.yml`.

### 8. Apply a mutant manually (careful)

`mutmut apply` writes a mutant into the real source tree. Use it only on a committed tree and
restore the file afterwards:

```bash
cd TheAlgorithms-Python
../.venv/bin/mutmut apply maths.factorial.x_factorial__mutmut_17

# Clear bytecode caches: a same-size mutation can otherwise be hidden by stale .pyc files.
find . -type d -name __pycache__ -prune -exec rm -rf {} +

../.venv/bin/python -m pytest -q \
  searches/binary_search.py sorts/bubble_sort.py maths/factorial.py \
  maths/prime_check.py data_structures/linked_list/is_palindrome.py \
  maths/test_factorial.py maths/test_prime_check.py \
  tests/test_sorts.py tests/test_mutation_gaps.py

git checkout -- maths/factorial.py
```

The command is useful for showing that a surviving mutant can leave the test suite green.
The saved example from the baseline run is in
`artifacts/before/apply-survivor-demo.log`.

## How the mutmut configuration works

The configuration is in `TheAlgorithms-Python/pyproject.toml`:

```toml
[tool.mutmut]
source_paths = ["searches", "sorts", "maths", "data_structures"]
only_mutate = [
  "searches/binary_search.py",
  "sorts/bubble_sort.py",
  "maths/factorial.py",
  "maths/prime_check.py",
  "data_structures/linked_list/is_palindrome.py",
]
pytest_add_cli_args_test_selection = [
  "searches/binary_search.py",
  "sorts/bubble_sort.py",
  "maths/factorial.py",
  "maths/prime_check.py",
  "data_structures/linked_list/is_palindrome.py",
  "maths/test_factorial.py",
  "maths/test_prime_check.py",
  "tests/test_sorts.py",
  "tests/test_mutation_gaps.py",
]
```

- `source_paths` are copied into `mutants/` as whole directories so package imports work.
- `only_mutate` limits mutation to the five requested files.
- `pytest_add_cli_args_test_selection` selects module doctests, the project's own tests, and
  the new regression tests.
- `mutmut` automatically copies `pyproject.toml` and the top-level `tests/` folder into its
  workspace.
- The embedded `unittest.TestCase` in `maths/prime_check.py` is wrapped in
  `# pragma: no mutate start/end` so mutmut does not mutate the tests themselves.

## Baseline vs after

Baseline command and result:

```bash
cd TheAlgorithms-Python
../.venv/bin/mutmut run
# 453 mutants: 368 killed, 73 survived, 12 timeout -> 83.9% badge
```

After adding `tests/test_mutation_gaps.py`:

```bash
cd TheAlgorithms-Python
../.venv/bin/mutmut run
# 453 mutants: 398 killed, 45 survived, 10 timeout -> 90.1% badge
```

The seven new tests moved 30 mutants from non-killed to killed:

- 16 in `searches/binary_search.py`;
- 6 in `maths/prime_check.py`;
- 7 in `data_structures/linked_list/is_palindrome.py`;
- 1 in `sorts/bubble_sort.py`.

Examples of real gaps found by mutmut:

- `bisect_left` / `bisect_right`: explicit `hi=0` empty range was untested.
- `binary_search_by_recursion`: default `left`/`right` arguments were untested.
- `exponential_search`: a value greater than the maximum caused an index error under a mutant.
- `insort_left` / `insort_right`: inserting before the first element was untested.
- `bubble_sort_iterative`: changing `<` to `<=` breaks stability, but value-only tests still pass.
- `is_prime`: composite squares `25`, `49`, `121` exposed factor-check mutations.
- `is_palindrome`: `[1,2,3,1]` and `[1,1,1,2,1,1]` exposed midpoint/reversal shortcuts.

## Incremental cache experiment

The full clean run used about 20–30 seconds. Running `mutmut run` again with no source/test
changes completed in **2.49 seconds** because all 453 verdicts came from the cache:

```text
453/453 🎉 398 🫥 0 ⏰ 10 🤔 0 🙁 45
0.00 mutations/second
WALL_SECONDS=2.49
```

When `tests/test_mutation_gaps.py` was added, mutmut detected the changed test file and
re-tested only the mutants affected by the new tests:

```text
1 test file(s) changed since the last run: tests/test_mutation_gaps.py
Found 7 new or changed tests, rerunning stats collection
Re-testing 286 mutant(s) affected by the test changes
```

This is the practical reason mutmut is usable in a pull-request workflow: it does not rerun
all mutants every time.

## Notes and limitations

- The experiment covers five modules, not all 1,608 Python files in the repository.
- The checkout targets Python 3.15t; the selected modules compile and run on Python 3.13.5.
  The project was not installed as a package; pytest and mutmut run against the checkout.
- `mutmut` 3.x mutates functions; module-level constants and top-level statements are outside
  its mutation model.
- Remaining survivors are mostly equivalent or low-value: 15 error-message-only mutants,
  midpoint `//2` → `//3` changes, loop-bookkeeping changes, and type-only changes.
- 10 mutants are reported as timeouts (non-terminating code). mutmut counts timeouts as
  killed in its badge formula; the report lists them separately.
- A mutation score of 100% is not a realistic goal. The useful outcome is the analysis of
  survivors: which ones are real bugs, which are equivalent, and which are not worth testing.

## CI idea

For a real project, run mutmut on changed modules in CI, export the stats, and fail only if
the mutation score drops below an agreed threshold:

```bash
mutmut run
mutmut export-cicd-stats
python - <<'PY'
import json
s = json.load(open("mutants/mutmut-cicd-stats.json"))
tested = s["total"] - s["skipped"]
score = (s["killed"] + s["timeout"]) / tested * 100
print(f"mutation score: {score:.1f}%")
raise SystemExit(0 if score >= 85 else 1)
PY
```

Running mutation testing on the whole repository for every pull request would be too slow;
the usual approach is to scope it to changed or critical modules and use the incremental cache.
