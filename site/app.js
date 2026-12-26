{
const D = JSON.parse(document.getElementById('data').textContent), L = D.lessons, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const view = $('#view'), HUE = {amber: '#101114'}, LINE = Object.fromEntries(D.groups.map(g => [g[1], g])), SECTIONS = [...new Set(D.groups.map(g => g[0]))];
const line = g => `var(--${LINE[g][2]})`, on = g => LINE[g][2] === 'ink' ? 'var(--bg)' : HUE[LINE[g][2]] || 'light-dark(#fff,#0e1116)', inSection = s => D.groups.filter(g => g[0] === s).map(g => [g[1], L.filter(l => l.group === g[1])]);
const byId = Object.fromEntries(L.map(l => [l.id, l])), PROB = L.flatMap(l => l.problems.map(p => ({...p, lesson: l}))), pById = Object.fromEntries(PROB.map(p => [p.id, p]));
const CARDS = L.flatMap(l => [...l.qa.map(c => ({...c, kind: 'qa', lesson: l})), ...l.critical.map((c, i) => ({...c, id: l.id + ':c' + i, kind: 'critical', lesson: l})), ...l.faq.map((c, i) => ({...c, id: l.id + ':f' + i, kind: 'faq', lesson: l}))]), cById = Object.fromEntries(CARDS.map(c => [c.id, c]));

/* Design pages: the calls between the objects become an animation. */
L.filter(l => l.flow).forEach(l => { const {names, steps} = l.flow, text = h => new DOMParser().parseFromString(h, 'text/html').body.textContent; VIZ['flow-' + l.id] = {title: 'Who calls whom?', inputs: [], run: () => [{seq: {names, steps, k: 0}, note: 'These are the objects. Press Next step to see the first call.'}, ...steps.map((s, i) => ({seq: {names, steps, k: i + 1}, note: text(s[3])}))]}; GUIDE['flow-' + l.id] = {code: [], flat: 1, key: {on: 'makes the call', hot: 'receives it'}}; });

/* Saved progress. Lives only in this browser. */
const KEY = 'dsa-prep-v1', DAY = 864e5, blank = () => ({done: {}, prob: {}, cards: {}, mock: [], cur: null, plan: '8 weeks', level: 1});
const clean = x => { const s = blank(); if (!x || typeof x !== 'object') return s;
  for (const k in x.done || {}) if (byId[k] && x.done[k]) s.done[k] = 1;
  for (const k in x.prob || {}) if (pById[k] && ['solved', 'again'].includes(x.prob[k])) s.prob[k] = x.prob[k];
  for (const k in x.cards || {}) { const c = x.cards[k]; if (cById[k] && c && isFinite(c.box) && isFinite(c.due)) s.cards[k] = {box: Math.min(5, Math.max(0, +c.box | 0)), due: +c.due}; }
  if (Array.isArray(x.mock)) s.mock = x.mock.filter(m => m && pById[m.id] && isFinite(m.at) && Array.isArray(m.s) && m.s.length === 6).map(m => ({id: m.id, at: +m.at, min: +m.min || 0, s: m.s.map(v => Math.min(4, Math.max(0, +v | 0)))})).slice(-50);
  if (x.cur && pById[x.cur.id]) s.cur = {id: x.cur.id, used: +x.cur.used || 0, run: isFinite(x.cur.run) && x.cur.run ? +x.cur.run : 0, notes: String(x.cur.notes || '').slice(0, 20000), s: Array.isArray(x.cur.s) ? Array.from({length: 6}, (_, i) => Math.min(4, Math.max(0, +x.cur.s[i] | 0))) : [0, 0, 0, 0, 0, 0], end: !!x.cur.end};
  if (D.plans[x.plan]) s.plan = x.plan; if ([1, 2, 3].includes(x.level)) s.level = x.level; if (typeof x.motion === 'boolean') s.motion = x.motion; return s; };
let S = blank(), canSave = true; try { S = clean(JSON.parse(localStorage.getItem(KEY) || 'null')); } catch { canSave = false; }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); canSave = true; } catch { canSave = false; } };
const nextLesson = () => L.find(l => !S.done[l.id]);
const dueCards = (t, k = 'qa') => CARDS.filter(c => (!t || c.lesson.id === t) && (!k || c.kind === k) && (S.cards[c.id]?.due || 0) <= Date.now());
const opts = (a, v) => a.map(([k, t]) => `<option value="${k}"${k === v ? ' selected' : ''}>${t}</option>`).join('');
const topicOpts = v => opts([['', 'All topics']], v) + D.groups.map(([, g]) => `<optgroup label="${g}">${opts(L.filter(l => l.group === g).map(l => [l.id, l.short]), v)}</optgroup>`).join('');
const pct = (a, b) => b ? Math.round(a / b * 100) : 0;

/* How often big companies ask about a topic, from published guides. */
const ASKED = {very: 'Very often', often: 'Often'}, asked = l => D.asked.very.includes(l.id) ? 'very' : D.asked.often.includes(l.id) ? 'often' : '', badge = (l, t = '') => asked(l) ? `<b class="ask ${asked(l)}">${t}${t ? ASKED[asked(l)].toLowerCase() : ASKED[asked(l)]}</b>` : ''; let onlyAsked = false;
const askedHtml = () => `<div class="askbox"><h2>Asked in big companies</h2><p><b class="ask very">Very often</b> ${D.asked.very.length} topics. Learn these first, until you can write the code without help.</p><p><b class="ask often">Often</b> ${D.asked.often.length} topics. Learn these next.</p><p><button data-a="asked" aria-pressed="${onlyAsked}">Show only these ${D.asked.very.length + D.asked.often.length}</button></p>
  <details><summary>Where does this come from?</summary><div class="in"><p>Companies do not publish what they ask. The marks are based on the priorities in the <a href="https://www.techinterviewhandbook.org/coding-interview-study-plan/">Tech Interview Handbook</a> and on a <a href="https://dev.to/codeintuition/i-mapped-450-faang-problems-amazon-google-and-meta-dont-test-the-same-dsa-patterns-38df">comparison of more than 450 problems by company</a>. Where these say nothing or disagree, as for dynamic programming, we decided ourselves. A topic without a mark can still be asked.</p><p>For senior and principal roles there are also system design rounds. For these, read <a href="#scale">Scale</a>, <a href="#ring">Consistent hashing</a>, <a href="#ratelimit">Rate limiting</a>, <a href="#btrees">B-trees</a> and <a href="#concurrent">Concurrency</a>.</p></div></details></div>`;
