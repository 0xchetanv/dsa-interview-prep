# DSA interview prep

Read it online: https://0xchetanv.github.io/dsa-interview-prep/

Or open `index.html` in a browser. No server or install is needed. Running Python in the page needs an internet connection. The font loads from Google Fonts, and a system font is used offline.

There are 158 topic pages: 31 data structures, 41 algorithms, 39 on software design (SOLID, design patterns, object design interviews), 18 on networking (6 of them software-defined), 22 on cloud services (AWS, Azure, Google Cloud), 4 on large systems and 3 to start with. Their order and groups are set in `GROUPS` in `parse.py`. A page can be read at three levels: Start, Interview and Expert. The levels are set in `PARTS` in `site/app.js`. Each page has the same parts: Concept, Visualization, Problem and use, Pros and cons, Examples, Critical thinking, Q&A.

- `explain/*.md` - the explanation at the top of every page. `0-real.md` holds the real-life analogy (`like`) and the real use (`real`). In the other files, a line `@ picture :: text` is one step of a worked example
- `deep/*.md` - the in-depth part of every page: one block per page, starting with `=== id`
- `content/*.md` - the first 26 lessons, with all practice problems, interview questions and quizzes
- `design/*.md` - the pages on software design. One block holds the whole page. In `## Flow`, the first line names the parts, `A > B: call :: note` is a call and `A -> B: answer :: note` is an answer. The animation is drawn from it
- `infra/*.md` - the pages on networking and cloud, in the same format as `design/`. The main cloud limits and recent changes were checked in December 2026, not every detail
- `parse.py` - joins both into pages. A section in `deep/` replaces the section with the same role in `content/`. It stops if a question or problem would be lost
- `practice/1-structures.md`, `2-algorithms.md`, `3-new-topics.md` - more problems, most of them easy, with their checks. `checks.md` holds the checks of the older problems, `quiz.md` more quiz questions, and `other.md` JavaScript and C++ solutions
- `asked` in `site/extras.json` - the topics marked "Very often" and "Often" asked in big companies. The build stops if a study plan misses one that is asked very often
- `explain/sources.txt` - the links under "Where it is really used"
- `site/harness.py` - checks a solution. The page runs it in the browser with Pyodide, and the tests use the same file
- `site/languages.md` - the names of the structures in Java, C++ and JavaScript. The Java names are not run by a test
- `kids.html` - twelve small games for children from about 9 years. This page is written by hand and needs no build
- `site/simple.json` - use, avoid, new words and the race of the first 26 pages
- Picture language in `explain/`: a space separates cells, `~` is a space inside a cell, a vertical bar starts a new row, `_` is a gap, `[]` is an empty place, and a first letter sets the colour: `*` yellow, `!` blue, `+` green, `-` faded, `.` plain text
- `site/viz.js` with `site/guide.js`, and `site/viz2.js` - the animations and the rules shown beside them
- `site/measured.json` - results of `tools/measure.py`, shown under "Measured"
- `site/` - also the page template, styles and app code
- `build.py` - builds `index.html` from everything above
- `tests/test_samples.py` - runs the solutions of all practice problems
- `tests/test_practice.py` - runs every problem alone against the checks that the page uses
- `tests/test_other.py` - compiles and runs the C++ solutions, and writes `tests/other_js.html`: open it in a browser to run the JavaScript ones
- `tests/test_deep.py` - runs the code of every page against simple brute-force versions. Give page ids to test only those
- `tests/test_design.py` - runs the code of every design, networking and cloud page and compares each printed line with the comment behind its `print`

After a change:

    python3 tests/test_samples.py && python3 tests/test_deep.py && python3 tests/test_design.py && python3 tests/test_practice.py && python3 tests/test_other.py && python3 build.py

Fields at the top of a `deep/` block: `take` moves interview questions here from another lesson, `skip` hides old sections, `hide` hides parts of the old opener, and `borrow` uses a part of another opener.

Progress is saved in the browser. Use the Study plan page to copy a backup.

## Is it easy to understand? Test it with people

No test can show this. Ask three to five people who do not know the topic:

1. Give them one page at the Start level, and 15 minutes. Do not help.
2. Ask: "What is it, and when would you use it?" Write down their words.
3. Ask them to point at each sentence or picture that they had to read twice.
4. Watch them solve the first easy problem.

If two people stop at the same place, change that place. Every page also has a link "Something unclear? Tell us", which opens a GitHub issue.

To check every page in a browser (script errors and sideways overflow at five widths), run `python3 -m http.server 8765` and open `http://localhost:8765/tests/pages.html`.
