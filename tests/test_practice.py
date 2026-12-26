"""Runs the solution of every problem alone against the checks that the page uses, as the browser does.
Also makes sure that the empty starter code fails. Usage: python3 tests/test_practice.py"""
import ast
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from parse import load_pages  # noqa: E402

HARNESS = (ROOT / "site/harness.py").read_text(encoding="utf-8")


def run(q, code):
    env = {}
    exec(HARNESS, env)
    return env["check"](q["given"], code, q["checks"])


bad, levels, quizzes = 0, Counter(), 0
for page in load_pages():
    quizzes += len(page["quiz"])
    for x in page["quiz"]:
        if len({x["right"], *x["wrong"]}) != 1 + len(x["wrong"]) or len(x["wrong"]) < 2:
            bad += 1; print("BAD QUIZ", page["id"], x["q"])
    for q in page["problems"]:
        levels[q["level"]] += 1
        ast.parse(q["starter"])
        got = run(q, q["code"])
        if got["error"] or len(got["rows"]) < 1 or not all(r["ok"] for r in got["rows"]):
            bad += 1; print("BAD", page["id"], q["name"], got["error"], [r for r in got["rows"] if not r["ok"]])
        empty = run(q, q["starter"])
        if not empty["error"] and all(r["ok"] for r in empty["rows"]):
            bad += 1; print("EMPTY CODE PASSES", q["name"])
print(f"{sum(levels.values())} problems {dict(levels)}, {quizzes} quiz questions, {bad} failures")
sys.exit(bool(bad))