/* Map: every group is one line with its stops, and the lines are sorted into sections. */
const ABOUT = {'Start here': 'New to code? Begin with the first page. If you can already read Python, skip it.', 'Data structures': 'Ways to store data. Each one makes some questions fast and others slow.', 'Algorithms': 'Step-by-step methods that solve a problem, using the structures above.', 'Large systems': 'What changes when many threads or many machines work together.', 'Software design': 'How to cut a program into parts that are easy to change. The three pattern groups are those of the classic book from 1994. Short on time? Read SOLID, then Strategy, Observer, Factory method, Decorator and the design interview.'};
const mapHtml = nx => SECTIONS.map(s => { const g = inSection(s).map(([n, ls]) => [n, onlyAsked ? ls.filter(asked) : ls]).filter(x => x[1].length); return !g.length ? '' : `<section class="kinds" id="k-${sid(s)}"><h2>${s} <small>${g.flatMap(x => x[1]).length} topics</small></h2><p class="lead">${ABOUT[s]}</p><div class="groups">${g.map(([n, ls]) => `<div class="group" style="--line:${line(n)}"><h3>${n}</h3><ul>${ls.map(l => `<li><a href="#${l.id}" class="${S.done[l.id] ? 'done' : ''}${l === nx ? ' next' : ''}">${l.short}${badge(l)}${l === nx ? '<em>Next stop</em>' : S.done[l.id] ? '<em>Done</em>' : ''}${l.aka ? `<small>${l.aka}</small>` : ''}</a></li>`).join('')}</ul></div>`).join('')}</div></section>`; }).join('');
function mapView() {
  const d = L.filter(l => S.done[l.id]).length, sv = PROB.filter(p => S.prob[p.id] === 'solved').length, nx = nextLesson();
  view.innerHTML = `<div class="band"><div class="wrap"><div class="top"><div><h1>Data structures, algorithms and design</h1><p class="lead">One deep page for each data structure, algorithm and design pattern, in plain English. Each page has three levels: Start, Interview and Expert.</p></div>${nx ? `<a class="btn main" href="#${nx.id}">${d ? 'Continue' : 'Start'}: ${nx.short}</a>` : '<a class="btn main" href="#mock">Take a mock interview</a>'}</div>
  <nav class="row jumps" aria-label="Sections">${SECTIONS.slice(1).map(s => `<button data-a="jump" data-to="k-${sid(s)}">${s}: ${inSection(s).flatMap(x => x[1]).length}</button>`).join('')}</nav><p style="margin:26px 0 0;max-width:none">Not using Python? See <a href="#languages">the names in Java, C++ and JavaScript</a>. For children from about 9 years, there is <a href="kids.html">a page with twelve small games</a>.</p>${askedHtml()}<div id="lines">${mapHtml(nx)}</div></div></div>
  <div class="band" style="background:var(--panel)"><div class="wrap stats"><div><b>${d} / ${L.length}</b>topics done</div><div><b>${sv} / ${PROB.length}</b>problems solved</div><div><b>${dueCards().length}</b>flashcards to review</div><div><b>${S.mock.length}</b>mock interviews</div></div></div>
  <div class="band"><div class="wrap"><h2>What every page contains</h2><div class="how">
  <div><h3>Concept</h3><p>An everyday example, how it works, what happens in memory, and why it is correct.</p></div>
  <div><h3>Visualization</h3><p>Move step by step with your own input. Then press "Quiz me" and choose the next rule yourself.</p></div>
  <div><h3>Problem and use</h3><p>The problem it solves, when to use it, and why this one and not another.</p></div>
  <div><h3>Pros and cons</h3><p>Costs, traps, and results that we measured on a real run.</p></div>
  <div><h3>Examples</h3><p>One example by hand, the full code, and problems with an editor that checks your answer.</p></div>
  <div><h3>Critical thinking</h3><p>Questions without an easy answer. This is where principal interviews are decided.</p></div>
  <div><h3>Q&amp;A</h3><p>Interview questions, frequent questions and a quick quiz. Answer aloud first.</p></div></div></div></div>
  <footer class="band"><p class="wrap">${canSave ? 'Progress is saved only in this browser. You can copy a backup on the <a href="#plan">Study plan</a> page.' : 'This browser blocks storage, so progress will be lost when you close the page.'} Code samples are in Python 3.</p></footer>`;
}

/* Lessons */
const sid = n => 's-' + n.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const statusText = s => s === 'solved' ? 'Solved' : s === 'again' ? 'Do again' : '';
/* Three depths of the same page. LV is the depth on the screen: a link can lead to a part that needs more than the chosen one. */
const LEVELS = [['Start', 'The idea, a picture, an animation, easy problems and a quiz.'], ['Interview', 'Adds costs, traps, the full code, more problems and interview questions.'], ['Expert', 'Adds memory layout, proofs and principal-level trade-offs.']];
let LV = 1;
const from = (n, h) => LV >= n ? h : '', DEEPER = {'Under the hood': 3, 'Why it is correct': 3, 'The wider family': 3};
const MIN = {}, minutes = (l, n) => MIN[l.id + n] ??= (() => { const keep = LV; LV = n; const w = PARTS.filter(p => p[0] !== 'watch').map(([, , f]) => f(l, 1)).join(' ').replace(/<pre>.*?<\/pre>|<div class="pic">.*?<\/div><\/div>/gs, ' ').replace(/<[^>]+>/g, ' ').split(/\s+/).length; LV = keep; return Math.max(3, Math.round(w / 180) + (l.viz.length ? 2 : 0)); })();
const hours = m => m < 90 ? `${Math.round(m / 5) * 5} minutes` : `${Math.round(m / 60)} hours`;
const solution = p => p.other ? `<div class="langs"><div class="row tabs" role="group" aria-label="Language">${[['py', 'Python'], ['js', 'JavaScript'], ['cpp', 'C++']].map(([k, t]) => `<button data-a="lang" data-v="${k}" aria-pressed="${k === 'py'}">${t}</button>`).join('')}</div>${[['py', p.code], ['js', esc(p.other.js)], ['cpp', esc(p.other.cpp)]].map(([k, c]) => `<div class="code" data-lang="${k}"${k === 'py' ? '' : ' hidden'}><button data-a="copy">Copy</button><pre><code>${c}</code></pre></div>`).join('')}</div>` : `<div class="code"><button data-a="copy">Copy</button><pre><code>${p.code}</code></pre></div>`;
const probHtml = p => `<details class="prob" id="${p.id}"><summary>${p.name}<span class="lv ${p.level}">${p.level}</span><span>${p.pattern}</span><span data-st="${p.id}">${statusText(S.prob[p.id])}</span></summary><div class="in"><p>${p.ask}</p><div class="tryit" data-try="${p.id}"><button class="main" data-a="tryit">Write and check your code</button></div>
  <details><summary>Hint</summary><div class="in"><p>${p.hint}</p></div></details><details><summary>Approach</summary><div class="in"><p>${p.approach}</p></div></details>
  <details><summary>Solution and cost</summary><div>${solution(p)}<p><strong>Cost:</strong> ${p.cost}</p></div></details><details><summary>Follow-up the interviewer may ask</summary><div class="in"><p>${p.followup}</p></div></details>
  <div class="row" style="padding:14px 0">${[['solved', 'Solved'], ['again', 'Do again']].map(([k, t]) => `<button data-a="prob" data-id="${p.id}" data-v="${k}" aria-pressed="${S.prob[p.id] === k}">${t}</button>`).join('')}</div></div></details>`;
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
const OPS = {n: n => n, half2: n => n * (n - 1) / 2, n2: n => n * n, quarter2: n => n * n / 4, n2x: n => 2 * n, n3x: n => 3 * n, n4x: n => 4 * n, n8x: n => 8 * n, log: n => Math.ceil(Math.log2(n)), log2x: n => 2 * Math.ceil(Math.log2(n)), log500: n => Math.ceil(Math.log(n) / Math.log(500)), nlogn: n => n * Math.ceil(Math.log2(n)), exp: n => 2 ** n, div64: n => Math.ceil(n / 64), c4: () => 4, c6: () => 6, c12288: () => 12288, ten11: n => n * 10 / 11, one11: n => n / 11, fib: n => { let a = 1, b = 1; for (let i = 0; i < n; i++) [a, b] = [b, a + b]; return 2 * a - 1; }};
const big = x => { x = Math.round(x); return x < 1e6 ? x.toLocaleString('en') : x < 1e9 ? +(x / 1e6).toFixed(1) + ' million' : x < 1e12 ? +(x / 1e9).toFixed(1) + ' billion' : +(x / 1e12).toFixed(1) + ' trillion'; };
const RNS = [10, 100, 1000, 1e4, 1e5, 1e6];
function raceHtml(r) { const fixed = typeof r.a[1] === 'number', ns = r.ns || RNS; return `<div class="race sub" id="race"><h3>Simple way or smart way?</h3>${fixed ? '' : `<label for="rn">Size of the input: <strong id="rnv"></strong></label><input type="range" id="rn" min="0" max="${ns.length - 1}" value="${Math.floor(ns.length / 2)}">`}
  ${[['a', r.a[0]], ['b', r.b[0]]].map(([k, t]) => `<div class="lane"><div><span>${t}</span><strong id="r${k}"></strong></div><div class="bar"><i id="b${k}"></i></div></div>`).join('')}<p id="rsay" role="status"></p>${r.note ? `<p class="soft">${r.note}</p>` : ''}</div>`; }
