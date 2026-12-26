### Data structures by name
| You want | Python | Java | C++ | JavaScript |
|---|---|---|---|---|
| Growable array | `list` | `ArrayList` | `vector` | `Array` |
| Hash map | `dict` | `HashMap` | `unordered_map` | `Map` |
| Hash set | `set` | `HashSet` | `unordered_set` | `Set` |
| Sorted map | none (`bisect`, or the package `sortedcontainers`) | `TreeMap` | `map` | none |
| Sorted set | none (same as above) | `TreeSet` | `set` | none |
| Stack | `list` | `ArrayDeque` | `stack` or `vector` | `Array` |
| Queue, deque | `collections.deque` | `ArrayDeque` | `queue`, `deque` | none (`shift()` on an `Array` can be slow) |
| Priority queue | `heapq` (smallest first) | `PriorityQueue` (smallest first) | `priority_queue` (**largest** first) | none |
| Map that keeps insertion order | `dict` | `LinkedHashMap` | none | `Map` |
| Build a text | `"".join(parts)` | `StringBuilder` | `string` with `+=` | `parts.join("")` |

### Common actions
| Action | Python | Java | C++ | JavaScript |
|---|---|---|---|---|
| Add at the end | `a.append(x)` | `a.add(x)` | `a.push_back(x)` | `a.push(x)` |
| Remove the last | `a.pop()` | `a.remove(a.size() - 1)` | `a.pop_back()` | `a.pop()` |
| Length | `len(a)` | `a.size()` | `a.size()` | `a.length` |
| Sort | `a.sort()` | `Collections.sort(a)` | `sort(a.begin(), a.end())` | `a.sort((x, y) => x - y)` |
| Read a key, or 0 | `m.get(k, 0)` | `m.getOrDefault(k, 0)` | `m[k]` (this also adds it) | `m.get(k) ?? 0` |
| Is it in the set? | `x in s` | `s.contains(x)` | `s.count(x)` | `s.has(x)` |
| Whole division | `a // b` | `a / b` | `a / b` | `Math.trunc(a / b)` |

### Traps when you change the language
| Language | Trap |
|---|---|
| JavaScript | `sort()` without a function sorts numbers as text: 10 comes before 9 |
| JavaScript | Whole numbers are exact only up to 2^53. Above that, use `BigInt` |
| Java | `==` on two `Integer` objects compares the objects. Use `equals` |
| Java | `int` overflows silently above about 2.1 billion. Use `long` |
| C++ | `a.size() - 1` for an empty vector is a huge number, because it has no sign |
| C++ | Reading outside a vector with `[]` gives no error, only a wrong result |
| Python | `-7 // 2` is -4, while Java, C++ and `Math.trunc` give -3 |
| Python | Recursion stops at about 1,000 calls |
