"""Runs the code of every design, network and cloud page and compares each printed line with the
comment behind its print. In a loop, the expected lines are separated by " / "."""
import io, re, sys, contextlib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from parse import load_design

def find(pages):
    return pages.items() if isinstance(pages, dict) else [(p["id"], p) for p in pages]

def main():
    bad = prints = count = 0
    for f in [p for d in ("design", "infra") for p in sorted(pathlib.Path(d).glob("*.md"))]:
        for part in re.split(r"(?m)^=== ", f.read_text())[1:]:
            pid = part.split("\n", 1)[0].strip()
            code = re.search(r"(?ms)^## Code\n.*?```python\n(.*?)```", part).group(1)
            count += 1
            want = []
            for line in code.splitlines():
                m = re.match(r"\s*print\(.*\)\s+# (.*)$", line)
                if m:
                    want.append((line.startswith(" "), m.group(1).strip()))
                elif re.match(r"print\(", line):
                    bad += 1; print(pid, "print without expected output:", line)
            out = io.StringIO()
            try:
                with contextlib.redirect_stdout(out):
                    exec(compile(code, pid, "exec"), {"__name__": "x"})
            except Exception as e:
                bad += 1; print(pid, "ERROR", repr(e)); continue
            got = out.getvalue().splitlines()
            exp = []
            for looped, w in want:
                exp += w.split(" / ") if looped else [w]
            prints += len(exp)
            if got != exp:
                bad += 1; print(pid, "\n  got ", got, "\n  want", exp)
    print(f"{count} pages, {prints} printed lines checked, {bad} failures")
    return bad

if __name__ == "__main__":
    sys.exit(bool(main()))