function race() { const r = lesson.easy.race; if (!r || !$('#race')) return; const fixed = typeof r.a[1] === 'number', n = fixed ? 0 : (r.ns || RNS)[$('#rn').value], [a, b] = [r.a[1], r.b[1]].map(f => fixed ? f : OPS[f](n)), m = Math.max(a, b), u = r.unit || 'steps';
  if (!fixed) $('#rnv').textContent = 'n = ' + n.toLocaleString('en'); $('#ra').textContent = big(a) + ' ' + u; $('#rb').textContent = big(b) + ' ' + u; $('#ba').style.width = Math.max(.6, a / m * 100) + '%'; $('#bb').style.width = Math.max(.6, b / m * 100) + '%';
  $('#rsay').textContent = a > b * 1.05 ? `The simple way needs about ${a / b < 10 ? +(a / b).toFixed(1) : big(a / b)} times more ${u.replace(' moved', ' to move')}.` : a < b * .95 ? 'At this size the simple way is better. Try a larger input.' : 'At this size there is little difference.'; }
const list = a => `<ul>${a.map(x => `<li>${x}</li>`).join('')}</ul>`;
let lesson = null;
const source = l => l.sources.length ? `<p class="soft" style="margin-top:12px">Read more: ${l.sources.map(([t, u]) => `<a href="${u}">${t}</a>`).join(', ')}</p>` : '';
const part = (t, h, id) => h ? `<div class="sub"${id ? ` id="${id}"` : ''}><h3>${t}</h3>${h}</div>` : '';
const ask = (a, id) => a.map((q, i) => `<details${id ? ` id="${id}${i}"` : ''}><summary>${q.q}</summary><div class="in">${q.a}</div></details>`).join('');
/* The parts of a page, in the order the reader sees them. An empty part is left out. */
const PARTS = [
['concept', 'Concept', l => part(...l.explain[0]) + `<div class="like"><h3>In real life</h3><p>${l.like}</p></div>` + l.explain.slice(1).map(x => part(...x)).join('') + `<div class="like used"><h3>Where it is really used</h3><p>${l.real}</p></div>`
  + source(l) + part('New words', l.easy.words.length && `<dl class="words">${l.easy.words.map(([w, d]) => `<div><dt>${w}</dt><dd>${d}</dd></div>`).join('')}</dl>`) + l.concept.map(c => from(l.group === 'Method' && !DEEPER[c[0]] ? 1 : DEEPER[c[0]] || 2, part(...c))).join('')],
['watch', 'Visualization', l => l.viz.length && `<p>${l.flow ? 'Follow the calls from object to object. Time runs from top to bottom. A dashed line is an answer.' : 'Press Next step. The dark line shows which rule is used. Change the input to try your own case.'}</p>${l.viz.length > 1 ? `<div class="row tabs">${l.viz.map((v, i) => `<button data-a="vtab" data-v="${v}" aria-pressed="${!i}">${VIZ[v].title}</button>`).join('')}</div>` : ''}<div class="viz" id="viz"></div>`],
['problem', 'Problem and use', l => part('The problem it solves', l.problem) + part('When to use it', `<div class="pc"><div class="pro"><h4>Good for</h4>${list(l.easy.use)}</div><div class="con"><h4>Not for</h4>${list(l.easy.avoid)}</div></div>`) + from(2, part('Why this one, and not another', l.why)) + (l.easy.race ? raceHtml(l.easy.race) : '')],
['pros', 'Pros and cons', l => `<div class="sub">${l.pros}</div>` + from(2, part('Cost', l.cost)) + from(2, part('Measured', l.measured && `<p>${l.measured.what}</p>${l.measured.table}<p>${l.measured.say}</p>`)) + from(2, part('Traps', l.traps))],
['examples', 'Examples', (l, count) => { const own = l.problems.filter(p => LV > 1 || p.level === 'Easy'), rest = l.problems.length - own.length; return from(l.group === 'Method' || l.flow ? 1 : 2, part(l.flow ? 'Step by step' : 'Step by step, by hand', l.worked) + part(l.flow ? 'Complete code' : 'Code from scratch', l.code && `${l.codeIntro}<div class="code"><button data-a="copy">Copy</button><pre><code>${l.code}</code></pre></div><div class="tryit" data-try=""><button data-a="tryit">Run and change this code</button></div>`))
  + (count ? '' : part('Practice problems', (own.length || rest) && `<p>Try each one on paper first. Open the hint only when you are stuck.</p>${own.map(probHtml).join('')}${rest ? `<p>${rest} harder ${rest > 1 ? 'problems wait' : 'problem waits'} at the Interview level. <button data-a="level" data-v="2">Show ${rest > 1 ? 'them' : 'it'}</button></p>` : ''}`)); }],
['critical', 'Critical thinking', l => from(3, (l.principal ? `<div class="deep"><h3>What a principal engineer adds</h3>${l.principal}</div>` : '') + part('Think first, then open', ask(l.critical, 'c-')))],
['qa', 'Q&amp;A', l => `<div class="like"><h3>Remember these</h3>${list(l.easy.remember)}</div>` + `<div class="sub"><h3>Explain it back</h3><p>Close your eyes and answer aloud, as if to a friend. If you get stuck, read that part again.</p><ol><li>What is it, in two sentences?</li><li>Which problem does it solve?</li><li>When would you <em>not</em> use it?</li></ol></div>` + from(2, part('Interview questions', l.qa.length && `<p>Answer aloud, then open to compare.</p>${ask(l.qa, 'q-')}`)) + from(2, part('Frequent questions', ask(l.faq, 'f-')))
  + part('Quick quiz', l.quiz.length && `<div class="quiz">${l.quiz.map((q, n) => `<fieldset><legend>${q.q}</legend>${shuffle([[q.right, 1], ...q.wrong.map(w => [w, 0])]).map(([t, ok]) => `<button data-a="quiz" data-ok="${ok}">${t}</button>`).join('')}<p class="msg" role="status" data-why="${n}"></p></fieldset>`).join('')}</div>`)]];
