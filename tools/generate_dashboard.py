#!/usr/bin/env python3
"""Generate a self-contained HTML dashboard from the saved mutmut artifacts."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"


def load_json(name: str) -> dict:
    return json.loads((ARTIFACTS / name).read_text(encoding="utf-8"))


def score(stats: dict) -> float:
    tested = int(stats["total"]) - int(stats["skipped"])
    if tested <= 0:
        return 0.0
    return (int(stats["killed"]) + int(stats["timeout"])) / tested * 100


def coverage_percent(name: str) -> int:
    text = (ARTIFACTS / name).read_text(encoding="utf-8")
    match = re.search(r"^TOTAL\s+\d+\s+\d+\s+(\d+)%", text, re.MULTILINE)
    return int(match.group(1)) if match else 0


def tests_passed(name: str) -> int:
    text = (ARTIFACTS / name).read_text(encoding="utf-8")
    match = re.search(r"(\d+) passed", text)
    return int(match.group(1)) if match else 0


def bar(value: float) -> str:
    colour = "#d64545" if value < 80 else "#d98b2b" if value < 90 else "#2f9e63"
    return (
        '<div class="bar"><span style="width: '
        f'{value:.1f}%; background: {colour};"></span></div>'
    )


def main() -> None:
    before = load_json("before/cicd-stats.json")
    after = load_json("after/cicd-stats.json")
    modules = load_json("per-module-stats.json")
    functions = load_json("function-stats.json")
    categories = load_json("survivor-categories.json")
    newly_killed = (ARTIFACTS / "after/newly-killed.txt").read_text(encoding="utf-8").splitlines()
    newly_killed = [line.strip() for line in newly_killed if line.strip()]

    before_score = score(before)
    after_score = score(after)
    coverage = coverage_percent("after/pytest-coverage.txt")
    passed = tests_passed("after/pytest-coverage.txt")

    module_rows = []
    for module in modules:
        name = html.escape(module["path"])
        module_rows.append(
            "<tr>"
            f"<td><code>{name}</code></td>"
            f"<td class=\"num\">{module['total']}</td>"
            f"<td class=\"num\">{module['before_killed']} / {module['before_survived']} / {module['before_timeout']}</td>"
            f"<td class=\"num\">{bar(module['before_score'])}<span>{module['before_score']:.1f}%</span></td>"
            f"<td class=\"num\">{module['after_killed']} / {module['after_survived']} / {module['after_timeout']}</td>"
            f"<td class=\"num\">{bar(module['after_score'])}<span>{module['after_score']:.1f}%</span></td>"
            "</tr>"
        )

    hotspot_rows = []
    for item in functions[:10]:
        name = html.escape(f"{item['module']}::{item['function']}")
        hotspot_rows.append(
            "<tr>"
            f"<td><code>{name}</code></td>"
            f"<td class=\"num\">{item['total']}</td>"
            f"<td class=\"num\">{item['killed']}</td>"
            f"<td class=\"num\">{item['survived']}</td>"
            f"<td class=\"num\">{item['timeout']}</td>"
            f"<td class=\"num\">{bar(item['score'])}<span>{item['score']:.1f}%</span></td>"
            "</tr>"
        )

    category_rows = [
        "<tr>"
        f"<td>{html.escape(item['category'])}</td>"
        f"<td class=\"num\">{item['count']}</td>"
        f"<td>{html.escape(item['note'])}</td>"
        "</tr>"
        for item in categories
    ]

    killed_items = "\n".join(
        f"<li><code>{html.escape(name)}</code></li>" for name in newly_killed
    )

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mutation Testing Dashboard — mutmut × TheAlgorithms/Python</title>
<style>
  :root {{ color-scheme: light; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
         background: #f4f6f8; color: #17202a; line-height: 1.45; }}
  header {{ background: #102a43; color: #fff; padding: 2rem 1.5rem; }}
  header h1 {{ margin: 0 0 .35rem; font-size: clamp(1.5rem, 3vw, 2.3rem); }}
  header p {{ margin: 0; color: #bcccdc; }}
  main {{ max-width: 1180px; margin: 0 auto; padding: 1.5rem; }}
  h2 {{ margin-top: 2rem; border-bottom: 2px solid #d9e2ec; padding-bottom: .4rem; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: .8rem; }}
  .card {{ background: #fff; border: 1px solid #d9e2ec; border-radius: .6rem; padding: 1rem; }}
  .card .label {{ font-size: .78rem; color: #627d98; text-transform: uppercase; letter-spacing: .04em; }}
  .card .value {{ font-size: 1.7rem; font-weight: 700; margin-top: .2rem; }}
  .card.good .value {{ color: #2f9e63; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #d9e2ec; }}
  th, td {{ padding: .55rem .7rem; border-bottom: 1px solid #e6edf3; text-align: left; vertical-align: middle; }}
  th {{ background: #eef2f6; font-size: .8rem; text-transform: uppercase; letter-spacing: .03em; color: #486581; }}
  tr:last-child td {{ border-bottom: 0; }}
  td.num {{ white-space: nowrap; }}
  .bar {{ display: inline-block; width: 110px; height: .55rem; background: #e6edf3;
          border-radius: 999px; overflow: hidden; vertical-align: middle; margin-right: .45rem; }}
  .bar span {{ display: block; height: 100%; }}
  .muted {{ color: #627d98; }}
  .note {{ background: #fff; border-left: 4px solid #2f9e63; padding: .8rem 1rem; }}
  ol, ul {{ padding-left: 1.3rem; }}
  footer {{ max-width: 1180px; margin: 0 auto; padding: 1rem 1.5rem 2rem; color: #627d98; font-size: .85rem; }}
  @media (max-width: 760px) {{
    .bar {{ width: 70px; }}
    th, td {{ font-size: .82rem; }}
  }}
</style>
</head>
<body>
<header>
  <h1>Mutation Testing Dashboard</h1>
  <p>mutmut 3.10 · TheAlgorithms/Python · five selected modules · 453 mutants</p>
</header>
<main>
<section class="cards">
  <div class="card"><div class="label">Before</div><div class="value">{before_score:.1f}%</div></div>
  <div class="card good"><div class="label">After</div><div class="value">{after_score:.1f}%</div></div>
  <div class="card"><div class="label">Mutants</div><div class="value">{after['total']}</div></div>
  <div class="card"><div class="label">Killed</div><div class="value">{after['killed']}</div></div>
  <div class="card"><div class="label">Survived</div><div class="value">{after['survived']}</div></div>
  <div class="card"><div class="label">Timeouts</div><div class="value">{after['timeout']}</div></div>
  <div class="card"><div class="label">Line coverage</div><div class="value">{coverage}%</div></div>
  <div class="card"><div class="label">Tests passing</div><div class="value">{passed}</div></div>
</section>

<h2>Module results</h2>
<table>
<thead><tr><th>Module</th><th>Mutants</th><th>Before K / S / T</th><th>Before score</th><th>After K / S / T</th><th>After score</th></tr></thead>
<tbody>
{''.join(module_rows)}
</tbody>
</table>
<p class="muted">K / S / T = killed / survived / timeout. Score = (killed + timeout) / (total - skipped).</p>

<h2>Function hotspots</h2>
<p class="muted">Functions with the most surviving mutants after the regression tests. A number here is not automatically a bug; inspect the diff and classify equivalent / performance-only / real gap.</p>
<table>
<thead><tr><th>Function</th><th>Mutants</th><th>Killed</th><th>Survived</th><th>Timeout</th><th>Score</th></tr></thead>
<tbody>
{''.join(hotspot_rows)}
</tbody>
</table>

<h2>Surviving mutant categories (45)</h2>
<table>
<thead><tr><th>Category</th><th>Count</th><th>Interpretation</th></tr></thead>
<tbody>
{''.join(category_rows)}
</tbody>
</table>

<h2>Newly killed by the seven regression tests (30)</h2>
<div class="note">The new tests in <code>tests/test_mutation_gaps.py</code> moved 28 former survivors
and 2 former timeouts to killed. Overall score: {before_score:.1f}% → {after_score:.1f}%.</div>
<ol>
{killed_items}
</ol>

<h2>How to read this dashboard</h2>
<ul>
  <li><strong>Killed</strong> means the test suite failed on that mutant. That is good.</li>
  <li><strong>Survived</strong> means the tests stayed green. It is a prompt to inspect, not an automatic bug.</li>
  <li><strong>Timeout</strong> means the mutant did not terminate; mutmut stopped it and counts it as killed in the badge formula.</li>
  <li><strong>Equivalent mutants</strong> cannot change observable behaviour and should not be chased to 100%.</li>
  <li><strong>Coverage</strong> says which lines ran; <strong>mutation score</strong> says whether the assertions would notice a change.</li>
</ul>
</main>
<footer>
Generated from <code>artifacts/before/</code>, <code>artifacts/after/</code>,
<code>artifacts/per-module-stats.json</code>, <code>artifacts/function-stats.json</code>, and
<code>artifacts/survivor-categories.json</code>. Open this file directly in a browser; it has no external dependencies.
</footer>
</body>
</html>
"""
    output = ARTIFACTS / "mutation-dashboard.html"
    output.write_text(document, encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
