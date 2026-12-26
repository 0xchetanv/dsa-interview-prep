"""Builds index.html from content/ and site/. Usage: python3 build.py"""
import html
import io
import itertools
import json
import keyword
import re
import tokenize

from parse import GROUPS, ROOT, load_pages


def inline(text):
    codes = []
    def keep(m):
        codes.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
        return f"\x00{len(codes) - 1}\x00"
    text = re.sub(r"`([^`]+)`", keep, text)
    text = html.escape(text, quote=False).replace(r"\*", "\x01")
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(?!\s)(.+?)(?<!\s)\*", r"<em>\1</em>", text).replace("\x01", "*")
    text = re.sub(r"\blog_\{([^}]*)\}|\blog_(\w)(?=\(|\b)", lambda m: f"log<sub>{m.group(1) or m.group(2)}</sub>", text)
    text = re.sub(r"\^\(([^)]*)\)", r"<sup>(\1)</sup>", text)
    text = re.sub(r"\^(-?[\w/]+)", r"<sup>\1</sup>", text)
    return re.sub("\x00(\\d+)\x00", lambda m: codes[int(m.group(1))], text)


def table(lines):
    rows = [[c.replace("\x02", "|").strip() for c in l.replace(r"\|", "\x02").strip().strip("|").split("|")] for l in lines]
    head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
    return f'<div class="scroll"><table class="stack"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def markdown(text):
    out = []
    for i, part in enumerate(re.split(r"^```\w*\n(.*?)\n```$", text, flags=re.M | re.S)):
        if i % 2:
            out.append(f"<pre><code>{html.escape(part, quote=False)}</code></pre>")
            continue
        for block in re.split(r"\n\s*\n", part.strip()):
            lines = block.splitlines()
            if not lines:
                continue
            if lines[0].startswith("### "):
                out.append(f"<h3>{inline(lines[0][4:])}</h3>")
                lines = lines[1:]
                if not lines:
                    continue
            if lines[0].startswith("|"):
                out.append(table(lines))
            elif re.match(r"(- |\d+\. )", lines[0]):
                tag = "ul" if lines[0][0] == "-" else "ol"
                items = "".join("<li>" + inline(re.sub(r"^(- |\d+\. )", "", l)) + "</li>" for l in lines)
                out.append(f"<{tag}>{items}</{tag}>")
            else:
                out.append("<p>" + inline(" ".join(lines)) + "</p>")
    return "".join(out)


def pros_cons(text):
    def items(sign):
        return "".join("<li>" + inline(l[2:]) + "</li>" for l in text.splitlines() if l.startswith(sign + " "))
    return (f'<div class="pc"><div class="pro"><h3>Pros</h3><ul>{items("+")}</ul></div>'
            f'<div class="con"><h3>Cons</h3><ul>{items("-")}</ul></div></div>')


def highlight(code):
    lines, spans = code.splitlines(), []
    for tok in tokenize.generate_tokens(io.StringIO(code + "\n").readline):
        kind = {tokenize.COMMENT: "c", tokenize.STRING: "s", tokenize.NUMBER: "n"}.get(tok.type)
        if tok.type == tokenize.NAME and keyword.iskeyword(tok.string):
            kind = "k"
        if kind and tok.start[0] == tok.end[0]:
            spans.append((tok.start[0] - 1, tok.start[1], tok.end[1], kind))
    out = []
    for i, line in enumerate(lines):
        pos, buf = 0, ""
        for _, a, b, kind in [s for s in spans if s[0] == i]:
            buf += html.escape(line[pos:a], quote=False) + f'<i class="{kind}">{html.escape(line[a:b], quote=False)}</i>'
            pos = b
        out.append(buf + html.escape(line[pos:], quote=False))
    return "\n".join(out)


def slug(name):
    return "p-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


KINDS = {"*": "hot", "+": "good", "-": "dim", "!": "on", "#": "wall", ".": "bare"}