let spy;
function lessonView(l) {
  lesson = l; const nx = L[L.indexOf(l) + 1], parts = PARTS.map(([k, t, f]) => [k, t, f(l) || '']).filter(p => p[2]);
  view.innerHTML = `<div class="hero band" style="--line:${line(l.group)};--on:${on(l.group)}"><div class="wrap"><a href="#map">${LINE[l.group][0]}: ${l.group}</a><h1>${l.title}</h1><p>${l.summary}</p>${badge(l, 'Big companies ask this ')}</div></div>
  <div class="stepbar"><button data-a="topics" class="topics">Topics</button><nav class="steps scroll" style="--line:${line(l.group)}" aria-label="On this page" id="steps">${parts.map(([k, t]) => `<button data-a="jump" data-to="s-${k}">${t}</button>`).join('')}</nav></div>
  <div class="band"><div class="cols"><nav class="side" aria-label="All topics">${SECTIONS.map(s => `<h2>${s}</h2>${inSection(s).map(([n, ls]) => `<b>${n}</b>${ls.map(x => `<a href="#${x.id}" style="--line:${line(n)}" class="${S.done[x.id] ? 'done' : ''}"${x === l ? ' aria-current="page"' : ''}>${x.short}${asked(x) ? `<i class="ask ${asked(x)}"><span class="vh">, asked ${ASKED[asked(x)].toLowerCase()}</span></i>` : ''}</a>`).join('')}`).join('')}`).join('')}</nav><div id="part"><div class="levels" role="group" aria-label="Depth of this page">${LEVELS.map(([t], i) => `<button data-a="level" data-v="${i + 1}" aria-pressed="${LV === i + 1}">${t}<small>${minutes(l, i + 1)} min</small></button>`).join('')}<p>${LEVELS[LV - 1][1]}</p></div>${parts.map(([k, t, h]) => `<section id="s-${k}"><h2>${t}</h2>${h}</section>`).join('')}
  ${LV < 3 ? `<div class="like"><h3>Ready for more?</h3><p>${LEVELS[LV][1]}</p><p style="margin-top:14px"><button data-a="level" data-v="${LV + 1}" data-top="1">Open the ${LEVELS[LV][0]} level</button></p></div>` : ''}<div class="row foot"><button class="main" data-a="done" data-id="${l.id}">${S.done[l.id] ? 'Done. Mark as not done' : 'Mark topic as done'}</button>${nx ? `<a class="btn" href="#${nx.id}">Next topic: ${nx.short}</a>` : ''}<a class="unclear" href="https://github.com/0xchetanv/dsa-interview-prep/issues/new?title=${encodeURIComponent('Unclear: ' + l.title)}&amp;body=${encodeURIComponent('Which sentence or picture did you not understand?\n\nWhat did you expect?\n')}">Something unclear? Tell us</a></div></div></div></div>`;
  if (l.viz.length) startViz(l.viz[0]); race(); const cur = $('.side [aria-current]'), side = $('.side'); side.scrollTop = cur.offsetTop - side.offsetTop - 120; spyOn();
}
/* Lights up the part of the page that is being read. */
function spyOn() {
  const bar = $('#steps'); if (!bar) return; const y = bar.getBoundingClientRect().bottom + 90, b = [...bar.children]; let k = 0; b.forEach((x, i) => { if (document.getElementById(x.dataset.to).getBoundingClientRect().top <= y) k = i; }); if (k === spy && b[k].hasAttribute('aria-current')) return; spy = k;
  b.forEach((x, i) => { x.className = i < k ? 'past' : ''; i === k ? x.setAttribute('aria-current', 'step') : x.removeAttribute('aria-current'); }); bar.scrollTo({left: b[k].offsetLeft - bar.clientWidth / 2 + b[k].offsetWidth / 2, behavior: 'instant'});
}
addEventListener('scroll', spyOn, {passive: true});

/* Visualizer */
let V = null, timer = 0, speed = 1800, quiz = false, score = [0, 0];
const hits = f => V.g.code.map(([, re], i) => re && re.test(f.note) ? i : -1).filter(i => i >= 0);
function startViz(id) {
  const v = VIZ[id], g = GUIDE[id]; V = {id, v, g, k: 0, fr: []}; quiz = false; score = [0, 0];
  $('#viz').innerHTML = `<div class="ctl"><h2>${v.title}</h2>${!v.inputs.length ? '' : `<details class="own"${matchMedia('(max-width:700px)').matches ? '' : ' open'}><summary>Change the input</summary><div>${v.inputs.map(([t, d], i) => `<label>${esc(t)}<input id="vin${i}" value="${esc(d)}" autocomplete="off" autocapitalize="off" spellcheck="false"></label>`).join('')}</div></details>`}</div>
  <div class="ctl play"><button data-a="vb" id="vb">Back</button><button class="main" data-a="vn" id="vn">Next step</button><button data-a="vp" id="vp">Play</button>${g.code.length ? '<button data-a="vq" id="vq" aria-pressed="false">Quiz me</button>' : ''}<input type="range" id="vr" min="0" value="0" aria-label="Step"><span id="vc"></span></div>
  <p class="note" id="vnote" aria-live="polite"></p>
  <div class="split${g.code.length ? '' : ' solo'}"><div class="stage" id="vstage" tabindex="0" aria-label="Animation. Use the left and right arrow keys."></div>${g.code.length ? `<ol class="logic" id="vlogic" aria-label="The rules">${g.code.map(([t], i) => `<li><button data-a="vline" data-i="${i}" style="padding-left:${t.startsWith(' ') ? 30 : 12}px">${esc(t.trim())}</button></li>`).join('')}</ol>` : ''}</div>
  <div class="ctl low"><div class="key">${Object.entries(g.key).map(([c, t]) => `<span><i class="${c}"></i>${esc(t)}</span>`).join('')}</div><select id="vs" aria-label="Speed">${opts([['3000', 'Slow'], ['1800', 'Normal speed'], ['900', 'Fast']], String(speed))}</select><button data-a="motion" id="vm"></button></div>`;
  motionLabel();
  computeViz();
}
function computeViz() {
  stop(); const n = $('#vnote');
  try { V.fr = V.v.run(...V.v.inputs.map((_, i) => $('#vin' + i).value)); V.k = 0; n.classList.remove('err'); $('#vr').max = V.fr.length - 1; $('#vstage').innerHTML = ''; paint(0); }
  catch (e) { V.fr = []; $('#vstage').innerHTML = ''; n.classList.add('err'); n.textContent = e.message; $('#vc').textContent = ''; ['#vb', '#vn', '#vp'].forEach(s => $(s).disabled = true); }
}
function paint(ms = 0, say = '') {
  const f = V.fr[V.k], last = V.k === V.fr.length - 1, h = hits(f), ask = quiz && !last && hits(V.fr[V.k + 1]).length; paintFrame($('#vstage'), f, V.g.flat, ms); follow();
  $('#vnote').textContent = say + f.note + (ask ? ' Which rule comes next? Choose it from the list.' : quiz && last ? ` The end. You got ${score[0]} of ${score[1]} right the first time.` : '');
  $('#vlogic')?.querySelectorAll('button').forEach((b, i) => { b.className = h.includes(i) && !ask ? 'run' : ''; b.disabled = !ask; }); V.ask = ask; V.miss = false;
  $('#vr').value = V.k; $('#vc').textContent = `Step ${V.k + 1} of ${V.fr.length}`; $('#vb').disabled = !V.k; $('#vn').disabled = last; $('#vp').disabled = false;
}
const moving = () => S.motion ?? !calm.matches, motionLabel = () => { $('#vm').textContent = moving() ? 'Motion is on' : 'Turn motion on'; $('#vm').setAttribute('aria-pressed', moving()); };
const goStep = (d, say) => { if (!V.fr[V.k + d]) return; V.k += d; paint(moving() ? Math.min(700, speed * .45) : 0, say); };
function stop() { clearInterval(timer); timer = 0; const b = $('#vp'); if (b) b.textContent = 'Play'; }
function play() { if (timer) return stop(); if (quiz) ACT.vq(); if (V.k === V.fr.length - 1) { V.k = 0; paint(); } else goStep(1); $('#vp').textContent = 'Pause'; timer = setInterval(() => { if (!$('#viz') || V.k >= V.fr.length - 1) return stop(); goStep(1); }, speed); }

