"""Tests the JavaScript and C++ solutions with the same checks as the Python ones.
C++ is compiled with g++. For JavaScript, tests/other_js.html is written: open it in a browser."""
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from parse import load_pages  # noqa: E402

camel = lambda s: re.sub(r"_(\w)", lambda m: m.group(1).upper(), s)


def cpp(x):
    if isinstance(x, bool):
        return str(x).lower()
    if isinstance(x, str):
        return f"string({json.dumps(x)})"
    if isinstance(x, list):
        if x and isinstance(x[0], list):
            return "vector<vector<int>>{" + ", ".join(map(cpp, x)) + "}"
        if not x:
            return "{}"
        return ("vector<string>{" if isinstance(x[0], str) else "vector<int>{") + ", ".join(map(cpp, x)) + "}"
    return str(x)


cases, js, body, tests = 0, [], [], []
for page in load_pages():
    for q in page["problems"]:
        if not q.get("other"):
            continue
        js.append(q["other"]["js"])
        space = "p" + str(len(body))
        body.append(f"namespace {space} {{\n{q['other']['cpp']}\n}}")
        for line in q["checks"].splitlines():
            t = ast.parse(line, mode="eval").body
            if not (isinstance(t, ast.Compare) and isinstance(t.left, ast.Call) and isinstance(t.left.func, ast.Name)):
                continue
            try:
                args, want = [ast.literal_eval(a) for a in t.left.args], ast.literal_eval(t.comparators[0])
            except ValueError:
                continue
            if t.left.func.id == "len":
                continue
            name = camel(t.left.func.id)
            cases += 1
            js.append(f"check({json.dumps(line)}, {name}({', '.join(map(json.dumps, args))}), {json.dumps(want)});")
            tests.append(f"  bad += !eq({space}::{name}({', '.join(map(cpp, args))}), {cpp(want)}, {json.dumps(line)});")

program = """#include <bits/stdc++.h>
using namespace std;
template <class T> bool eq(const T& a, const type_identity_t<T>& b, const char* what) {
    if (a == b) return true;
    cout << "BAD C++ " << what << endl;
    return false;
}
""" + "\n".join(body) + "\nint main() {\n  int bad = 0;\n" + "\n".join(tests) + "\n  return bad;\n}\n"
with tempfile.TemporaryDirectory() as d:
    Path(d, "t.cpp").write_text(program)
    subprocess.run(["g++", "-std=c++20", "-O0", "-Wall", "-fsanitize=address,undefined", "-o", f"{d}/t", f"{d}/t.cpp"], check=True)
    failed = subprocess.run([f"{d}/t"]).returncode
Path(ROOT, "tests/other_js.html").write_text("<!DOCTYPE html><title>JavaScript solutions</title><pre id=o></pre><script>\nlet bad = 0, n = 0; const say = t => o.textContent += t + '\\n', "
    "check = (what, got, want) => { n++; if (JSON.stringify(got) !== JSON.stringify(want)) { bad++; say('BAD ' + what + ' got ' + JSON.stringify(got)); } };\n"
    + "\n".join(js) + "\nsay(n + ' JavaScript checks, ' + bad + ' failures');\n</script>\n")
print(f"{len(body)} solutions, {cases} checks in C++, {failed} failures")
sys.exit(bool(failed))