def picture(text):
    """Draws one picture from the tiny picture language: see README."""
    rows = [r.split() for r in text.split(" | ")]
    def cell(tok):
        kind = KINDS.get(tok[0], "") if len(tok) > 1 else ""
        if tok in ("_", "."):
            return '<span class="cell gap"></span>'
        if tok == "[]":
            return '<span class="cell slot"></span>'
        return f'<span class="cell {kind}">{html.escape((tok[1:] if kind else tok).replace("~", " "))}</span>'
    # Rows that belong together share their columns, so that a label row and a value row line up.
    wide = max(map(len, rows))
    if len(rows) > 1 and (len({len(r) for r in rows}) == 1 or all(KINDS.get(r[0][0]) == "bare" for r in rows)):
        body = "".join(cell(t) for r in rows for t in r + ["_"] * (wide - len(r)))
        return f'<div class="pic"><div class="cols-fit" style="--n:{wide}">{body}</div></div>'
    return '<div class="pic">' + "".join('<div class="line">' + "".join(map(cell, r)) + "</div>" for r in rows) + "</div>"


def explain(text):
    """Markdown in which a line '@ picture :: text' is one step of a worked example."""
    out = []
    for steps, lines in itertools.groupby(text.splitlines(), key=lambda l: l.startswith("@ ")):
        if steps:
            out.append('<ol class="walk">' + "".join(
                f"<li>{picture(pic)}<p>{inline(say.strip())}</p></li>" for pic, say in (l[2:].split(" :: ", 1) for l in lines)) + "</ol>")
        else:
            out.append(markdown("\n".join(lines).strip()))
    return "".join(out)


def easy(x):
    return {**x, **{k: [inline(i) for i in x[k]] for k in ("use", "avoid", "remember")},
            "words": [[inline(w), inline(d)] for w, d in x.get("words", [])]}


def blocks(page):
    """Sorts all text of a page into the six parts that the reader sees. A deep part replaces the old section."""
    old = {s["name"]: s["md"] for s in page["sections"] if s["name"] not in page["skip"]}
    deep = page["deep"]
    html_of = lambda md: re.sub(r"(</?)h3>", r"\1h4>", markdown(md))
    concept = [["In more depth", deep.get("Concept") or old.get("How it works")]]
    if "Concept" in deep and "How it works" in old:
        concept.append(["The wider family", old["How it works"]])
    concept += [[n, old.get(n)] for n in ("Space cost", "Finding the right tool")]
    concept += [["Under the hood", deep.get("Under the hood")], ["Why it is correct", deep.get("Correctness")]]
    principal = old.get("At principal level") or old.get("What is different at principal level")
    known = {"The problem it solves", "How it works", "Space cost", "Finding the right tool", "Pros and cons", "Cost", "Traps",
             "At principal level", "What is different at principal level"}
    assert set(old) <= known, (page["id"], set(old) - known)
    opt = lambda md: html_of(md) if md else ""
    return {"concept": [[n, html_of(md)] for n, md in concept if md],
            "problem": html_of(deep.get("Problem") or old["The problem it solves"]), "why": opt(deep.get("Why")),
            "pros": pros_cons(deep.get("Pros and cons") or old["Pros and cons"]),
            "cost": opt(old.get("Cost")), "traps": opt(old.get("Traps")),
            "worked": html_of(deep["Worked example"]), "principal": opt(principal),
            "code": highlight(page["code"]) if page["code"] else "", "codeIntro": opt(page["code_intro"])}


