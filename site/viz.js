/* Step-by-step traces. Each entry returns frames: {rows:[{label,cells}], tree, note}. */
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const row = (label, arr, cls = {}, ptr = {}) => ({label, cells: arr.map((t, i) => ({t, c: cls[i] || '', p: ptr[i] || ''}))});
const marks = (...pairs) => { const o = {}; for (const [i, name] of pairs) o[i] = o[i] ? o[i] + ' ' + name : name; return o; };
const span = (a, b, c) => { const o = {}; for (let i = a; i < b; i++) o[i] = c; return o; };
const nums = (s, max = 14, min = 1) => {
  const a = s.split(/[\s,]+/).filter(Boolean).map(Number);
  if (a.some(x => !Number.isInteger(x) || Math.abs(x) > 9999)) throw Error('Use whole numbers separated by commas.');
  if (a.length < min || a.length > max) throw Error(`Use ${min} to ${max} numbers.`);
  return a;
};
const text = (s, max, min = 1) => { s = s.trim(); if (s.length < min || s.length > max) throw Error(`Use ${min} to ${max} letters.`); return s; };
const hash32 = (s, seed = 0) => {
  let h = 2166136261 ^ seed;
  for (const ch of s) h = Math.imul(h ^ ch.codePointAt(0), 16777619);
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); return (h ^ h >>> 16) >>> 0;
};
const maze = s => { let seed = Math.abs(nums(s, 1)[0]) + 1; const rnd = () => (seed = seed * 48271 % 2147483647) / 2147483647; rnd(); rnd(); const H = 6, W = 10;
  const g = Array.from({length: H}, (_, y) => Array.from({length: W}, (_, x) => rnd() < .27 && x + y > 0 && x + y < H + W - 2 ? '#' : '')); g[0][0] = 0; return g; };