/* Practice */
const F = {q: '', ask: '', topic: '', level: '', st: ''};
/* On a small screen a wide picture scrolls. Keep the active cell in view. */
function follow() {
  const s = $('#vstage'); if (s.scrollWidth <= s.clientWidth + 4) return; const b = s.getBoundingClientRect(), a = [...s.querySelectorAll('.vr .hot,.tree .hot,.seq .now path')].map(x => x.getBoundingClientRect()); if (!a.length) return;
  if (!a.some(r => r.left >= b.left + 80 && r.right <= b.right - 8)) s.scrollBy({left: a[0].left + a[0].width / 2 - b.left - b.width / 2, behavior: 'instant'});
}
function practiceView() {
  view.innerHTML = `<div class="band"><div class="wrap"><h1>Practice problems</h1><p class="lead">Every solution has been run against tests. Click a problem to open it, write your own code and let the page check it.</p><div class="filters"><input id="fq" type="search" placeholder="Filter by name or pattern" aria-label="Filter by name or pattern" value="${esc(F.q)}"><select id="ft" aria-label="Topic">${topicOpts(F.topic)}</select><select id="fa" aria-label="How often the topic is asked">${opts([['', 'All topics, asked or not'], ['both', 'Asked in big companies'], ['very', 'Topic asked very often'], ['often', 'Topic asked often']], F.ask)}</select><select id="fl" aria-label="Level">${opts([['', 'All levels'], ['Easy', 'Easy'], ['Medium', 'Medium'], ['Hard', 'Hard']], F.level)}</select><select id="fs" aria-label="Status">${opts([['', 'Any status'], ['new', 'Not started'], ['again', 'Do again'], ['solved', 'Solved']], F.st)}</select><button data-a="random">Pick one for me</button></div><div id="plist"></div></div></div>`; listProblems();
}
const filtered = () => PROB.filter(p => (!F.ask || asked(p.lesson) === F.ask || F.ask === 'both' && asked(p.lesson)) && (!F.topic || p.lesson.id === F.topic) && (!F.level || p.level === F.level) && (!F.st || (S.prob[p.id] || 'new') === F.st) && (p.name + ' ' + p.pattern).toLowerCase().includes(F.q.toLowerCase().trim()));
function listProblems() { const a = filtered(); $('#plist').innerHTML = `<p>${a.length} of ${PROB.length} problems</p>` + (a.length ? `<div class="scroll"><table class="stack tight"><thead><tr><th>Problem</th><th>Level</th><th>Pattern</th><th>Topic</th><th>Status</th></tr></thead><tbody>${a.map(p => `<tr><td><a href="#${p.id}">${p.name}</a></td><td class="${p.level}">${p.level}</td><td>${p.pattern}</td><td>${p.lesson.short}${badge(p.lesson)}</td><td>${statusText(S.prob[p.id])}</td></tr>`).join('')}</tbody></table></div>` : '<p>No problem matches. Remove a filter to see more.</p>'); }

/* Flashcards: a wrong answer returns today, a right one waits longer each time. */
const GAP = [0, 1, 3, 7, 16, 35]; let cardTopic = '', cardKind = 'qa', card = null, shown = false;
function cardsView() {
  const due = dueCards(cardTopic, cardKind); if (!card || !due.includes(card)) { card = due.length ? due[Math.random() * Math.min(due.length, 12) | 0] : null; shown = false; }
  const all = CARDS.filter(c => (!cardTopic || c.lesson.id === cardTopic) && (!cardKind || c.kind === cardKind)), known = all.filter(c => (S.cards[c.id]?.box || 0) >= 3).length;
  view.innerHTML = `<div class="band"><div class="wrap" style="max-width:860px"><h1>Flashcards</h1><p class="lead">Answer aloud before you look. Cards you know come back later. Cards you miss come back today.</p><div class="filters"><select id="ct" aria-label="Topic">${topicOpts(cardTopic)}</select><select id="ck" aria-label="Kind of question">${opts([['qa', 'Interview questions'], ['critical', 'Critical thinking'], ['faq', 'Frequent questions'], ['', 'All questions']], cardKind)}</select><span style="align-self:center">${due.length} to review, ${known} of ${all.length} known well</span></div>
  <div class="card" aria-live="polite">${card ? `<span>${card.lesson.short}</span><h2>${card.q}</h2>${shown ? `<div>${card.a}</div><div class="row"><button data-a="rate" data-v="0">Missed it</button><button data-a="rate" data-v="1" class="main">Got it</button><button data-a="rate" data-v="2">Easy</button></div>` : '<div class="row"><button class="main" data-a="show">Show answer</button></div>'}` : `<h2>No cards to review${cardTopic ? ' in this topic' : ''}</h2><p>${all.length ? `The next one is due ${nextDue(all)}. ` : 'This topic has no cards of this kind. '}You can read a topic or try a mock interview.</p><div class="row"><a class="btn main" href="#mock">Mock interview</a></div>`}</div></div></div>`;
}
function nextDue(all) { const t = Math.min(...all.map(c => S.cards[c.id]?.due || 0)); return new Date(t).toLocaleDateString(undefined, {weekday: 'long', day: 'numeric', month: 'long'}); }

/* Mock interview */
const STAGES = [[5, 'Clarify, examples'], [10, 'Brute force and cost'], [18, 'Better plan, agree'], [35, 'Code'], [40, 'Test by hand'], [45, 'Trade-offs, scale']], TOTAL = 45 * 60; let tick = 0, mLevel = '', mTopic = '';
const used = () => S.cur ? S.cur.used + (S.cur.run ? (Date.now() - S.cur.run) / 1e3 : 0) : 0;
function mockView() {
  clearInterval(tick); const c = S.cur;
  if (!c) { view.innerHTML = `<div class="band"><div class="wrap"><h1>Mock interview</h1><p class="lead">45 minutes, one unseen problem. Speak aloud all the time, and write code on paper or in a plain editor.</p><div class="filters"><select id="ml" aria-label="Level">${opts([['', 'Medium or Hard'], ['Easy', 'Easy'], ['Medium', 'Medium'], ['Hard', 'Hard']], mLevel)}</select><select id="mt" aria-label="Topic">${topicOpts(mTopic)}</select><button class="main" data-a="mstart">Start the interview</button></div><p class="msg" id="mmsg" role="status"></p>
    <h2 style="margin-top:26px">Past interviews</h2>${S.mock.length ? `<div class="scroll"><table class="stack"><thead><tr><th>Date</th><th>Problem</th><th>Minutes</th><th>Score</th><th>Work on</th></tr></thead><tbody>${S.mock.slice().reverse().map(m => `<tr><td>${new Date(m.at).toLocaleDateString()}</td><td><a href="#${m.id}">${pById[m.id].name}</a></td><td>${m.min}</td><td>${m.s.reduce((a, b) => a + b, 0)} / 24</td><td>${D.rubric[m.s.indexOf(Math.min(...m.s))][0]}</td></tr>`).join('')}</tbody></table></div>` : '<p>None yet. Your scores and weakest area will show here.</p>'}</div></div>`; return; }
  const p = pById[c.id];
  if (!c.end) { view.innerHTML = `<div class="band"><div class="wrap"><div class="clock" id="clock" role="timer"></div><div class="stages" id="stages">${STAGES.map(([m, t], i) => `<div style="flex:${m - (STAGES[i - 1]?.[0] || 0)} 1 0">${t}</div>`).join('')}</div><div class="card"><h2>${p.name}</h2><p>${p.ask}</p></div>
    <details><summary>Hint (a real interviewer would give this if you are stuck)</summary><div class="in"><p>${p.hint}</p></div></details><label for="mnotes" style="display:block;font-weight:700;margin:20px 0 8px">Notes: questions, examples, cost, code</label><textarea id="mnotes" spellcheck="false" style="font-family:var(--mono)">${esc(c.notes)}</textarea><div class="row" style="margin-top:16px"><button data-a="mpause" id="mpause"></button><button class="main" data-a="mend">Finish and compare</button><button data-a="mquit">Stop without a score</button></div></div></div>`; tock(); tick = setInterval(tock, 500); return; }
  view.innerHTML = `<div class="band"><div class="wrap"><h1>Compare and score</h1><p class="lead">${p.name}, ${Math.round(c.used / 60)} minutes. Be honest: a low score shows you what to practise.</p><h3>Approach</h3><p>${p.approach}</p><h3>Cost</h3><p>${p.cost}</p><h3>Solution</h3><div class="code"><button data-a="copy">Copy</button><pre><code>${p.code}</code></pre></div><h3>Follow-up</h3><p>${p.followup}</p>${c.notes.trim() ? `<details><summary>Your notes</summary><pre><code>${esc(c.notes)}</code></pre></details>` : ''}
  <h2 style="margin-top:34px">Score yourself from 1 (weak) to 4 (strong)</h2>${D.rubric.map(([t, d], i) => `<div class="score" role="group" aria-label="${t}"><div><strong>${t}</strong><p>${d}</p></div><div class="row">${[1, 2, 3, 4].map(v => `<button data-a="score" data-i="${i}" data-v="${v}" aria-pressed="${c.s[i] === v}">${v}</button>`).join('')}</div></div>`).join('')}<div class="row" style="margin-top:20px"><button class="main" data-a="msave" ${c.s.every(Boolean) ? '' : 'disabled'}>Save score</button><button data-a="mquit">Discard</button></div></div></div>`;
}
function tock() { const el = $('#clock'); if (!el || !S.cur) return clearInterval(tick); const u = used(), left = Math.round(TOTAL - u), a = Math.abs(left); el.textContent = (left < 0 ? '+' : '') + (a / 60 | 0) + ':' + String(a % 60).padStart(2, '0'); el.style.color = left < 0 ? 'var(--red)' : ''; const now = STAGES.findIndex(s => u < s[0] * 60); [...$('#stages').children].forEach((d, i) => d.className = now < 0 || i < now ? 'past' : i === now ? 'now' : ''); $('#mpause').textContent = S.cur.run ? 'Pause' : 'Continue'; }