def main():
    extras = json.loads((ROOT / "site/extras.json").read_text(encoding="utf-8"))
    simple = json.loads((ROOT / "site/simple.json").read_text(encoding="utf-8"))
    measured = json.loads((ROOT / "site/measured.json").read_text(encoding="utf-8"))
    qa = lambda items: [{**({"id": x["id"]} if "id" in x else {}), "q": inline(x["q"]), "a": markdown(x["a"])} for x in items]
    sources = {}
    for line in (ROOT / "explain/sources.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            page, title, url = (x.strip() for x in line.split(" | "))
            assert url.startswith("https://"), line
            sources.setdefault(page, []).append([html.escape(title), html.escape(url)])
    lessons = []
    for l in load_pages():
        opener = {**{k: v for k, v in simple.get(l["id"], {}).items() if k not in l["hide"]}, **l["easy"]}
        for key, origin in l["borrow"].items():
            opener[key] = simple[origin][key]
        problems = [{"id": slug(p["name"]), "name": p["name"], "level": p["level"], "pattern": p["pattern"],
                     **{k: inline(p[k].replace("\n", " ")) for k in ("ask", "hint", "approach", "cost", "followup")},
                     "code": highlight(p["code"]), **{k: p[k] for k in ("given", "starter", "checks")},
                     **({"other": p["other"]} if "other" in p else {})} for p in l["problems"]]
        m = measured.get(l["id"])
        lessons.append({**{k: l[k] for k in ("id", "title", "group", "kind", "summary")},
                        "short": l["short"] or extras["short"][l["id"]], "aka": l.get("aka") or extras["aka"].get(l["id"], ""),
                        **({"flow": {"names": l["flow"]["names"], "steps": [[a, b, c, inline(n), r] for a, b, c, n, r in l["flow"]["steps"]]}} if "flow" in l else {}),
                        "viz": [v.strip() for v in l["viz"].split(",") if v.strip()], "easy": easy(opener), "explain": [[inline(t), explain(b)] for t, b in l["explain"]],
                        "like": inline(l["like"]), "real": inline(l["real"]), "sources": sources.get(l["id"], []), **blocks(l),
                        "measured": m and {**{k: inline(m[k]) for k in ("what", "say")}, "table": table(
                            [" | ".join(m["head"]), "", *(" | ".join(r) for r in m["rows"])])},
                        "problems": problems, "qa": qa(l["qa"]), "critical": qa(l["critical"]), "faq": qa(l["faq"]),
                        "quiz": [{"q": inline(x["q"]), "right": inline(x["right"]), "wrong": [inline(w) for w in x["wrong"]],
                                  "why": inline(x["why"])} for x in l["quiz"]]})
    ids = [p["id"] for l in lessons for p in l["problems"]]
    assert len(ids) == len(set(ids)), "two problems share a name"
    known = {l["id"] for l in lessons}
    asked = extras["asked"]["very"] + extras["asked"]["often"]
    assert len(asked) == len(set(asked)) and set(asked) <= set(known)
    for plan, weeks in ((k, v) for k, v in extras["plans"].items() if not k.startswith(("Design", "Cloud"))):  # no plan may miss a topic that is asked very often
        assert set(extras["asked"]["very"]) <= {i for w in weeks for i in w[1]}, plan
    assert all(c[2] in known for c in extras["clues"]) and all(i in known for p in extras["plans"].values() for w in p for i in w[1])
    data = {"groups": [[section, name, colour] for section, name, colour, _ in GROUPS], "lessons": lessons, "languages": re.sub(r"(</?)h3>", r"\1h2>", markdown((ROOT / "site/languages.md").read_text(encoding="utf-8"))),
            "harness": (ROOT / "site/harness.py").read_text(encoding="utf-8"), **{k: extras[k] for k in ("clues", "plans", "rubric", "asked")}}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (ROOT / "site/template.html").read_text(encoding="utf-8")
    for mark, text in (("/*CSS*/", (ROOT / "site/style.css").read_text(encoding="utf-8")),
                       ("/*VIZ*/", (ROOT / "site/viz.js").read_text(encoding="utf-8")),
                       ("/*GUIDE*/", (ROOT / "site/guide.js").read_text(encoding="utf-8")),
                       ("/*VIZ2*/", (ROOT / "site/viz2.js").read_text(encoding="utf-8")),
                       ("/*APP*/", (ROOT / "site/app.js").read_text(encoding="utf-8")),
                       ("/*DATA*/", blob)):
        page = page.replace(mark, text, 1)
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"index.html: {len(page) // 1024} KB, {len(lessons)} pages, {len(ids)} problems")


if __name__ == "__main__":
    main()