const VIZ = {
prefix: {title: 'Range sums with running totals', inputs: [['Numbers', '3, 1, 4, 2, 5'], ['From position', '1'], ['To position', '3']], run(s, l, r) {
  const a = nums(s, 10); l = nums(l, 1)[0]; r = nums(r, 1)[0]; if (l < 0 || r < l || r >= a.length) throw Error(`Use positions from 0 to ${a.length - 1}, with "from" not after "to".`);
  const p = [0], fr = []; const add = (note, c = {}, k = {}, pt = {}) => fr.push({rows: [row('Numbers', a, c), row('Totals', a.map((_, i) => p[i] ?? '').concat(p[a.length] ?? ''), k, pt)], note});
  add('Start with 0: the total before reading anything.', {}, {0: 'on'});
  a.forEach((x, i) => { p.push(p[i] + x); add(`Add ${x} to the last total: ${p[i]} + ${x} = ${p[i + 1]}.`, {[i]: 'hot'}, {[i]: 'on', [i + 1]: 'hot'}); });
  add(`Question: what is the sum from position ${l} to ${r}?`, span(l, r + 1, 'hot')); add(`Take the total after position ${r}, which is ${p[r + 1]}. Take the total before position ${l}, which is ${p[l]}.`, span(l, r + 1, 'hot'), {[l]: 'on', [r + 1]: 'on'}, {[l]: 'before', [r + 1]: 'after'});
  add(`Subtract: ${p[r + 1]} − ${p[l]} = ${p[r + 1] - p[l]}. No loop was needed.`, span(l, r + 1, 'good'), {[l]: 'on', [r + 1]: 'on'}, {[l]: 'before', [r + 1]: 'after'}); return fr;
}},
doubling: {title: 'An array that doubles when it is full', inputs: [['How many items to add (1 to 16)', '9']], run(s) {
  const n = nums(s, 1)[0]; if (n < 1 || n > 16) throw Error('Use 1 to 16 items.'); let cap = 1, size = 0, moved = 0; const fr = [];
  const add = (note, c = {}) => fr.push({rows: [row('Memory', Array.from({length: cap}, (_, i) => i < size ? i + 1 : ' '), {...span(0, size, 'on'), ...c}), row('Items', [size]), row('Copies', [moved])], note});
  add('The array has room for 1 item.');
  for (let i = 1; i <= n; i++) { if (size === cap) { cap *= 2; moved += size; add(`Full. Get a block of size ${cap} and copy ${size} item(s).`, span(0, size, 'hot')); } size++; add(`Put item ${i} in a free slot. No copying.`, {[size - 1]: 'good'}); }
  add(`Total: ${n} items and ${moved} copies. That is less than 2 copies for each item, so adding is O(1) on average.`); return fr;
}},
twosum: {title: 'Two Sum: have I seen the partner?', inputs: [['Numbers', '2, 11, 5, 8, 7, 1'], ['Target', '9']], run(s, t) {
  const a = nums(s, 12); t = nums(t, 1)[0]; const m = new Map(), fr = []; const add = (note, c = {}, hit) => fr.push({rows: [row('Numbers', a, c), row('Seen', m.size ? [...m.keys()] : ['empty'], m.size ? (m.has(hit) ? {[[...m.keys()].indexOf(hit)]: 'good'} : {}) : {0: 'dim'})], note});
  add(`Find two numbers that add up to ${t}. The map of seen numbers is empty.`);
  for (let i = 0; i < a.length; i++) { const w = t - a[i]; if (m.has(w)) { add(`${a[i]} needs ${w}. We have seen ${w} at position ${m.get(w)}. Answer: positions ${m.get(w)} and ${i}.`, {[i]: 'good', [m.get(w)]: 'good'}, w); return fr; } add(`${a[i]} needs ${w}. Not seen yet.`, {[i]: 'hot'}); m.set(a[i], i); add(`Remember ${a[i]} and move on.`, {[i]: 'on'}); }
  add('Every number was checked. No pair exists.'); return fr;
}},
pairsum: {title: 'Two pointers on sorted numbers', inputs: [['Numbers (they will be sorted)', '1, 3, 4, 6, 8, 11, 15'], ['Target', '14']], run(s, t) {
  const a = nums(s, 12, 2).sort((x, y) => x - y); t = nums(t, 1)[0]; let l = 0, r = a.length - 1; const fr = [];
  const add = (note, k) => fr.push({rows: [row('Numbers', a, Object.assign(span(0, l, 'dim'), span(r + 1, a.length, 'dim'), l < a.length ? {[l]: k, [r]: k} : {}), l < r ? marks([l, 'left'], [r, 'right']) : {})], note});
  add(`Start at both ends. We want a sum of ${t}.`, 'on');
  while (l < r) { const x = a[l] + a[r]; if (x === t) { add(`${a[l]} + ${a[r]} = ${t}. Found the pair.`, 'good'); return fr; } if (x < t) { l++; add(`${a[l - 1]} + ${a[r]} = ${x} is too small. ${a[l - 1]} already had the largest partner, so drop it.`, l < r ? 'on' : ''); } else { r--; add(`${a[l]} + ${a[r + 1]} = ${x} is too large. ${a[r + 1]} already had the smallest partner, so drop it.`, l < r ? 'on' : ''); } }
  add('The pointers met. No pair exists.', ''); return fr;
}},
lru: {title: 'LRU cache: the oldest leaves first', inputs: [['Use these keys in order', 'A, B, C, A, D, B'], ['Room for', '3']], run(s, c) {
  const a = s.split(/[\s,]+/).filter(Boolean); c = nums(c, 1)[0]; if (!a.length || a.length > 14 || a.some(x => x.length > 5)) throw Error('Use 1 to 14 short keys.'); if (c < 1 || c > 8) throw Error('Use room for 1 to 8 keys.');
  let q = []; const fr = []; const add = (note, i, k = {}) => fr.push({rows: [row('Requests', a, i < 0 ? {} : {...span(0, i, 'dim'), [i]: 'hot'}), row('Cache', q.length ? q.slice() : ['empty'], q.length ? k : {0: 'dim'}, q.length > 1 ? marks([0, 'oldest'], [q.length - 1, 'newest']) : {})], note});
  add(`The cache is empty. It has room for ${c}.`, -1);
  a.forEach((x, i) => { const at = q.indexOf(x); if (at >= 0) { q.splice(at, 1); q.push(x); add(`${x} is in the cache: a hit. Move it to the newest end.`, i, {[q.length - 1]: 'good'}); return; }
    if (q.length === c) { add(`${x} is missing and the cache is full. ${q[0]} was used longest ago.`, i, {0: 'wall'}); const o = q.shift(); add(`Remove ${o}.`, i); } q.push(x); add(`Add ${x} at the newest end.`, i, {[q.length - 1]: 'on'}); }); return fr;
}},
cycle: {title: 'Slow and fast pointers find a loop', inputs: [['Number of nodes (2 to 12)', '8'], ['Last node points back to', '3']], run(n, c) {
  n = nums(n, 1)[0]; c = nums(c, 1)[0]; if (n < 2 || n > 12 || c < 0 || c >= n) throw Error('Use 2 to 12 nodes, and point back to a node that exists.'); const nx = i => i + 1 < n ? i + 1 : c, v = [...Array(n).keys()], fr = []; let s = 0, f = 0;
  const add = (note, k = {}, b = 'fast') => fr.push({rows: [row('Nodes', [...v, `back to ${c}`], {[n]: 'gap', ...k}, marks([s, 'slow'], [f, b]))], note});
  add('Both start at node 0. Slow moves 1 step, fast moves 2.');
  do { s = nx(s); f = nx(nx(f)); add(s === f ? `They meet at node ${s}. So there is a loop.` : `Slow is at ${s}, fast is at ${f}.`, {[s]: 'on', [f]: s === f ? 'good' : 'hot'}); } while (s !== f);
  s = 0; add('Put slow back at the start. Now both move 1 step.', {[f]: 'hot', 0: 'on'}, 'other'); while (s !== f) { s = nx(s); f = nx(f); if (s !== f) add(`One step each: ${s} and ${f}.`, {[s]: 'on', [f]: 'hot'}, 'other'); } add(`They meet at node ${s}. This is where the loop starts.`, {[s]: 'good'}, 'other'); return fr;
}},
merge: {title: 'Merge sort: join sorted parts', inputs: [['Numbers (up to 8)', '5, 2, 8, 1, 9, 3, 7, 4']], run(s) {
  let a = nums(s, 8); const fr = [], n = a.length; const E = x => x.length ? x.slice() : ['-'];
  const add = (note, lo, hi, L = [], R = [], M = [], pick) => fr.push({rows: [row('List', a.slice(), Object.assign(span(0, n, 'dim'), span(lo, hi, 'on'))), row('Left', E(L), L.length ? (pick === 0 ? {0: 'hot'} : {}) : {0: 'dim'}), row('Right', E(R), R.length ? (pick === 1 ? {0: 'hot'} : {}) : {0: 'dim'}), row('Merged', E(M), M.length ? span(0, M.length, 'good') : {0: 'dim'})], note});
  add('Every single item is already a sorted part of size 1.', 0, n);
  for (let w = 1; w < n; w *= 2) for (let lo = 0; lo + w < n; lo += 2 * w) { const hi = Math.min(n, lo + 2 * w); let L = a.slice(lo, lo + w), R = a.slice(lo + w, hi); const M = []; add(`Take two sorted parts: ${L.join(' ')} and ${R.join(' ')}.`, lo, hi, L, R, M);
      while (L.length && R.length) { const eq = L[0] === R[0], left = L[0] <= R[0], x = (left ? L : R).shift(); M.push(x); add(`Compare the two front items. ${x} is ${eq ? 'equal, so take the left one' : 'smaller'}: move it.`, lo, hi, L, R, M); }
      M.push(...L, ...R); a = [...a.slice(0, lo), ...M, ...a.slice(hi)]; add(`One part is empty, so copy the rest. This part is sorted: ${M.join(' ')}.`, lo, hi, [], [], M); }
  fr.push({rows: [row('List', a, span(0, n, 'good'))], note: 'The whole list is sorted. The part size doubled each round, so there were about log n rounds.'}); return fr;
}},
inorder: {title: 'Inorder walk: left, node, right', inputs: [['Keys', '8, 3, 10, 1, 6, 14']], run(s) {
  const t = {}, out = [], seen = {}, fr = []; for (const k of nums(s, 12)) { let i = 0; while (t[i] !== undefined && t[i] !== k) i = 2 * i + (k < t[i] ? 1 : 2); if (i > 30) throw Error('This tree is too deep to draw. Mix large and small keys.'); t[i] = k; }
  const add = (note, i) => fr.push({tree: Object.entries(t).map(([j, v]) => ({i: +j, v, c: +j === i ? 'hot' : seen[j] || ''})), rows: [row('Output', out.length ? out.slice() : ['-'], out.length ? span(0, out.length, 'good') : {0: 'dim'})], note});
  add('The walk starts at the top. Blue nodes are waiting, green nodes are finished.', -1);
  const go = i => { if (t[i] === undefined) return; seen[i] = 'on'; add(t[2 * i + 1] !== undefined ? `At ${t[i]}: first finish everything on its left.` : `At ${t[i]}: nothing on its left.`, i); go(2 * i + 1); out.push(t[i]); seen[i] = 'good'; add(`Output ${t[i]}. Then go to its right side.`, i); go(2 * i + 2); };
  go(0); add('Done. The output is in sorted order.', -1); return fr;
}},
segtree: {title: 'Segment tree: answer a range with few blocks', inputs: [['Numbers (up to 8)', '5, 3, 7, 1, 4, 2, 6, 8'], ['From position', '1'], ['To position', '6']], run(s, l, r) {
  const a = nums(s, 8); l = nums(l, 1)[0]; r = nums(r, 1)[0]; if (l < 0 || r < l || r >= a.length) throw Error(`Use positions from 0 to ${a.length - 1}, with "from" not after "to".`);
  let z = 1; while (z < a.length) z *= 2; const t = Array(2 * z - 1).fill(0), c = {}, fr = []; a.forEach((x, i) => t[z - 1 + i] = x); for (let i = z - 2; i >= 0; i--) t[i] = t[2 * i + 1] + t[2 * i + 2]; let sum = 0, used = 0;
  const add = (note, i) => fr.push({tree: t.map((v, j) => ({i: j, v, c: j === i ? 'hot' : c[j] || ''})), rows: [row('Numbers', a, span(l, r + 1, 'on')), row('Sum so far', [sum])], note});
  add(`Each node stores the sum of the two below it. Question: the sum from position ${l} to ${r}.`, -1);
  const go = (i, lo, hi) => { const nm = `Node ${t[i]} covers positions ${lo} to ${hi}.`; if (hi < l || lo > r) { c[i] = 'dim'; add(`${nm} It is outside the question. Skip it.`, -1); return; } if (l <= lo && hi <= r) { sum += t[i]; used++; c[i] = 'good'; add(`${nm} It is fully inside. Use it and do not go deeper.`, -1); return; } add(`${nm} Only a part is inside. Ask both children.`, i); c[i] = 'on'; const m = (lo + hi) >> 1; go(2 * i + 1, lo, m); go(2 * i + 2, m + 1, hi); };
  go(0, 0, z - 1); add(`Answer: ${sum}, made from ${used} block(s) for ${r - l + 1} number(s).`, -1); return fr;
}},
btree: {title: 'B-tree: nodes split when they are full', inputs: [['Keys', '10, 20, 30, 40, 50, 60, 25, 35, 70, 80']], run(s) {
  const a = nums(s, 14); let root = {k: [], c: []}; const fr = []; const add = (note, hot, cls) => { const rows = []; let lv = [root]; while (lv.length) { rows.push(row(rows.length ? 'Level ' + (rows.length + 1) : 'Root', lv.map(n => n.k.join(' | ') || 'empty'), Object.fromEntries(lv.map((n, i) => [i, n === hot ? cls : ''])))); lv = lv.flatMap(n => n.c); } fr.push({rows, note}); };
  add('Each box is one node, which is one disk read. In this small example a node holds at most 3 keys.', root, 'dim');
  for (const x of a) { const path = []; let n = root, dup = false; for (;;) { if (n.k.includes(x)) { dup = true; break; } if (!n.c.length) break; path.push(n); n = n.c[n.k.filter(v => v < x).length]; } if (dup) { add(`${x} is already in the tree.`, n, 'on'); continue; }
    n.k.push(x); n.k.sort((p, q) => p - q); add(`Walk down to the right leaf and add ${x}.` + (n.k.length > 3 ? ' Now it has 4 keys: too full.' : ' It fits.'), n, n.k.length > 3 ? 'hot' : 'good');
    while (n.k.length > 3) { const up = n.k[2], R = {k: n.k.slice(3), c: n.c.slice(3)}; n.k = n.k.slice(0, 2); n.c = n.c.slice(0, 3); let p = path.pop(), grew = false; if (!p) { p = root = {k: [], c: [n]}; grew = true; } p.c.splice(p.c.indexOf(n) + 1, 0, R); p.k.push(up); p.k.sort((u, v) => u - v); add(`Split the full node in two. The key ${up} moves up.` + (grew ? ' The tree grows at the top, so all leaves stay at the same depth.' : p.k.length > 3 ? ' Now the parent is too full.' : ''), p, p.k.length > 3 ? 'hot' : 'on'); n = p; } }
  return fr;
}},
dfs: {title: 'DFS follows one path to its end', inputs: [['Maze number', '3']], run(s) {
  const g = maze(s), H = g.length, W = g[0].length, fr = [], path = []; let n = 0; const add = note => fr.push({rows: g.map((r, y) => row('', r.map((v, x) => v === '#' ? ' ' : v === '' ? (y === H - 1 && x === W - 1 ? 'goal' : '·') : v), Object.fromEntries(r.map((v, x) => { const k = path.findIndex(p => p[0] === y && p[1] === x); return [x, v === '#' ? 'wall' : k < 0 ? (v === '' ? '' : 'dim') : k === path.length - 1 ? 'hot' : 'on']; })))), note});
  path.push([0, 0]); add('Start at the top left. Numbers show the order of visits. Blue is the current path.');
  while (path.length) { const [y, x] = path.at(-1), k = [[y, x + 1], [y + 1, x], [y, x - 1], [y - 1, x]].find(([Y, X]) => g[Y]?.[X] === ''); if (!k) { path.pop(); if (path.length) add('Dead end. Go back one step.'); continue; } g[k[0]][k[1]] = ++n; path.push(k); if (k[0] === H - 1 && k[1] === W - 1) { add(`Goal reached with a path of ${path.length - 1} steps. DFS finds a path, but maybe not the shortest. Compare it with BFS on the same maze.`); return fr; } add('There is a free neighbour. Go there.'); }
  fr.push({...fr.at(-1), note: 'We came back to the start and nothing is left. The goal cannot be reached.'}); return fr;
}},
memo: {title: 'Why saving answers helps', inputs: [['Stairs (2 to 5)', '5'], ['Save answers? (yes or no)', 'no']], run(n, sv) {
  n = nums(n, 1)[0]; if (n < 2 || n > 5) throw Error('Use 2 to 5 stairs.'); sv = sv.trim().toLowerCase(); if (!['yes', 'no'].includes(sv)) throw Error('Type yes or no.'); sv = sv === 'yes'; const t = {}, memo = {}, fr = []; let calls = 0;
  const add = (note, i) => fr.push({tree: Object.entries(t).map(([j, x]) => ({i: +j, v: x.v, c: +j === i ? 'hot' : x.c})), rows: [...(sv ? [row('Saved', Object.keys(memo).length ? Object.entries(memo).map(([k, v]) => `w${k} = ${v}`) : ['nothing'], Object.keys(memo).length ? {} : {0: 'dim'})] : []), row('Calls', [calls])], note});
  const go = (k, i) => { calls++; t[i] = {v: 'w' + k, c: 'on'}; if (sv && k in memo) { t[i] = {v: memo[k], c: 'good'}; add(`w${k} is already saved: ${memo[k]}. No more work here.`, -1); return memo[k]; } if (k < 2) { t[i] = {v: 1, c: 'good'}; add(`w${k} is a base case: 1 way.`, -1); return 1; } add(`w${k} = w${k - 1} + w${k - 2}. Ask for both.`, i); const r = go(k - 1, 2 * i + 1) + go(k - 2, 2 * i + 2); if (sv) memo[k] = r; t[i] = {v: r, c: 'good'}; add(`Both answers are known: w${k} = ${r}.` + (sv ? ' Save it.' : ''), -1); return r; };
  const r = go(n, 0); add(`Answer: ${r} ways, with ${calls} calls. ` + (sv ? 'Each question was solved only once.' : 'The same questions were solved many times. Now type yes and compare.'), -1); return fr;
}},
growth: {title: 'How long does each cost take?', inputs: [], run() {
  const f = [['O(log n)', n => Math.log2(n)], ['O(n)', n => n], ['O(n log n)', n => n * Math.log2(n)], ['O(n²)', n => n * n], ['O(2ⁿ)', n => 2 ** n]];
  const time = s => s < 1e-3 ? 'under 1 ms' : s < 1 ? Math.round(s * 1e3) + ' ms' : s < 90 ? s.toFixed(1) + ' s' : s < 5400 ? Math.round(s / 60) + ' min' : s < 172800 ? Math.round(s / 3600) + ' hours' : s < 3.2e7 ? Math.round(s / 86400) + ' days' : s < 4e17 ? Math.round(s / 3.156e7).toLocaleString('en') + ' years' : 'longer than the age of the universe';
  return [10, 30, 100, 1e4, 1e6, 1e8].map(n => ({rows: f.map(([l, g]) => { const s = g(n) / 1e8; return row(l, [time(s)], {0: s < 1 ? 'good' : s < 60 ? 'hot' : 'wall'}); }),
    note: `n = ${n.toLocaleString('en')}, at 100 million simple steps per second. ${n === 10 ? 'With tiny input, everything is fast.' : n === 30 ? 'The exponential cost is already the slowest by far.' : n === 100 ? 'O(2ⁿ) is now impossible.' : n === 1e4 ? 'O(n²) takes about a second.' : n === 1e6 ? 'O(n²) takes hours. O(n log n) is still quick.' : 'Only O(n log n) and better are practical.'}`}));
}},
kadane: {title: 'Maximum subarray', inputs: [['Numbers', '-2, 1, -3, 4, -1, 2, 1, -5, 4']], run(s) {
  const a = nums(s); let here = a[0], best = a[0], st = 0, bs = 0, be = 1; const fr = [];
  const add = (i, note) => fr.push({rows: [row('Numbers', a, {...span(st, i + 1, 'on')}, {[i]: 'i'}), row('Best run', a, Object.assign(span(0, a.length, 'dim'), span(bs, be, 'good'))), row('Values', [`best_here = ${here}`, `best = ${best}`])], note});
  add(0, `Start: the best run that ends here is ${a[0]}.`);
  for (let i = 1; i < a.length; i++) {
    const old = here, x = a[i]; let n;
    if (old < 0) { here = x; st = i; n = `The run before had sum ${old}. That only hurts, so start again at ${x}.`; }
    else { here = old + x; n = `The run before had sum ${old}. Extend it: ${old} + ${x} = ${here}.`; }
    if (here > best) { best = here; bs = st; be = i + 1; n += ` This is a new best.`; }
    add(i, n);
  }
  fr.push({...fr.at(-1), note: `Answer: ${best}, from positions ${bs} to ${be - 1}.`}); return fr;
}},
hash: {title: 'Hash table with chaining', inputs: [['Keys', '15, 8, 22, 3, 29, 10'], ['Buckets', '7']], run(s, m) {
  const a = nums(s); m = nums(m, 1)[0]; if (m < 1 || m > 10) throw Error('Use 1 to 10 buckets.');
  const b = Array.from({length: m}, () => []), fr = [{rows: b.map((_, i) => row('Bucket ' + i, ['empty'], {0: 'dim'})), note: 'The table starts empty. A key goes to bucket: key % ' + m + '.'}];
  a.forEach((k, n) => { const h = ((k % m) + m) % m, dup = b[h].includes(k), hit = b[h].length; if (!dup) b[h].push(k);
    fr.push({rows: b.map((c, i) => row('Bucket ' + i, c.length ? c : ['empty'], c.length ? (i === h ? {[c.indexOf(k)]: hit && !dup ? 'hot' : 'on'} : {}) : {0: 'dim'})), note: `${k} % ${m} = ${h}. ` + (dup ? 'The key is already there.' : hit ? `Collision: bucket ${h} already has ${hit} key(s), so the list grows.` : `Bucket ${h} was empty.`) + ` Load factor: ${(b.flat().length / m).toFixed(2)}.`}); });
  return fr;
}},
window: {title: 'Longest part without repeats', inputs: [['Text', 'abcabcbb']], run(s) {
  const a = [...text(s, 16)], seen = {}, fr = []; let l = 0, best = 0, at = 0;
  a.forEach((ch, r) => { let n;
    if (seen[ch] !== undefined && seen[ch] >= l) { l = seen[ch] + 1; n = `"${ch}" is already in the window at position ${seen[ch]}. Move left to ${l}.`; } else n = `"${ch}" is new in this window. Grow.`;
    seen[ch] = r; if (r - l + 1 > best) { best = r - l + 1; at = l; n += ` New best: ${best}.`; }
    fr.push({rows: [row('Text', a, span(l, r + 1, 'on'), marks([l, 'left'], [r, 'right'])), row('Best', a.slice(at, at + best), span(0, best, 'good'))], note: n}); });
  fr.push({...fr.at(-1), note: `Answer: ${best}. Both pointers only moved forward, so the cost is O(n).`}); return fr;
}},
reverse: {title: 'Reverse a linked list', inputs: [['Values', '1, 2, 3, 4, 5']], run(s) {
  const a = nums(s, 8), fr = [], join = (x, e) => [...x.flatMap(v => [v, '→']), e];
  for (let i = 0; i <= a.length; i++) { const d = a.slice(0, i).reverse(), t = a.slice(i);
    fr.push({rows: [row('Reversed', join(d, 'None'), {0: i ? 'good' : 'dim'}, {0: 'prev'}), row('Still to do', join(t, 'None'), {0: t.length ? 'on' : 'dim'}, {0: 'head'})],
      note: i === 0 ? 'prev is None. head is the first node.' : i < a.length ? `Save the next node (${a[i]}). Point ${a[i - 1]} back to ${i > 1 ? a[i - 2] : 'None'}. Then move both pointers.` : `head is None, so stop. prev is the new head.`}); }
  return fr;
}},
monostack: {title: 'Days until warmer', inputs: [['Temperatures', '73, 74, 75, 71, 69, 72, 76, 73']], run(s) {
  const a = nums(s), w = a.map(() => 0), st = [], fr = [];
  const add = (i, note, hot) => { const c = {}; st.forEach(j => c[j] = 'on'); if (hot !== undefined) c[hot] = 'good'; if (i < a.length) c[i] = 'hot'; fr.push({rows: [row('Temperature', a, c, {[i]: 'today'}), row('Wait', w), row('Stack', st.length ? st.map(j => `day ${j}: ${a[j]}`) : ['empty'], st.length ? {} : {0: 'dim'})], note}); };
  a.forEach((t, i) => { while (st.length && a[st.at(-1)] < t) { const j = st.pop(); w[j] = i - j; add(i, `${t} is warmer than ${a[j]}. Day ${j} has its answer: wait ${i - j}.`, j); } st.push(i); add(i, `Day ${i} (${t}) now waits for a warmer day.`); });
  fr.push({...fr.at(-1), note: 'Days left in the stack never get warmer, so they keep 0. Each day was pushed once and popped at most once.'}); return fr;
}},
bsearch: {title: 'First item that is at least x', inputs: [['Numbers (they will be sorted)', '2, 3, 5, 5, 8, 11, 14, 17, 20'], ['x', '5']], run(s, x) {
  const a = nums(s).sort((p, q) => p - q); x = nums(x, 1)[0]; let lo = 0, hi = a.length; const cells = [...a, 'end'], fr = [];
  const c = () => Object.assign(span(0, lo, 'dim'), span(hi, cells.length, 'good'));
  while (lo < hi) { const m = lo + hi >> 1, k = c(); k[m] = 'hot'; const ok = a[m] >= x;
    fr.push({rows: [row('Numbers', cells, k, marks([lo, 'lo'], [m, 'mid'], [hi, 'hi']))], note: `Is ${a[m]} >= ${x}? ` + (ok ? `Yes. mid may be the answer, so hi = ${m}.` : `No. Drop mid and everything before it: lo = ${m + 1}.`)});
    ok ? hi = m : lo = m + 1; }
  fr.push({rows: [row('Numbers', cells, c(), marks([lo, 'lo'], [hi, 'hi']))], note: lo < a.length ? `lo and hi meet at position ${lo}. The first item that is at least ${x} is ${a[lo]}.` : `lo and hi meet at the end: no item is at least ${x}.`}); return fr;
}},
partition: {title: 'Three-way partition, the heart of quicksort', inputs: [['Numbers (the first is the pivot)', '5, 8, 2, 5, 9, 1, 5, 7, 3']], run(s) {
  const a = nums(s), p = a[0], fr = []; let lo = 0, i = 0, hi = a.length - 1;
  const add = note => fr.push({rows: [row('Numbers', a.slice(), Object.assign(span(0, lo, 'on'), span(lo, i, 'hot'), span(hi + 1, a.length, 'good')), marks([lo, 'lo'], [i, 'i'], [hi, 'hi']))], note});
  add(`The pivot is ${p}. Blue will be smaller, yellow equal, green larger. Grey is unknown.`);
  while (i <= hi) { const x = a[i];
    if (x < p) { [a[lo], a[i]] = [a[i], a[lo]]; lo++; i++; add(`${x} is smaller than ${p}. Swap it into the blue area.`); }
    else if (x > p) { [a[hi], a[i]] = [a[i], a[hi]]; hi--; add(`${x} is larger than ${p}. Swap it to the end. Do not move i: the new item is unknown.`); }
    else { i++; add(`${x} equals the pivot. Leave it in the middle.`); } }
  add(`Done in one pass. The yellow items are in their final place. Quicksort continues on both sides, quickselect on only one.`); return fr;
}},
subsets: {title: 'All subsets with backtracking', inputs: [['Items (up to 4)', '1, 2, 3']], run(s) {
  const a = nums(s, 4), path = [], out = [], fr = []; const show = x => '{' + x.join(',') + '}';
  const add = (note, c) => fr.push({rows: [row('Items', a, Object.fromEntries(path.map(i => [i, 'on']))), row('Path', path.length ? path.map(i => a[i]) : ['empty'], path.length ? span(0, path.length, 'on') : {0: 'dim'}), row('Saved', out.length ? out.slice() : ['none'], c ? {[out.length - 1]: 'good'} : {})], note});
  const go = st => { out.push(show(path.map(i => a[i]))); add(`Save a copy of the path: ${out.at(-1)}.`, 1); for (let i = st; i < a.length; i++) { path.push(i); add(`Choose ${a[i]}.`); go(i + 1); path.pop(); add(`Undo ${a[i]}, then try the next choice.`); } };
  go(0); add(`Finished: ${out.length} subsets, which is 2 to the power ${a.length}.`); return fr;
}},
bst: {title: 'Insert into a binary search tree', inputs: [['Keys', '8, 3, 10, 1, 6, 14, 4']], run(s) {
  const a = nums(s, 12), t = {}, fr = []; const add = (note, c = {}) => fr.push({tree: Object.entries(t).map(([i, v]) => ({i: +i, v, c: c[i] || ''})), note});
  for (const k of a) { let i = 0, n = 0; while (t[i] !== undefined && t[i] !== k) { add(`Insert ${k}: it is ${k < t[i] ? 'smaller' : 'larger'} than ${t[i]}, so go ${k < t[i] ? 'left' : 'right'}.`, {[i]: 'hot'}); i = 2 * i + (k < t[i] ? 1 : 2); n++; }
    if (t[i] === k) { add(`${k} is already in the tree.`, {[i]: 'on'}); continue; }
    if (i > 30) { add(`${k} would be deeper than this picture can show. This is what sorted input does to a plain BST: it becomes a line.`); break; }
    t[i] = k; add(`Free place found after ${n} comparison${n === 1 ? '' : 's'}. ${k} goes here.`, {[i]: 'good'}); }
  return fr;
}},
heap: {title: 'Min-heap: push all, then pop once', inputs: [['Numbers', '7, 4, 9, 2, 6, 1']], run(s) {
  const a = nums(s), h = [], fr = []; const add = (note, c = {}) => fr.push({tree: h.map((v, i) => ({i, v, c: c[i] || ''})), rows: [row('Array', h.length ? h.slice() : ['empty'], c)], note});
  for (const x of a) { h.push(x); let i = h.length - 1; add(`Push ${x} at the end, position ${i}.`, {[i]: 'on'});
    while (i && h[i] < h[(i - 1) >> 1]) { const p = (i - 1) >> 1; [h[i], h[p]] = [h[p], h[i]]; add(`${h[p]} is smaller than its parent ${h[i]}. Swap up.`, {[p]: 'on', [i]: 'hot'}); i = p; } }
  const top = h[0], last = h.pop(); if (h.length) { h[0] = last; add(`Pop: take out ${top}. Move the last item, ${last}, to the top.`, {0: 'on'}); let i = 0;
    for (;;) { let c = 2 * i + 1; if (c + 1 < h.length && h[c + 1] < h[c]) c++; if (c >= h.length || h[i] <= h[c]) break; [h[i], h[c]] = [h[c], h[i]]; add(`${h[c]} is larger than its smaller child ${h[i]}. Swap down.`, {[c]: 'on', [i]: 'hot'}); i = c; } }
  add(`Popped ${top}. ` + (h.length ? `The new smallest item, ${h[0]}, is on top.` : 'The heap is empty.'), {0: 'good'}); return fr;
}},
trie: {title: 'Build a trie, then search a prefix', inputs: [['Words', 'car card care cat dog'], ['Prefix', 'car']], run(s, q) {
  const ws = s.toLowerCase().split(/[\s,]+/).filter(Boolean); if (!ws.length || ws.length > 8 || ws.some(w => w.length > 6)) throw Error('Use 1 to 8 words with up to 6 letters.');
  q = text(q.toLowerCase(), 6); const nodes = new Set(), ends = new Set(), fr = []; const deep = Math.max(...ws.map(w => w.length));
  const add = (note, on) => fr.push({rows: Array.from({length: deep}, (_, d) => { const l = [...nodes].filter(x => x.length === d + 1).sort(); return row('Depth ' + (d + 1), l.length ? l : ['-'], l.length ? Object.fromEntries(l.map((x, i) => [i, on && on.startsWith(x) ? 'hot' : ends.has(x) ? 'good' : ''])) : {0: 'dim'}); }), note});
  for (const w of ws) { let made = 0; for (let i = 1; i <= w.length; i++) if (!nodes.has(w.slice(0, i))) { nodes.add(w.slice(0, i)); made++; } ends.add(w); add(`Insert "${w}": ${made} new node(s), ${w.length - made} shared. Its last node is marked as a word.`, w); }
  add('Each cell is one node, shown with its full prefix. Green nodes end a word.');
  for (let i = 1; i <= q.length; i++) { const p = q.slice(0, i); if (!nodes.has(p)) { add(`Search "${q}": no node for "${p}". Stop early: nothing starts with it.`, q.slice(0, i - 1)); return fr; } add(`Search "${q}": follow "${p.at(-1)}" to node "${p}".`, p); }
  add(`Words that start with "${q}": ${[...ends].filter(w => w.startsWith(q)).join(', ')}. This took ${q.length} steps.`, q); return fr;
}},
bfs: {title: 'BFS spreads one step at a time', inputs: [['Maze number', '3']], run(s) {
  const g = maze(s), H = g.length, W = g[0].length, fr = []; let q = [[0, 0]], d = 0;
  const add = note => fr.push({rows: g.map((r, y) => row('', r.map((v, x) => v === '#' ? ' ' : v === '' ? (y === H - 1 && x === W - 1 ? 'goal' : '·') : v), Object.fromEntries(r.map((v, x) => [x, v === '#' ? 'wall' : v === '' ? '' : v === d ? 'hot' : 'on'])))), note});
  add('Start at the top left. Black cells are walls. Numbers show the distance.');
  while (q.length) { const n = []; for (const [y, x] of q) for (const [Y, X] of [[y + 1, x], [y - 1, x], [y, x + 1], [y, x - 1]]) if (g[Y]?.[X] === '') { g[Y][X] = d + 1; n.push([Y, X]); } if (!n.length) break; d++; q = n; const goal = g[H - 1][W - 1]; add(goal === d ? `The goal is reached at distance ${d}. The first arrival is the shortest path.` : `${n.length} new cell(s) at distance ${d}. These yellow cells are now the queue.`); if (goal === d) return fr; }
  fr.push({...fr.at(-1), note: 'The queue is empty and the goal was not reached. No path exists. Try another maze number.'}); return fr;
}},
topo: {title: 'Kahn\'s algorithm', inputs: [['Rules (A>B means A before B)', 'A>C, B>C, C>D, B>E, D>F, E>F']], run(s) {
  const es = s.split(',').map(x => x.trim()).filter(Boolean).map(x => { const m = x.match(/^(\w+)\s*>\s*(\w+)$/); if (!m) throw Error('Write rules like A>B, B>C.'); return [m[1], m[2]]; });
  const v = [...new Set(es.flat())].sort(); if (!v.length || v.length > 10) throw Error('Use 1 to 10 tasks.'); const w = Object.fromEntries(v.map(x => [x, 0])); es.forEach(e => w[e[1]]++);
  const q = v.filter(x => !w[x]), out = [], fr = []; const add = (note, now) => fr.push({rows: [row('Task', v, Object.fromEntries(v.map((x, i) => [i, x === now ? 'hot' : out.includes(x) ? 'good' : q.includes(x) ? 'on' : '']))), row('Waits for', v.map(x => w[x])), row('Queue', q.length ? q.slice() : ['empty'], q.length ? {} : {0: 'dim'}), row('Order', out.length ? out.slice() : ['-'], span(0, out.length, 'good'))], note});
  add('Count what each task waits for. Tasks with 0 are ready (blue).');
  while (q.length) { const x = q.shift(); out.push(x); const free = []; for (const [a, b] of es) if (a === x && !--w[b]) { q.push(b); free.push(b); } add(`Run ${x}. ` + (free.length ? `Now ready: ${free.join(', ')}.` : 'It makes no new task ready.'), x); }
  add(out.length < v.length ? `Only ${out.length} of ${v.length} tasks ran. The rules contain a cycle.` : `Valid order: ${out.join(', ')}.`); return fr;
}},
dijkstra: {title: 'Dijkstra from the first node', inputs: [['Roads (A>B 4)', 'A>B 4, A>C 1, C>B 2, B>D 1, C>D 5, D>E 3']], run(s) {
  const es = s.split(',').map(x => x.trim()).filter(Boolean).map(x => { const m = x.match(/^(\w+)\s*>\s*(\w+)\s+(-?\d+)$/); if (!m) throw Error('Write roads like A>B 4, B>C 2.'); if (+m[3] < 0) throw Error('Dijkstra does not allow negative costs.'); return [m[1], m[2], +m[3]]; });
  const v = [...new Set(es.flatMap(e => e.slice(0, 2)))].sort(); if (!v.length || v.length > 10) throw Error('Use 1 to 10 nodes.'); const src = es[0][0], d = Object.fromEntries(v.map(x => [x, Infinity])), fin = new Set(), fr = []; d[src] = 0; let h = [[0, src]];
  const add = (note, now) => fr.push({rows: [row('Node', v, Object.fromEntries(v.map((x, i) => [i, x === now ? 'hot' : fin.has(x) ? 'good' : '']))), row('Cost', v.map(x => d[x] === Infinity ? '∞' : d[x])), row('Heap', h.length ? h.map(e => `${e[1]}: ${e[0]}`) : ['empty'], h.length ? {} : {0: 'dim'})], note});
  add(`Start at ${src} with cost 0. All others are unknown.`);
  while (h.length) { h.sort((a, b) => a[0] - b[0]); const [c, u] = h.shift(); if (c > d[u]) { add(`${u}: ${c} is an old entry, because ${d[u]} is already known. Skip it.`, u); continue; } fin.add(u); const ch = []; for (const [a, b, k] of es) if (a === u && c + k < d[b]) { d[b] = c + k; h.push([c + k, b]); ch.push(`${b} = ${c} + ${k} = ${c + k}`); } h.sort((a, b) => a[0] - b[0]); add(`Take ${u}. Its cost ${c} is final. ` + (ch.length ? 'Better route: ' + ch.join('; ') + '.' : 'No better routes from here.'), u); }
  add('The heap is empty. All costs are final. ∞ means it cannot be reached.'); return fr;
}},
dsu: {title: 'Union-find', inputs: [['Connections', '0-1, 2-3, 4-5, 1-3, 0-2, 5-6']], run(s) {
  const es = s.split(',').map(x => x.trim()).filter(Boolean).map(x => { const m = x.match(/^(\d)\s*-\s*(\d)$/); if (!m) throw Error('Write connections like 0-1, 2-3, using digits 0 to 9.'); return [+m[1], +m[2]]; }); if (!es.length) throw Error('Write at least one connection.');
  const n = Math.max(...es.flat()) + 1, p = [...Array(n).keys()], z = Array(n).fill(1), fr = []; let g = n; const find = x => { while (p[x] !== x) { p[x] = p[p[x]]; x = p[x]; } return x; }; const pal = ['', 'on', 'hot', 'good', 'wall'];
  const add = (note, a, b) => { const top = i => { while (p[i] !== i) i = p[i]; return i; }; fr.push({rows: [row('Item', [...p.keys()], Object.fromEntries([[a, 'hot'], [b, 'hot']].filter(e => e[0] !== undefined))), row('Parent', p.slice()), row('Group', p.map((_, i) => top(i)), Object.fromEntries(p.map((_, i) => [i, z[top(i)] > 1 ? pal[1 + top(i) % 4] : ''])))], note: note + ` Groups: ${g}.`}); };
  add('Every item starts alone and is its own parent.');
  for (const [a, b] of es) { let x = find(a), y = find(b); if (x === y) { add(`${a} and ${b} are already together (top ${x}). This connection would make a loop.`, a, b); continue; } if (z[x] < z[y]) [x, y] = [y, x]; p[y] = x; z[x] += z[y]; g--; add(`Join ${a} and ${b}: point top ${y} at top ${x}.`, a, b); } return fr;
}},
intervals: {title: 'Most meetings in one room', inputs: [['Meetings (start-end)', '1-4, 3-5, 0-6, 5-7, 6-10, 8-11']], run(s) {
  const ms = s.split(',').map(x => x.trim()).filter(Boolean).map(x => { const m = x.match(/^(\d+)\s*-\s*(\d+)$/); if (!m || +m[1] >= +m[2] || +m[2] > 20) throw Error('Write meetings like 1-4, 3-5. Times go up to 20.'); return [+m[1], +m[2]]; }).sort((a, b) => a[1] - b[1]); if (!ms.length || ms.length > 10) throw Error('Use 1 to 10 meetings.');
  const T = Math.max(...ms.map(m => m[1])), st = ms.map(() => ''), fr = []; let free = -1, c = 0; const add = note => fr.push({rows: [row('Hour', [...Array(T).keys()], span(0, T, 'gap')), ...ms.map((m, i) => row(`${m[0]} to ${m[1]}`, Array(T).fill(''), Object.assign(span(0, T, 'gap'), span(m[0], m[1], st[i] || 'cellx'))))], note});
  add('Sort the meetings by end time. Then look at each one once.');
  ms.forEach((m, i) => { if (m[0] >= free) { st[i] = 'good'; free = m[1]; c++; add(`${m[0]} to ${m[1]} starts when the room is free. Accept. The room is free again at ${free}.`); } else { st[i] = 'dim wall'; add(`${m[0]} to ${m[1]} starts before ${free}. Reject.`); } }); add(`Answer: ${c} meeting${c === 1 ? '' : 's'}.`); return fr;
}},
coins: {title: 'Coin change table', inputs: [['Coins', '1, 3, 4'], ['Amount', '10']], run(s, t) {
  const cs = nums(s, 5); t = nums(t, 1)[0]; if (cs.some(c => c < 1) || t < 0 || t > 20) throw Error('Coins must be 1 or more. Amount goes from 0 to 20.');
  const b = [0], from = [0], fr = [], A = [...Array(t + 1).keys()]; const add = (a, note, c = {}) => fr.push({rows: [row('Amount', A), row('Fewest', A.map(i => i in b ? (b[i] === Infinity ? '∞' : b[i]) : ''), {...c, [a]: 'hot'})], note});
  add(0, 'Amount 0 needs 0 coins. This is the base case.');
  for (let a = 1; a <= t; a++) { b[a] = Infinity; const c = {}, say = []; for (const k of cs) if (k <= a) { c[a - k] = 'on'; say.push(`coin ${k}: ${b[a - k] === Infinity ? '∞' : b[a - k]} + 1`); if (b[a - k] + 1 < b[a]) { b[a] = b[a - k] + 1; from[a] = k; } } add(a, `Amount ${a}. ` + (say.length ? `Last coin could be: ${say.join(', ')}. Best: ${b[a] === Infinity ? 'impossible' : b[a]}.` : 'Every coin is too large.'), c); }
  const u = []; for (let a = t; a > 0 && b[a] < Infinity; a -= from[a]) u.push(from[a]); add(t, b[t] === Infinity ? 'This amount cannot be made.' : `Answer: ${b[t]} coin(s)${u.length ? ' (' + u.join(' + ') + ')' : ''}. We found the coins by walking back.`); return fr;
}},
edit: {title: 'Edit distance table', inputs: [['From', 'horse'], ['To', 'ros']], run(a, b) {
  a = text(a, 8); b = text(b, 8); const d = [[...Array(b.length + 1).keys()]], fr = []; for (let i = 1; i <= a.length; i++) d.push([i]);
  const add = (note, Y, X, c) => fr.push({rows: [row('', ['', '', ...b], span(0, b.length + 2, 'gap')), ...d.map((r, y) => row('', [y ? a[y - 1] : '', ...Array.from({length: b.length + 1}, (_, x) => r[x] ?? '')], {0: 'gap', ...(c && y === c[0] ? {[c[1] + 1]: 'on'} : {}), ...(y === Y ? {[X + 1]: 'hot'} : {})}))], note});
  add('First row and column: changing to or from the empty word costs one step per letter.');
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) { if (a[i - 1] === b[j - 1]) { d[i][j] = d[i - 1][j - 1]; add(`"${a[i - 1]}" = "${b[j - 1]}". No cost: copy the diagonal value.`, i, j, [i - 1, j - 1]); } else { const o = [[d[i - 1][j - 1], i - 1, j - 1, 'replace'], [d[i - 1][j], i - 1, j, 'delete'], [d[i][j - 1], i, j - 1, 'insert']].sort((p, q) => p[0] - q[0])[0]; d[i][j] = o[0] + 1; add(`"${a[i - 1]}" and "${b[j - 1]}" differ. Cheapest: ${o[3]}, ${o[0]} + 1 = ${d[i][j]}.`, i, j, [o[1], o[2]]); } }
  add(`Answer: ${d[a.length][b.length]} edits to change "${a}" into "${b}".`, a.length, b.length); return fr;
}},
bits: {title: 'Remove the lowest 1 bit until nothing is left', inputs: [['Number (0 to 65535)', '88']], run(s) {
  let x = Number(s); if (!s.trim() || !Number.isInteger(x) || x < 0 || x > 65535) throw Error('Use a whole number from 0 to 65535.');
  const w = Math.max(8, x.toString(2).length), B = n => [...n.toString(2).padStart(w, '0')], ones = b => Object.fromEntries(b.map((c, i) => [i, c === '1' ? 'on' : ''])), fr = [{rows: [row('x', B(x), ones(B(x)))], note: `x = ${x}. Blue cells are 1 bits.`}]; let n = 0;
  while (x) { const y = x & (x - 1), low = x & -x, i = w - 1 - Math.log2(low); n++; fr.push({rows: [row('x', B(x), {...ones(B(x)), [i]: 'hot'}), row('x - 1', B(x - 1), ones(B(x - 1))), row('x & (x-1)', B(y), ones(B(y)))], note: `${x} & ${x - 1} = ${y}. The lowest 1 bit (value ${low}) is gone. Count so far: ${n}.`}); x = y; }
  fr.push({rows: [row('x', B(0))], note: `x is 0. The number had ${n} one bit(s), and the loop ran exactly ${n} time(s).`}); return fr;
}},
kmp: {title: 'KMP search', inputs: [['Text', 'ababcababd'], ['Pattern', 'ababd']], run(t, p) {
  t = text(t, 18); p = text(p, 8); const f = [0]; for (let i = 1, k = 0; i < p.length; i++) { while (k && p[i] !== p[k]) k = f[k - 1]; if (p[i] === p[k]) k++; f[i] = k; }
  const fr = [], found = []; let k = 0; const add = (i, k, note, bad) => { const o = i - k, c = {}; for (let j = 0; j < k; j++) c[o + j] = 'good'; c[i] = bad ? 'hot' : 'good'; const pc = {}; for (let j = 0; j < o; j++) pc[j] = 'gap'; for (let j = 0; j < k; j++) pc[o + j] = 'good'; if (k < p.length) pc[i] = bad ? 'hot' : 'good'; fr.push({rows: [row('Text', [...t], c, {[i]: 'i'}), row('Pattern', [...Array(o).fill(''), ...p], pc), row('Table', [...Array(o).fill(''), ...f], span(0, o, 'gap'))], note}); };
  for (let i = 0; i < t.length; i++) { while (k && t[i] !== p[k]) { add(i, k, `"${t[i]}" does not match "${p[k]}". The table says ${f[k - 1]} letter(s) still match, so move the pattern. The text pointer stays.`, 1); k = f[k - 1]; }
    if (t[i] === p[k]) { add(i, k, `"${t[i]}" matches. ${k + 1} of ${p.length} letters.`); k++; } else add(i, 0, `"${t[i]}" does not match the first letter. Move on.`, 1);
    if (k === p.length) { found.push(i - k + 1); fr.at(-1).note += ` Full match at position ${i - k + 1}.`; k = f[k - 1]; } }
  fr.push({...fr.at(-1), note: found.length ? `Done. Matches at: ${found.join(', ')}. The text pointer never went back.` : 'Done. No match. The text pointer never went back.'}); return fr;
}},
bloom: {title: 'Bloom filter with 32 bits and 3 hashes', inputs: [['Add these words', 'ana, ben, cho, dev, eli'], ['Then check', 'ben, zoe, tom']], run(s, q) {
  const W = x => { const a = x.split(/[\s,]+/).filter(Boolean); if (!a.length || a.length > 12) throw Error('Use 1 to 12 words in each box.'); return a; }; s = W(s); q = W(q); const b = Array(32).fill(0), at = w => [1, 2, 3].map(k => hash32(w, k * 7919) % 32), fr = [];
  const add = (note, p = [], c) => fr.push({rows: [0, 16].map(o => row(`Bits ${o}-${o + 15}`, b.slice(o, o + 16), Object.fromEntries(b.slice(o, o + 16).map((v, i) => [i, p.includes(o + i) ? (c || (v ? 'hot' : 'wall')) : v ? 'on' : '']))))  , note});
  add('All bits start at 0.'); for (const w of s) { const p = at(w); p.forEach(i => b[i] = 1); add(`Add "${w}": set bits ${[...new Set(p)].join(', ')}.`, p, 'good'); }
  for (const w of q) { const p = at(w), z = p.filter(i => !b[i]), real = s.includes(w); add(`Check "${w}" at bits ${[...new Set(p)].join(', ')}: ` + (z.length ? `bit ${z[0]} is 0, so it was definitely never added.` : real ? 'all are 1. "Probably added", and it really was.' : 'all are 1, but it was never added. This is a false positive.'), p); } return fr;
}},
ring: {title: 'Add one server: how many keys move?', inputs: [['Servers now (2 to 8)', '4']], run(s) {
  const n = nums(s, 1)[0]; if (n < 2 || n > 8) throw Error('Use 2 to 8 servers.'); const K = Array.from({length: 24}, (_, i) => 'k' + (i + 1)), L = 'ABCDEFGHI';
  const ring = m => Array.from({length: m * 60}, (_, i) => [hash32(`${L[i / 60 | 0]}#${i % 60}`), L[i / 60 | 0]]).sort((a, b) => a[0] - b[0]), own = (r, k) => (r.find(p => p[0] >= hash32(k)) || r[0])[1], r1 = ring(n), r2 = ring(n + 1);
  const m1 = K.map(k => L[hash32(k) % n]), m2 = K.map(k => L[hash32(k) % (n + 1)]), c1 = K.map(k => own(r1, k)), c2 = K.map(k => own(r2, k)), diff = (a, b) => Object.fromEntries(a.map((x, i) => [i, x !== b[i] ? 'hot' : ''])), cnt = (a, b) => a.filter((x, i) => x !== b[i]).length;
  return [{rows: [row('Key', K, span(0, 24, 'gap')), row('hash % n', m1), row('Ring', c1)], note: `${n} servers, 24 keys. Each cell shows the server that owns the key.`},
    {rows: [row('Key', K, span(0, 24, 'gap')), row('Before', m1), row('After', m2, diff(m2, m1))], note: `Method 1, hash % n. Add server ${L[n]}: ${cnt(m1, m2)} of 24 keys move (yellow). Most caches become useless at once.`},
    {rows: [row('Key', K, span(0, 24, 'gap')), row('Before', c1), row('After', c2, diff(c2, c1))], note: `Method 2, consistent hashing. Add server ${L[n]}: ${cnt(c1, c2)} of 24 keys move, and they all move to ${L[n]}. We expect about 1 in ${n + 1}.`}];
}}
};
/* A network: nodes on an ellipse, so a line never runs through another node. */
function drawNet({names, es, nc, arrow, ends}) {
  const n = names.length, W = n > 6 ? 440 : 380, H = n > 6 ? 270 : 230, P = {}, up = names.slice(1, ends ? -1 : undefined).filter((_, i) => i % 2 === 0), dn = names.slice(1, ends ? -1 : undefined).filter((_, i) => i % 2);
  const ring = [names[0], ...up, ...(ends ? [names.at(-1)] : []), ...dn.reverse()], put = (x, a) => P[x] = [W / 2 - (W / 2 - 34) * Math.cos(a), H / 2 - (H / 2 - 30) * Math.sin(a)];
  if (ends) { put(names[0], 0); put(names.at(-1), Math.PI); up.forEach((x, i) => put(x, Math.PI * (i + 1) / (up.length + 1))); dn.reverse().forEach((x, i) => put(x, -Math.PI * (i + 1) / (dn.length + 1))); } else ring.forEach((x, i) => put(x, 2 * Math.PI * i / n));
  const line = ({a, b, w, c}) => { const [x, y] = P[a], [X, Y] = P[b], d = Math.hypot(X - x, Y - y), ux = (X - x) / d, uy = (Y - y) / d, k = arrow && es.some(e => e.a === b && e.b === a) ? 26 : 0, mx = (x + X) / 2 - uy * k, my = (y + Y) / 2 + ux * k, q = Math.hypot(mx - X, my - Y), vx = (X - mx) / q, vy = (Y - my) / q, ex = X - vx * 21, ey = Y - vy * 21, lx = x + (X - x) * .42 - uy * k * .5, ly = y + (Y - y) * .42 + ux * k * .5;
    return `<g class="ln ${c}"><path d="M${x} ${y}Q${mx} ${my} ${ex - (arrow ? vx * 6 : 0)} ${ey - (arrow ? vy * 6 : 0)}"/>${arrow ? `<polygon points="${ex},${ey} ${ex - vx * 13 - vy * 7},${ey - vy * 13 + vx * 7} ${ex - vx * 13 + vy * 7},${ey - vy * 13 - vx * 7}"/>` : ''}${w === '' ? '' : `<text x="${lx}" y="${ly + 5}">${esc(w)}</text>`}</g>`; };
  return `<svg class="tree net" style="width:${W}px;max-width:max(100%,${W * .72 | 0}px)" viewBox="0 0 ${W} ${H}" role="img" aria-label="Network with ${n} nodes">${es.map(line).join('')}${names.map(x => `<g class="nd ${nc[x] || ''}" data-n="${esc(x)}"><circle cx="${P[x][0]}" cy="${P[x][1]}" r="20"/><text x="${P[x][0]}" y="${P[x][1] + 5}">${esc(x)}</text></g>`).join('')}</svg>`;
}
/* Calls between objects. Time runs from top to bottom. */
function drawSeq({names, steps, k}) {
  const C = 128, W = names.length * C, top = 50, X = i => (i + .5) * C, H = top + 24 + steps.length * 46, now = steps[k - 1] || [];
  return `<svg class="seq" style="min-width:${names.length * 92}px;max-width:${W * 1.1}px" viewBox="0 0 ${W} ${H}" role="img" aria-label="${names.length} objects, ${k} of ${steps.length} calls">` + names.map((n, i) => `<g class="${now[1] === i ? 'hot' : now[0] === i ? 'on' : ''}"><line x1="${X(i)}" y1="${top - 8}" x2="${X(i)}" y2="${H - 6}"/><rect x="${X(i) - 60}" y="6" width="120" height="36" rx="8"/><text x="${X(i)}" y="29">${esc(n)}</text></g>`).join('')
    + steps.slice(0, k).map(([a, b, call, , back], i) => { const y = top + 34 + i * 46, x1 = X(a), x2 = X(b), d = Math.sign(b - a), half = call.length * 3.95 + 6, mid = Math.min(W - half, Math.max(half, a === b ? x1 + 44 + half : (x1 + x2) / 2)), c = `call${back ? ' back' : ''}${i === k - 1 ? ' now' : ''}`;
      return a === b ? `<g class="${c}"><path d="M${x1} ${y - 12}h34v18h-26"/><polygon points="${x1 + 2},${y + 6} ${x1 + 12},${y + 1} ${x1 + 12},${y + 11}"/><text x="${mid}" y="${y + 1}">${esc(call)}</text></g>` : `<g class="${c}"><path d="M${x1} ${y}L${x2 - d * 9} ${y}"/><polygon points="${x2 - d},${y} ${x2 - d * 11},${y - 5} ${x2 - d * 11},${y + 5}"/><text x="${mid}" y="${y - 8}">${esc(call)}</text></g>`; }).join('') + '</svg>';
}
function drawFrame(f) {
  let h = '';
  if (f.tree && f.tree.length) {
    const lv = i => Math.floor(Math.log2(i + 1)), D = Math.max(...f.tree.map(n => lv(n.i))), W = Math.max(280, 2 ** D * 52), pos = i => { const l = lv(i), k = i + 1 - 2 ** l; return [(k + .5) * W / 2 ** l, 28 + l * 58]; };
    h += `<svg class="tree" style="width:${W}px;max-width:max(100%,${W * .72 | 0}px)" viewBox="0 0 ${W} ${58 + D * 58}" role="img" aria-label="Tree with ${f.tree.length} nodes">` + f.tree.filter(n => n.i).map(n => { const [x, y] = pos(n.i), [X, Y] = pos((n.i - 1) >> 1); return `<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}"/>`; }).join('') + f.tree.map(n => { const [x, y] = pos(n.i); return `<g class="${n.c}" data-i="${n.i}" data-v="${esc(n.v)}"><circle cx="${x}" cy="${y}" r="20"/><text x="${x}" y="${y + 5}">${esc(n.v)}</text></g>`; }).join('') + '</svg>';
  }
  if (f.graph) h += drawNet(f.graph);
  if (f.seq) h += drawSeq(f.seq);
  return h + (f.rows || []).map(r => `<div class="vr" data-l="${esc(r.label)}">${r.label ? `<b>${esc(r.label)}</b>` : ''}<div>${r.cells.map(c => `<span>${r.cells.some(x => x.p) ? `<span class="pt">${c.p.split(' ').map(n => n && `<i data-n="${esc(n)}">${esc(n)}</i>`).join(' ')}</span>` : ''}<span class="cell ${c.c}">${esc(c.t)}</span></span>`).join('')}</div></div>`).join('');
}