/* Pattern finder */
function finderView() { view.innerHTML = `<div class="band"><div class="wrap"><h1>Pattern finder</h1><p class="lead">What does the question say? Find the clue, then the tool. Use it as a first guess, and prove that it fits.</p><div class="filters"><input id="pq" type="search" placeholder="Type a clue, such as sorted, cheapest, stream" aria-label="Type a clue"></div><div id="clues"></div></div></div>`; listClues(''); }
function listClues(q) { q = q.toLowerCase().trim(); const a = D.clues.filter(c => (c.join(' ') + byId[c[2]].title).toLowerCase().includes(q)); $('#clues').innerHTML = a.length ? `<div class="scroll"><table class="stack"><thead><tr><th>The question says</th><th>Try</th><th>Because</th></tr></thead><tbody>${a.map(c => `<tr><td>${esc(c[0])}</td><td><a href="#${c[2]}"><strong>${esc(c[1])}</strong></a></td><td>${esc(c[3])}</td></tr>`).join('')}</tbody></table></div>` : '<p>No clue matches. Try a shorter word.</p>'; }

/* Names and traps in other languages */
function languagesView() { view.innerHTML = `<div class="band"><div class="wrap"><h1>Other languages</h1><p class="lead">The ideas are the same everywhere. Only the names change. ${PROB.filter(p => p.other).length} basic problems also have tested solutions in JavaScript and C++.</p>${D.languages}<h2>Problems with JavaScript and C++ solutions</h2><ul>${PROB.filter(p => p.other).map(p => `<li><a href="#${p.id}">${p.name}</a></li>`).join('')}</ul></div></div>`; }

/* Plan */
function planView() {
  view.innerHTML = `<div class="band"><div class="wrap"><h1>Study plan</h1><p class="lead">Choose the time you have. Tick a topic when you can explain it aloud and solve its problems without the answer.</p><p>Reading time for this plan: about ${hours(D.plans[S.plan].flatMap(w => w[1]).reduce((a, x) => a + minutes(byId[x], S.level), 0))} at the ${LEVELS[S.level - 1][0]} level${S.level > 1 ? '' : ', and ' + hours(D.plans[S.plan].flatMap(w => w[1]).reduce((a, x) => a + minutes(byId[x], 2), 0)) + ' at the Interview level'}. Plan at least the same time again for problems. ${S.plan === '1 week' ? 'With one week, read the Start level of every page, and the Interview level only for topics that you do not know yet.' : ''}</p><div class="row" style="margin:22px 0">${Object.keys(D.plans).map(k => `<button data-a="plan" data-v="${k}" aria-pressed="${k === S.plan}">${k}</button>`).join('')}</div>
  ${D.plans[S.plan].map(([t, ids], i) => { const ps = ids.flatMap(x => byId[x].problems), d = ids.filter(x => S.done[x]).length; return `<div class="week"><div><h3>${t.startsWith('Day') ? t : `Week ${i + 1}: ${t}`}</h3><p>${d} of ${ids.length} topics, ${ps.filter(p => S.prob[p.id] === 'solved').length} of ${ps.length} problems</p></div><div>${ids.map(x => `<label><input type="checkbox" data-done="${x}"${S.done[x] ? ' checked' : ''}><a href="#${x}">${byId[x].title}</a>${badge(byId[x])}</label>`).join('')}</div></div>`; }).join('')}
  <div class="how" style="margin-top:20px"><div><h3>Every day</h3><p>10 minutes of flashcards. One new problem. One old problem marked "Do again".</p></div><div><h3>Every week</h3><p>One mock interview from week 2, then two in the last weeks. If possible, do some with another person.</p></div><div><h3>Last two days</h3><p>No new topics. Read the pattern finder, repeat easy wins, and sleep well.</p></div></div>
  <h2 style="margin-top:44px">Move or back up your progress</h2><p>Progress is saved only in this browser. Copy this text and keep it somewhere safe. To restore, paste it here and press Restore.</p><textarea id="backup" spellcheck="false" aria-label="Progress backup" style="font-family:var(--mono);font-size:14px">${esc(JSON.stringify(S))}</textarea><div class="row" style="margin-top:12px"><button data-a="bcopy">Copy backup</button><button data-a="brestore">Restore</button></div><p class="msg" id="bmsg" role="status"></p></div></div>`;
}

/* Search */
const plain = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent; };
let INDEX;
const makeIndex = () => [...L.map(l => ({t: l.title, k: l.kind, h: l.id, aka: l.aka, x: l.short + ' ' + l.summary + ' ' + plain([l.explain.flat().join(' '), l.like, l.real, l.easy.words.flat().join(' '), l.concept.map(c => c[1]).join(' '), l.problem, l.why, l.pros, l.cost, l.traps, l.worked, l.principal].join(' '))})), ...PROB.map(p => ({t: p.name, k: p.level + ' problem', h: p.id, x: p.pattern + ' ' + plain(p.ask)})),
  ...L.flatMap(l => [['qa', 'q-', 'Question'], ['critical', 'c-', 'Critical thinking'], ['faq', 'f-', 'FAQ']].flatMap(([f, id, k]) => l[f].map((c, i) => ({t: plain(c.q), k, h: l.id, x: l.title + ' ' + plain(c.a), sec: id + i}))))].map(e => ({...e, tl: (e.t + ' ' + (e.sec ? '' : (byId[e.h]?.short || '') + ' ' + (e.aka || ''))).toLowerCase(), xl: e.x.toLowerCase()}));
function search(q) {
  const box = $('#results'); q = q.toLowerCase().trim(); if (q.length < 2) { box.hidden = true; return; } INDEX ||= makeIndex(); const w = q.split(/\s+/);
  const a = INDEX.map(e => [w.every(x => e.tl.includes(x)) ? 2 : w.every(x => (e.tl + ' ' + e.xl).includes(x)) ? 1 : 0, e]).filter(r => r[0]).sort((p, r) => r[0] - p[0]).slice(0, 14);
  box.hidden = false; box.innerHTML = a.length ? a.map(([, e]) => `<a href="#${e.h}" data-a="result"${e.sec ? ` data-to="${e.sec}"` : ''}>${esc(e.t)} <span>${e.k}</span></a>`).join('') : '<p style="margin:0">Nothing found. Try another word.</p>';
}

