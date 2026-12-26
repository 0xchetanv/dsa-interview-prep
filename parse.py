"""Reads a lesson file from content/ into a dictionary. Used by build.py and the tests."""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_lesson(path):
    head, body = path.read_text(encoding="utf-8").split("\n---\n", 1)
    title, *fields = head.strip().splitlines()
    lesson = {"title": title.lstrip("# ").strip(), "viz": ""}
    for line in fields:
        key, value = line.split(":", 1)
        lesson[key.strip()] = value.strip()
    lesson["sections"], lesson["problems"], lesson["qa"], lesson["quiz"] = [], [], [], []
    for part in re.split(r"^## ", body, flags=re.M)[1:]:
        name, text = part.split("\n", 1)
        name = name.strip()
        if name == "Problems":
            lesson["problems"] = [parse_problem(p) for p in re.split(r"^### ", text, flags=re.M)[1:]]
        elif name == "Q&A":
            for item in re.split(r"^\? ", text, flags=re.M)[1:]:
                q, a = item.split("\n", 1)
                lesson["qa"].append({"q": q.strip(), "a": a.strip()})
        elif name == "Quiz":
            lesson["quiz"] = parse_quiz(text)
        else:
            lesson["sections"].append({"name": name, "md": text.strip()})
    return lesson


def parse_quiz(text):
    out = []
    for item in re.split(r"^\? ", text, flags=re.M)[1:]:
        lines = item.strip().splitlines()
        out.append({"q": lines[0], "right": next(l[2:] for l in lines[1:] if l.startswith("* ")),
                    "wrong": [l[2:] for l in lines[1:] if l.startswith("- ")],
                    "why": next(l[2:] for l in lines[1:] if l.startswith("= "))})
    return out


def blocks_of(path):
    """Splits a file into its '=== name' blocks."""
    parts = re.split(r"^=== ", (ROOT / path).read_text(encoding="utf-8"), flags=re.M)[1:]
    return [(p.split("\n", 1)[0].strip(), p.split("\n", 1)[1]) for p in parts]


def starter(code):
    """The solution without its answer: names and arguments stay, small data classes stay complete."""
    tree, out = ast.parse(code), []
    lines = code.splitlines()
    text = lambda n: "\n".join(lines[n.lineno - 1:n.end_lineno])
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            out.append(f"def {n.name}({ast.unparse(n.args)}):\n    # write your code here\n    pass")
        elif isinstance(n, ast.ClassDef):
            methods = [m for m in n.body if isinstance(m, ast.FunctionDef)]
            if not methods or len(methods) == 1 and methods[0].name == "__init__" and len(tree.body) > 1:
                out.append(text(n))
            else:
                out.append(f"class {n.name}:\n" + "\n\n".join(
                    f"    def {m.name}({ast.unparse(m.args)}):\n        pass" for m in methods if m.name == "__init__" or m.name[0] != "_"))
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out.append(text(n))
    return "\n\n".join(out)


def add_practice(pages):
    """Adds practice/: more problems and quizzes, and checks that the page can run."""
    index = {p["id"]: p for p in pages}
    for name in ("1-structures", "2-algorithms", "3-new-topics"):
        for page, text in blocks_of(f"practice/{name}.md"):
            new = [parse_problem(p) for p in re.split(r"^### ", text, flags=re.M)[1:]]
            index[page]["problems"] = new + index[page]["problems"]
    for page, text in blocks_of("practice/quiz.md"):
        index[page]["quiz"] = index[page]["quiz"] + parse_quiz(text)
    problems = {q["name"]: q for p in pages for q in p["problems"]}
    for name, text in blocks_of("practice/checks.md"):
        problems[name]["checks"] = text.strip()
    for name, text in blocks_of("practice/other.md"):
        _, js, cpp = re.split(r"^(?:js|cpp)\n", text, flags=re.M)
        problems[name]["other"] = {"js": js.strip(), "cpp": cpp.strip()}
    for q in problems.values():
        first, _, rest = q["checks"].partition("\n")
        q["given"] = ""
        if first.startswith("needs: "):                  # uses the code of another problem
            q["given"], q["checks"] = problems[first[7:]]["code"], rest
        elif "TreeNode" in q["code"] + q["checks"] and "class TreeNode" not in q["code"]:
            q["given"] = ("class TreeNode:\n    def __init__(self, val, left=None, right=None):\n"
                          "        self.val, self.left, self.right = val, left, right")
        q["starter"] = starter(q["code"])
    rank = {"Easy": 0, "Medium": 1, "Hard": 2}
    for p in pages:
        p["problems"].sort(key=lambda q: rank[q["level"]])
        assert p["quiz"], (p["id"], "has no quiz")