/* Shows a frame. Values that moved slide from their old place; new values pop in; pointers glide. */
const calm = matchMedia('(prefers-reduced-motion: reduce)');
function snapshot(stage) {
  return {rows: [...stage.querySelectorAll('.vr')].map(r => ({l: r.dataset.l, cells: [...r.querySelectorAll('.cell')].map(e => ({t: e.textContent, c: e.className, e, r: e.getBoundingClientRect(), bg: getComputedStyle(e).backgroundColor})), ptr: [...r.querySelectorAll('.pt i')].map(e => ({n: e.dataset.n, e, r: e.getBoundingClientRect()}))})),
    tree: [...stage.querySelectorAll('.tree:not(.net) g')].map(e => ({i: e.dataset.i, v: e.dataset.v, c: e.getAttribute('class'), e, x: +e.firstChild.getAttribute('cx'), y: +e.firstChild.getAttribute('cy')}))};
}
function paintFrame(stage, f, flat, ms) {
  const move = ms && stage.firstChild, A = move && snapshot(stage), was = move && [...stage.querySelectorAll('.net g')].map(e => e.getAttribute('class')); stage.innerHTML = drawFrame(f); if (!move) return;
  const B = snapshot(stage), T = {duration: ms, easing: 'cubic-bezier(.3,.8,.3,1)'}, skip = /^(empty|→|-|None|nothing|none|\s*)$/;
  const slide = (n, o) => { n.e.style.position = 'relative'; n.e.style.zIndex = 2; n.e.animate([{transform: `translate(${o.r.x - n.r.x}px,${o.r.y - n.r.y}px)`}, {transform: 'none'}], T); };
  const pop = e => e.animate([{transform: 'scale(.4)', opacity: 0}, {transform: 'scale(1.12)', opacity: 1, offset: .7}, {transform: 'none'}], T);
  stage.querySelectorAll('.net g').forEach((e, i) => { const o = was[i]; if (o === undefined || o === e.getAttribute('class') || !/hot|good|on|wall/.test(e.getAttribute('class'))) return; e.style.transformBox = 'fill-box'; e.style.transformOrigin = 'center'; e.animate(e.classList.contains('nd') ? [{transform: 'scale(1.35)'}, {transform: 'none'}] : [{opacity: .15}, {opacity: 1}], T); });
  const pairs = B.rows.map((r, i) => [r, A.rows[i]?.l === r.l ? A.rows[i] : null]);
  /* values that left their place are free to be matched with values that appeared elsewhere */
  const left = A.rows.flatMap((r, i) => r.cells.filter((c, j) => !skip.test(c.t) && B.rows[i]?.cells[j]?.t !== c.t).map(c => ({...c, row: i})));
  const take = (t, row) => { let k = left.findIndex(c => c.t === t && c.row === row); if (k < 0) k = left.findIndex(c => c.t === t); return k < 0 ? null : left.splice(k, 1)[0]; };
  pairs.forEach(([r, o], i) => { r.cells.forEach((c, j) => { const p = o?.cells[j];
      if (p && p.t === c.t) { if (p.c !== c.c) c.e.animate([{backgroundColor: p.bg}, {backgroundColor: c.bg}], T); return; }
      if (skip.test(c.t)) return; const from = flat ? null : take(c.t, i); from ? slide(c, from) : pop(c.e); });
    r.ptr.forEach(p => { const q = o?.ptr.find(x => x.n === p.n); if (q && Math.abs(q.r.x - p.r.x) > 1) p.e.animate([{transform: `translateX(${q.r.x - p.r.x}px)`}, {transform: 'none'}], T); }); });
  const gone = A.tree.filter(o => !B.tree.some(n => n.i === o.i && n.v === o.v));
  B.tree.forEach(n => { if (A.tree.some(o => o.i === n.i && o.v === n.v)) return; const k = flat ? -1 : gone.findIndex(o => o.v === n.v); if (k >= 0) { const o = gone.splice(k, 1)[0]; n.e.animate([{transform: `translate(${o.x - n.x}px,${o.y - n.y}px)`}, {transform: 'none'}], T); } else n.e.animate([{opacity: 0}, {opacity: 1}], T); });
}