/* Routes */
const VIEWS = {map: mapView, practice: practiceView, cards: cardsView, mock: mockView, finder: finderView, plan: planView, languages: languagesView}; let jumpTo = '';
function route() {
  $('dialog')?.close();
  stop(); clearInterval(tick); let h = location.hash.slice(1); const p = pById[h]; if (!VIEWS[h] && !byId[h] && !p) h = 'map';
  const l = p ? p.lesson : byId[h]; $$('#nav a').forEach(a => a.getAttribute('href') === '#' + h ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  const need = p && p.level !== 'Easy' ? 2 : !jumpTo ? 1 : jumpTo.startsWith('c-') ? 3 : 2; LV = Math.max(S.level, need); l ? lessonView(l) : VIEWS[h](); const to = p ? document.getElementById(p.id) : jumpTo && document.getElementById(jumpTo); jumpTo = '';
  if (to?.tagName === 'DETAILS') to.open = true; if (to) to.scrollIntoView({behavior: 'instant'}); else scrollTo({top: 0, behavior: 'instant'}); if (l) spyOn();
}
const go = h => location.hash === '#' + h ? route() : location.hash = h;
const copy = async (b, t) => { const old = b.textContent; try { await navigator.clipboard.writeText(t); b.textContent = 'Copied'; } catch { b.textContent = 'Select and copy'; } setTimeout(() => b.textContent = old, 1500); };
/* Python in the page. It runs in a worker, so that an endless loop can be stopped. */
const PY = 'https://cdn.jsdelivr.net/pyodide/v0.29.5/full/', DRAFT = 'dsa-code-v1'; let drafts = {}, py = null, pyJob = null, pyTimer = 0;
try { drafts = JSON.parse(localStorage.getItem(DRAFT) || '{}') || {}; } catch { }
const keepDraft = (id, t) => { if (!id) return; drafts[id] = t.slice(0, 20000); try { localStorage.setItem(DRAFT, JSON.stringify(drafts)); } catch { } };
const pyWorker = () => `importScripts(${JSON.stringify(PY + 'pyodide.js')}); const ready = loadPyodide({indexURL: ${JSON.stringify(PY)}}).then(p => { p.runPython(${JSON.stringify(D.harness + '\nimport json\n')}); postMessage({ready: 1}); return p; }).catch(e => postMessage({fail: String(e)})); onmessage = async e => { const p = await ready; if (!p) return; for (const [k, v] of Object.entries(e.data)) p.globals.set('_' + k, v); postMessage({result: p.runPython('json.dumps(check(_given, _code, _checks))')}); };`;
function pyStop(msg) { clearTimeout(pyTimer); py?.terminate(); py = null; const j = pyJob; pyJob = null; if (j) j(msg ? {error: msg, rows: [], out: ''} : null); }
function pyRun(job, say) { return new Promise(done => {
  const wait = () => { say('Running'); clearTimeout(pyTimer); pyTimer = setTimeout(() => pyStop('Stopped after 10 seconds. Is there a loop that never ends?'), 10000); }, broken = () => pyStop('Python could not be loaded. It needs an internet connection, and some viewers block it. The page at 0xchetanv.github.io/dsa-interview-prep can run it.');
  pyJob = done; if (!py) { try { py = new Worker(URL.createObjectURL(new Blob([pyWorker()], {type: 'text/javascript'}))); py.isReady = false; } catch { return broken(); } }
  const w = py; w.onerror = e => { e.preventDefault(); broken(); }; w.onmessage = e => { if (e.data.ready) { w.isReady = true; wait(); } else if (e.data.fail) broken(); else { clearTimeout(pyTimer); pyJob = null; done(JSON.parse(e.data.result)); } };
  if (w.isReady) wait(); else { say('Loading Python. The first time takes some seconds'); pyTimer = setTimeout(broken, 90000); } w.postMessage(job); }); }
function editor(box) { const id = box.dataset.try, p = pById[id], own = p ? p.starter : box.previousElementSibling.querySelector('pre').textContent;
  box.innerHTML = `<label>Your code<textarea class="ed" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" aria-describedby="edh"></textarea></label><p class="soft" id="edh">Tab moves the text to the right. To leave the box with the keyboard, press Escape and then Tab.</p><div class="row"><button class="main" data-a="run">${p ? 'Run and check' : 'Run'}</button><button data-a="fresh">Start again</button></div><div class="result" role="status"></div>`;
  const t = box.querySelector('textarea'); t.value = drafts[id] || own; t.rows = Math.min(24, Math.max(6, t.value.split('\n').length + 2)); box.own = own; t.focus({preventScroll: true}); }
function editorKeys(e) { const t = e.target, a = t.selectionStart, line = t.value.slice(t.value.lastIndexOf('\n', a - 1) + 1, a), put = s => { if (!document.execCommand('insertText', false, s)) t.setRangeText(s, a, t.selectionEnd, 'end'); };
  if (e.key === 'Escape') t.free = true; else if (e.key === 'Tab' && !t.free && !e.shiftKey) { e.preventDefault(); put('    '); } else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); t.closest('.tryit').querySelector('[data-a=run]').click(); } else if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); put('\n' + line.match(/^ */)[0] + (/:\s*(#.*)?$/.test(line) ? '    ' : '')); } if (e.key !== 'Escape' && e.key !== 'Tab') t.free = false; }

const ACT = {
  level(b) { const v = +b.dataset.v, y = b.dataset.top ? 0 : b.getBoundingClientRect().top, inTop = b.closest('.levels'); S.level = LV = v; save(); lessonView(lesson); if (inTop) scrollBy({top: $('.levels').getBoundingClientRect().top - y, behavior: 'instant'}); else $('.levels').scrollIntoView({behavior: 'instant'}); $(`.levels [data-v="${v}"]`).focus({preventScroll: true}); spyOn(); },
  lang(b) { const w = b.closest('.langs'); w.querySelectorAll('[data-a=lang]').forEach(x => x.setAttribute('aria-pressed', x === b)); w.querySelectorAll('[data-lang]').forEach(x => x.hidden = x.dataset.lang !== b.dataset.v); },
  tryit: b => editor(b.parentNode),
  asked(b) { onlyAsked = !onlyAsked; b.setAttribute('aria-pressed', onlyAsked); $('#lines').innerHTML = mapHtml(nextLesson()); },
  fresh(b) { const x = b.closest('.tryit'); x.querySelector('textarea').value = x.own; delete drafts[x.dataset.try]; keepDraft('', ''); try { localStorage.setItem(DRAFT, JSON.stringify(drafts)); } catch { } x.querySelector('.result').textContent = ''; },
  async run(b) { const x = b.closest('.tryit'), p = pById[x.dataset.try], o = x.querySelector('.result'); if (pyJob) return pyStop('Stopped.'); const label = b.textContent; b.textContent = 'Stop'; const r = await pyRun({given: p ? p.given : '', code: x.querySelector('textarea').value, checks: p ? p.checks : ''}, t => o.textContent = t + ' ...'); b.textContent = label; if (!r) return;
    const good = r.rows.filter(y => y.ok).length, all = p && !r.error && good === r.rows.length;
    o.innerHTML = `${r.error ? `<p class="no"><strong>${esc(r.error)}</strong></p>` : ''}${r.rows.length ? `<p class="${all ? 'yes' : 'no'}"><strong>${all ? 'All checks passed. Now compare your cost with the solution.' : `${good} of ${r.rows.length} checks passed.`}</strong></p><ul>${r.rows.map(y => `<li class="${y.ok ? 'yes' : 'no'}">${y.ok ? 'Right' : 'Wrong'}: <code>${esc(y.test)}</code>${y.ok ? '' : `<br>Your answer: <code>${esc(y.got)}</code>. Expected: <code>${esc(y.want)}</code>`}</li>`).join('')}</ul>` : ''}${r.out ? `<p>Printed:</p><pre><code>${esc(r.out)}</code></pre>` : ''}${!p && !r.error && !r.out ? '<p>It ran without an error, but printed nothing. Add a line such as <code>print(...)</code> to see a result.</p>' : ''}`;
    if (all && S.prob[p.id] !== 'solved') { S.prob[p.id] = 'solved'; save(); $$(`[data-a=prob][data-id="${p.id}"]`).forEach(y => y.setAttribute('aria-pressed', y.dataset.v === 'solved')); const st = $(`[data-st="${p.id}"]`); if (st) st.textContent = 'Solved'; } },
  topics() { const d = document.createElement('dialog'); d.className = 'sheet'; d.setAttribute('aria-label', 'All topics'); d.innerHTML = `<div class="sheettop"><strong>All topics</strong><button data-a="shut">Close</button></div>${$('.side').outerHTML}`; document.body.append(d); d.onclose = () => d.remove(); d.onclick = e => { if (e.target === d || e.target.closest('.side a')) d.close(); }; d.showModal(); d.querySelector('[aria-current]')?.scrollIntoView({block: 'center', behavior: 'instant'}); },
  shut(b) { b.closest('dialog').close(); },
  jump(b, e) { e.preventDefault(); document.getElementById(b.dataset.to).scrollIntoView(); },
  copy: b => copy(b, b.parentNode.querySelector('pre').textContent),
  prob(b) { const {id, v} = b.dataset; if (S.prob[id] === v) delete S.prob[id]; else S.prob[id] = v; save(); $$(`[data-a=prob][data-id="${id}"]`).forEach(x => x.setAttribute('aria-pressed', S.prob[id] === x.dataset.v)); $(`[data-st="${id}"]`).textContent = statusText(S.prob[id]); },
  quiz(b) { const f = b.closest('fieldset'), l = lesson, m = f.querySelector('[data-why]'), ok = b.dataset.ok === '1'; f.querySelectorAll('button').forEach(x => { x.disabled = true; if (x.dataset.ok === '1') x.classList.add('ok'); }); if (!ok) b.classList.add('no'); m.innerHTML = (ok ? 'Correct. ' : 'Not quite. ') + l.quiz[m.dataset.why].why; },
  done(b) { const id = b.dataset.id; S.done[id] ? delete S.done[id] : S.done[id] = 1; save(); b.textContent = S.done[id] ? 'Done. Mark as not done' : 'Mark topic as done'; $(`.side a[href="#${id}"]`)?.classList.toggle('done', !!S.done[id]); },
  vn() { stop(); goStep(1); }, vb() { stop(); goStep(-1); }, vp: play,
  vq() { stop(); quiz = !quiz; score = [0, 0]; $('#vq').setAttribute('aria-pressed', quiz); if (quiz && V.k === V.fr.length - 1) V.k = 0; paint(); },
  vline(b) { if (!V.ask) return; const ok = hits(V.fr[V.k + 1]).includes(+b.dataset.i); if (!V.miss) { score[1]++; if (ok) score[0]++; } if (ok) return goStep(1, 'Right. '); V.miss = true; b.className = 'bad'; b.disabled = true; $('#vnote').textContent = 'Not this one. Look at the picture again: what is true right now?'; },
  motion() { S.motion = !moving(); save(); motionLabel(); if (S.motion && V.k) { V.k--; paint(); goStep(1); } },
  vtab(b) { stop(); $$('.tabs button').forEach(x => x.setAttribute('aria-pressed', x === b)); startViz(b.dataset.v); },
  random() { const a = filtered().filter(p => S.prob[p.id] !== 'solved'), b = a.length ? a : filtered(); if (b.length) go(b[Math.random() * b.length | 0].id); },
  show() { shown = true; cardsView(); $('[data-v="1"][data-a=rate]').focus(); },
  rate(b) { const v = +b.dataset.v, o = S.cards[card.id]?.box || 0, box = v ? Math.min(5, o + v) : 0; S.cards[card.id] = {box, due: v ? Date.now() + GAP[box] * DAY : Date.now() + 6e5}; save(); card = null; cardsView(); $('[data-a=show]')?.focus(); },
  mstart() { mLevel = $('#ml').value; mTopic = $('#mt').value; let a = PROB.filter(p => (mLevel ? p.level === mLevel : p.level !== 'Easy') && (!mTopic || p.lesson.id === mTopic)); if (!a.length) { $('#mmsg').textContent = 'No problem fits both choices. Change the level or topic.'; return; } const fresh = a.filter(p => !S.prob[p.id] && !S.mock.some(m => m.id === p.id)); if (fresh.length) a = fresh; S.cur = {id: a[Math.random() * a.length | 0].id, used: 0, run: Date.now(), notes: '', s: [0, 0, 0, 0, 0, 0], end: false}; save(); mockView(); scrollTo(0, 0); },
  mpause() { const c = S.cur; c.used = used(); c.run = c.run ? 0 : Date.now(); save(); tock(); },
  mend() { S.cur.used = used(); S.cur.run = 0; S.cur.end = true; save(); mockView(); scrollTo(0, 0); },
  mquit() { S.cur = null; save(); mockView(); },
  score(b) { S.cur.s[b.dataset.i] = +b.dataset.v; save(); $$(`[data-a=score][data-i="${b.dataset.i}"]`).forEach(x => x.setAttribute('aria-pressed', x === b)); $('[data-a=msave]').disabled = !S.cur.s.every(Boolean); },
  msave() { const c = S.cur; S.mock.push({id: c.id, at: Date.now(), min: Math.round(c.used / 60), s: c.s}); S.cur = null; save(); mockView(); scrollTo(0, 0); },
  plan(b) { S.plan = b.dataset.v; save(); planView(); },
  bcopy: b => copy(b, $('#backup').value),
  brestore() { let x; try { x = JSON.parse($('#backup').value); if (!x || typeof x !== 'object' || !x.done) throw 0; } catch { $('#bmsg').textContent = 'This is not a valid backup. Paste the full text you copied.'; return; } S = clean(x); save(); planView(); $('#bmsg').textContent = 'Progress restored.'; },
  result(b) { jumpTo = b.dataset.to || ''; $('#results').hidden = true; $('#search').value = ''; if (location.hash === b.getAttribute('href')) route(); }
};
document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b) ACT[b.dataset.a](b, e); else if (!e.target.closest('#results,#search')) $('#results').hidden = true; });
document.addEventListener('input', e => { const t = e.target, v = t.value; if (t.className === 'ed') return keepDraft(t.closest('.tryit').dataset.try, v);
  if (t.id === 'search') search(v); else if (t.id === 'fq') { F.q = v; listProblems(); } else if (t.id === 'ft') { F.topic = v; listProblems(); } else if (t.id === 'fa') { F.ask = v; listProblems(); } else if (t.id === 'fl') { F.level = v; listProblems(); } else if (t.id === 'fs') { F.st = v; listProblems(); }
  else if (t.id === 'ct' || t.id === 'ck') { t.id === 'ct' ? cardTopic = v : cardKind = v; card = null; cardsView(); $('#' + t.id).focus(); } else if (t.id === 'pq') listClues(v); else if (t.id === 'mnotes') { S.cur.notes = v; save(); } else if (t.id === 'rn') race(); else if (t.id === 'vs') { speed = +v; stop(); } else if (t.id === 'vr') { stop(); V.k = +v; if (V.fr.length) paint(moving() ? 250 : 0); } else if (/^vin/.test(t.id)) computeViz();
  else if (t.dataset.done) { t.checked ? S.done[t.dataset.done] = 1 : delete S.done[t.dataset.done]; save(); const y = scrollY; planView(); scrollTo({top: y, behavior: 'instant'}); $(`[data-done="${t.dataset.done}"]`).focus(); } });
document.addEventListener('keydown', e => { if (e.target.className === 'ed') return editorKeys(e); if (e.key === 'Escape') $('#results').hidden = true; if (e.target.id === 'vstage' && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); stop(); goStep(e.key === 'ArrowRight' ? 1 : -1); } });
new MutationObserver(() => { for (const c of $$('.stack td:not([data-l])')) c.dataset.l = c.closest('table').rows[0].cells[c.cellIndex]?.textContent || ''; }).observe(view, {childList: true, subtree: true});
addEventListener('hashchange', route); route();
}
