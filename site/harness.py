import contextlib, io, traceback


def _short(x):
    text = repr(x)
    return text if len(text) < 300 else text[:300] + " ..."


def _where(e):
    """The error in one line, with the line number in the code of the reader."""
    lines = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == "your code"]
    if isinstance(e, SyntaxError) and e.filename == "your code":
        lines = [e.lineno]
    return f"{type(e).__name__}: {e}" + (f" (line {lines[-1]})" if lines else "")


def check(given, code, checks):
    """Runs the code, then each check. A line that starts with '> ' only prepares something."""
    env, out, rows, error = {"__name__": "__main__"}, io.StringIO(), [], ""
    with contextlib.redirect_stdout(out):
        try:
            exec(compile(given, "given", "exec"), env)
            exec(compile(code, "your code", "exec"), env)
        except BaseException as e:
            return {"out": out.getvalue()[-4000:], "rows": [], "error": _where(e)}
        setup = []
        for line in [*checks.splitlines(), ""]:
            if line.startswith(">"):
                setup.append(line[2:])
                continue
            try:
                if setup:
                    exec("\n".join(setup), env)
                    setup = []
                if not line.strip():
                    continue
                left, sign, right = line.rpartition(" == ")
                if sign and right.count("(") == right.count(")"):
                    got, want = eval(left, env), eval(right, env)
                    rows.append({"test": left, "ok": bool(got == want), "got": _short(got), "want": _short(want)})
                else:
                    got = eval(line, env)
                    rows.append({"test": line, "ok": bool(got), "got": _short(got), "want": "True"})
            except BaseException as e:
                rows.append({"test": line or "setup", "ok": False, "got": _where(e), "want": "no error"})
                setup = []
    return {"out": out.getvalue()[-4000:], "rows": rows, "error": error}
