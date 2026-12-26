# DSA interview prep

Read it online: https://0xchetanv.github.io/dsa-interview-prep/

Or open `index.html` in a browser. No server or install is needed. The font loads from Google Fonts, and a system font is used offline.

There are 74 topic pages: 31 data structures, 37 algorithms, 4 on large systems and 2 to start with. Their order and groups are set in `GROUPS` in `parse.py`. Each one has the same parts: Concept, Visualization, Problem and use, Pros and cons, Examples, Critical thinking, Q&A.

- `explain/*.md` - the explanation at the top of every page. `0-real.md` holds the real-life analogy (`like`) and the real use (`real`). In the other files, a line `@ picture :: text` is one step of a worked example
- `deep/*.md` - the in-depth part of every page: one block per page, starting with `=== id`
- `content/*.md` - the first 26 lessons, with all practice problems, interview questions and quizzes
- `parse.py` - joins both into pages. A section in `deep/` replaces the section with the same role in `content/`. It stops if a question or problem would be lost
- `site/simple.json` - use, avoid, new words and the race of the first 26 pages
- Picture language in `explain/`: a space separates cells, `~` is a space inside a cell, a vertical bar starts a new row, `_` is a gap, `[]` is an empty place, and a first letter sets the colour: `*` yellow, `!` blue, `+` green, `-` faded, `.` plain text
- `site/viz.js` with `site/guide.js`, and `site/viz2.js` - the animations and the rules shown beside them
- `site/measured.json` - results of `tools/measure.py`, shown under "Measured"
- `site/` - also the page template, styles and app code
- `build.py` - builds `index.html` from everything above
- `tests/test_samples.py` - runs the solutions of all practice problems
- `tests/test_deep.py` - runs the code of every page against simple brute-force versions. Give page ids to test only those

After a change:

    python3 tests/test_samples.py && python3 tests/test_deep.py && python3 build.py

Fields at the top of a `deep/` block: `take` moves interview questions here from another lesson, `skip` hides old sections, `hide` hides parts of the old opener, and `borrow` uses a part of another opener.

Progress is saved in the browser. Use the Study plan page to copy a backup.