def parse_problem(text):
    head, rest = text.split("\n", 1)
    name, level, pattern = (x.strip() for x in head.split("|"))
    code = re.search(r"```python\n(.*?)\n```", rest, re.S)
    problem = {"name": name, "level": level, "pattern": pattern, "code": code.group(1)}
    rest = rest.replace(code.group(0), "")
    statement, *tags = re.split(r"^@", rest, flags=re.M)
    problem["ask"] = statement.strip()
    for tag in tags:
        key, value = tag.split(None, 1)
        problem[key] = value.strip()
    return problem


def load_lessons():
    return [parse_lesson(p) for p in sorted((ROOT / "content").glob("*.md"))]


def load_explain():
    """Reads explain/*.md. Every page needs an explanation, an analogy (like) and a real use (real)."""
    pages = {}
    for path in sorted((ROOT / "explain").glob("*.md")):
        for block in re.split(r"^=== ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
            name, text = block.split("\n", 1)
            page = pages.setdefault(name.strip(), {})
            if text.startswith("like: "):
                for line in text.strip().splitlines():
                    key, value = line.split(": ", 1)
                    assert key in ("like", "real") and key not in page, (name, key)
                    page[key] = value
            else:
                parts = [p.split("\n", 1) for p in re.split(r"^### ", text, flags=re.M)[1:]]
                assert parts[0][0] == "What is it?" and "explain" not in page, name
                page["explain"] = [[title.strip(), body.strip()] for title, body in parts]
    return pages


# The order of the whole site: section, group, colour, pages.
GROUPS = [
    ("Start here", "Method", "ink", "basics complexity method"),
    ("Data structures", "Arrays and lists", "red", "arrays matrix text lists dlist bitset"),
    ("Data structures", "Hash maps and sets", "amber", "hashing hashset lru"),
    ("Data structures", "Stacks, queues and heaps", "violet", "stacks queue deque heaps"),
    ("Data structures", "Search trees and sorted maps", "blue", "trees balanced treemap skiplist btrees lsm"),
    ("Data structures", "Indexes for text, ranges and places", "pink", "tries suffix ranges fenwick sparse itree spatial"),
    ("Data structures", "Graphs and connected groups", "green", "graphs unionfind"),
    ("Data structures", "Estimates in little memory", "ink", "prob hll cms"),
    ("Algorithms", "Array and list techniques", "red", "prefix twoptr windows fastslow monostack sweep"),
    ("Algorithms", "Searching and sorting", "violet", "bsearch sorting quicksort quickselect countsort"),
    ("Algorithms", "Recursion and greedy", "amber", "backtracking greedy huffman"),
    ("Algorithms", "Graph algorithms", "green", "bfs dfs topo scc paths astar bellman floyd mst maxflow euler"),
    ("Algorithms", "Dynamic programming", "blue", "dp1 knapsack lis dp2 intervaldp bitdp treedp digitdp"),
    ("Algorithms", "Text algorithms", "pink", "strings rabinkarp ahocorasick palindrome"),
    ("Algorithms", "Bits, numbers and chance", "ink", "bits numbers reservoir geometry"),
    ("Large systems", "Structures at scale", "red", "ring ratelimit concurrent scale"),
    ("Software design", "Basics of good design", "amber", "oop coupling compose simple demeter"),
    ("Software design", "SOLID", "blue", "solid srp ocp lsp isp dip"),
    ("Software design", "Creational patterns", "red", "factorymethod abstractfactory builder prototype singleton"),
    ("Software design", "Structural patterns", "green", "adapter bridge composite decorator facade flyweight proxy"),
    ("Software design", "Behavioral patterns", "violet",
     "chain command interpreter iterator mediator memento observer state strategy template visitor"),
    ("Software design", "Later patterns", "pink", "di repository mvc breaker"),
    ("Software design", "Design interviews", "ink", "lld"),
    ("Networking", "How networks work", "blue", "netmodel ipaddr routing ethernet nat"),
    ("Networking", "Protocols of the web", "violet", "tcp dns http tls"),
    ("Networking", "Traffic and protection", "red", "loadbalancing cdn firewall"),
    ("Networking", "Software-defined networking", "green", "sdn openflow overlay nfv servicemesh sdwan"),
    ("Cloud services", "Cloud foundations", "ink", "cloudmodel regions aws azure gcp"),
    ("Cloud services", "Compute", "amber", "vms containers serverless"),
    ("Cloud services", "Storage and data", "blue", "objectstore blockfile sqldb nosqldb analytics"),
    ("Cloud services", "Connect", "green", "cloudnet cloudedge messaging"),
    ("Cloud services", "Secure and operate", "pink", "iam secrets observability iac resilience cloudcost"),
]
QUIZ_MOVES = {("windows", 1): "twoptr", ("lists", 0): "fastslow", ("stacks", 0): "monostack", ("stacks", 1): "queue",
              ("btrees", 1): "lsm", ("ranges", 0): "fenwick", ("ranges", 1): "prefix", ("paths", 1): "bellman",
              ("dp2", 0): "intervaldp", ("dp2", 1): "knapsack", ("strings", 1): "rabinkarp", ("prob", 1): "hll"}
DEEP_PARTS = ["Concept", "Under the hood", "Correctness", "Code", "Problem", "Why", "Pros and cons",
              "Worked example", "Questions", "Critical thinking", "FAQ"]


def qa_items(text):
    out = []
    for item in re.split(r"^\? ", text, flags=re.M)[1:]:
        q, a = item.split("\n", 1)
        out.append({"q": q.strip(), "a": a.strip()})
    return out


def load_deep():
    """Reads deep/*.md: one block per page, starting with '=== id'."""
    pages = []
    for path in sorted((ROOT / "deep").glob("*.md")):
        for block in re.split(r"^=== ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
            head, *parts = re.split(r"^## ", block, flags=re.M)
            name, *fields = head.strip().splitlines()
            page = {"id": name.strip(), "deep": {}}
            for line in fields:
                key, value = line.split(":", 1)
                page[key.strip()] = value.strip()
            for part in parts:
                title, text = part.split("\n", 1)
                title = title.strip()
                assert title in DEEP_PARTS, (page["id"], title)
                assert title not in page["deep"], (page["id"], "twice", title)
                page["deep"][title] = text.strip()
            code = page["deep"].get("Code", "")
            found = re.search(r"```python\n(.*?)\n```", code, re.S)
            page["code"] = found.group(1) if found else ""
            page["code_intro"] = code.replace(found.group(0), "").strip() if found else ""
            for k in ("Questions", "Critical thinking", "FAQ"):
                page[k] = qa_items(page["deep"].pop(k, ""))
            assert page["Critical thinking"] and page["FAQ"], page["id"]
            pages.append(page)
    return pages


DESIGN_PARTS = {"What is it?", "Flow", "Concept", "Under the hood", "Problem", "Why", "Pros and cons", "Worked example",
                "Code", "Questions", "Critical thinking", "FAQ", "Quiz"}


def parse_flow(text):
    """The calls between objects. First line: the names. Then 'A > B: call :: what happens', or '->' for an answer."""
    names, *lines = text.strip().splitlines()
    names, steps = [n.strip() for n in names.split(",")], []
    for line in lines:
        a, sign, b, call, note = re.fullmatch(r"(.+?) (->|>) (.+?): (.+?) :: (.+)", line).groups()
        assert len(call) <= 30, ("call is too long for the picture", call)
        steps.append([names.index(a), names.index(b), call, note, int(sign == "->")])
    assert 2 <= len(names) <= 5 and len(steps) > 2, names
    return {"names": names, "steps": steps}


def load_design():
    """Reads design/*.md and infra/*.md. One block holds a whole page: explanation, deep part, animation, quiz and problems."""
    pages, texts = [], {}
    for path in [p for d in ("design", "infra") for p in sorted((ROOT / d).glob("*.md"))]:
        for name, block in blocks_of(path):
            head, *parts = re.split(r"^## ", block, flags=re.M)
            page = {"id": name, **{k.strip(): v.strip() for k, v in (l.split(":", 1) for l in head.strip().splitlines())}}
            parts = {t.strip(): x.strip() for t, x in (p.split("\n", 1) for p in parts)}
            own = parts.pop("Practice", "")
            assert set(parts) == DESIGN_PARTS, (name, set(parts) ^ DESIGN_PARTS)
            first, *more = re.split(r"^### ", parts.pop("What is it?"), flags=re.M)
            texts[name] = {"like": page.pop("like"), "real": page.pop("real"),
                           "explain": [["What is it?", first.strip()], *([x.strip() for x in m.split("\n", 1)] for m in more)]}
            page["flow"], page["own_quiz"] = parse_flow(parts.pop("Flow")), parse_quiz(parts.pop("Quiz"))
            page["own_problems"] = [parse_problem(p) for p in re.split(r"^### ", own, flags=re.M)[1:]]
            page["words"] = [[x.strip() for x in w.split("=", 1)] for w in page["words"].split(";")]
            page["viz"] = "flow-" + name
            for k in ("Questions", "Critical thinking", "FAQ"):
                page[k] = qa_items(parts.pop(k))
                assert page[k], (name, k)
            found = re.search(r"```python\n(.*?)\n```", parts["Code"], re.S)
            page["code"], page["code_intro"] = found.group(1), parts["Code"].replace(found.group(0), "").strip()
            page["deep"] = parts
            pages.append(page)
    return pages, texts


def load_pages():
    """One page per structure or algorithm: the lesson (if any) joined with its deep part."""
    lessons = {l["id"]: l for l in load_lessons()}
    problems = {p["name"]: p for l in lessons.values() for p in l["problems"]}
    design, design_texts = load_design()
    deep = load_deep() + design
    split = lambda v: [x.strip() for x in v.split(";") if x.strip()]
    taken = {}
    for d in deep:                                   # questions that move to another page
        for part in split(d.get("take", "")):
            origin, numbers = part.split(":")
            for n in numbers.split(","):
                assert (origin, int(n)) not in taken, ("question taken twice", origin, n)
                taken[origin, int(n)] = d["id"]
    named = {n: d["id"] for d in deep for n in split(d.get("problems", ""))}
    assert set(named) <= set(problems), set(named) - set(problems)
    pages = []
    for d in deep:
        base = lessons.get(d["id"], {})
        page = {**{k: base.get(k, "") for k in ("title", "summary", "viz")}, "short": "",
                "sections": base.get("sections", []), "quiz": base.get("quiz", []),
                **{k: d[k] for k in ("title", "short", "summary", "viz") if d.get(k)},
                "id": d["id"], "kind": d["kind"], "deep": d["deep"], "code": d["code"], "code_intro": d["code_intro"],
                "critical": d["Critical thinking"], "faq": d["FAQ"],
                "skip": split(d.get("skip", "")), "hide": [x.strip() for x in d.get("hide", "").split(",")],
                "borrow": dict(x.split("=") for x in split(d.get("borrow", ""))), "easy": {k: split(d[k]) if k in ("use", "avoid", "remember") else d[k]
                                                           for k in ("use", "avoid", "remember") if k in d}}
        dropped = {int(x) for x in d.get("drop", "").split(",") if x.strip()}
        own = [{**q, "id": f"{d['id']}:{i}"} for i, q in enumerate(base.get("qa", []))]
        for i in dropped:
            assert (d["id"], i) in taken, ("dropped but not used anywhere", d["id"], i)
        page["qa"] = [q for i, q in enumerate(own) if (d["id"], i) not in taken]
        for part in split(d.get("take", "")):
            origin, numbers = part.split(":")
            page["qa"] += [{**lessons[origin]["qa"][int(n)], "id": f"{origin}:{n}"} for n in numbers.split(",")]
        page["qa"] += [{**q, "id": f"{d['id']}:q{i}"} for i, q in enumerate(d["Questions"])]
        page["problems"] = ([problems[n] for n in split(d["problems"])] if "problems" in d
                            else [p for p in base.get("problems", []) if p["name"] not in named])
        if "flow" in d:
            page.update(flow=d["flow"], aka=d["aka"], quiz=d["own_quiz"])
            page["easy"]["words"] = d["words"]
        pages.append(page)
    texts = {**load_explain(), **design_texts}
    assert set(texts) == {p["id"] for p in pages}, set(texts) ^ {p["id"] for p in pages}
    for p in pages:
        assert set(texts[p["id"]]) == {"explain", "like", "real"}, (p["id"], "explanation is not complete")
        p.update(texts[p["id"]])
    index = {p["id"]: p for p in pages}
    order = [(i, group, section) for section, group, _, ids in GROUPS for i in ids.split()]
    assert sorted(i for i, *_ in order) == sorted(index), "every page needs exactly one group"
    for i, group, section in order:
        index[i]["group"] = group
        kind = {"Data structures": "Data structure", "Algorithms": "Algorithm"}.get(section)
        assert kind in (None, index[i]["kind"]), (i, "is in the wrong section")
    pages = [index[i] for i, *_ in order]
    for (origin, n), target in QUIZ_MOVES.items():   # quiz questions about a topic that has its own page
        index[target]["quiz"] = index[target]["quiz"] + [lessons[origin]["quiz"][n]]
        index[origin]["quiz"] = [q for q in index[origin]["quiz"] if q is not lessons[origin]["quiz"][n]]
    assert set(lessons) <= {p["id"] for p in pages}
    used = [q["id"] for p in pages for q in p["qa"] if ":q" not in q["id"]]
    assert sorted(used) == sorted(f"{l}:{i}" for l, v in lessons.items() for i in range(len(v["qa"]))), "a question was lost"
    placed = [x["name"] for p in pages for x in p["problems"]]
    assert sorted(placed) == sorted(problems), (set(problems) - set(placed), [x for x in placed if placed.count(x) > 1])
    for d in design:
        index[d["id"]]["problems"] = d["own_problems"]
    add_practice(pages)
    return pages
