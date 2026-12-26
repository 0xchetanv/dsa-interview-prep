# String matching
id: strings
summary: Find a pattern in a long text without starting over after every mismatch.
viz: kmp
---
## The problem it solves
Find a word of length m in a text of length n. The simple way tries every start and compares letter by letter: O(n x m) in the worst case. For the text `aaaa...a` and the pattern `aaa...ab`, it nearly finishes at every position and then starts again.

The waste is clear: after matching 9 letters, you already **know** those 9 letters. Good algorithms use that knowledge and do not read them again.

## How it works
**KMP.** Before searching, study the pattern. For each position, find the longest proper prefix that is also a suffix of the part so far. After a mismatch, move the pattern so this prefix lines up. The text pointer never goes back, so the total is O(n + m).

**Rolling hash (Rabin-Karp).** Turn each window of m letters into a number. Moving one step removes the old letter and adds the new one in O(1). Compare real letters only when hashes match. Its strength is searching *many* patterns of the same length at once.

**Z-function.** For each position, the length of the longest match with the start of the string. Same power as KMP, and some find it easier.

**Aho-Corasick.** A trie plus KMP-style links. Finds thousands of words in one pass over the text.

**Suffix array.** All suffixes in sorted order. After building it, any pattern is found in O(m log n) by binary search. Good when the *text* is fixed and there are many patterns.

## Cost
| Method | Prepare | Search | Best for |
|---|---|---|---|
| Simple | None | O(n x m) worst, usually near O(n) | Short patterns |
| KMP or Z | O(m) | O(n) | Guaranteed worst case, streams |
| Rabin-Karp | O(m) | O(n + m) expected | Many patterns of one length, duplicates |
| Aho-Corasick | O(total pattern length) | O(n + matches) | Many words |
| Suffix array | O(n log n) typical | O(m log n) | Many queries on one text |

## Pros and cons
+ Linear time, even for the worst text
+ KMP never moves back in the text, so it works on streams
+ Rolling hash is flexible: duplicates, plagiarism checks, comparing files
- For normal text, the library's `find` is usually faster, because it is highly tuned
- KMP's table is easy to get wrong
- A rolling hash can have false matches, so you must verify

## Traps
- **Trusting a hash match.** Two different strings can have the same hash. Compare the letters.
- **A fixed base and modulus.** Attackers can create collisions. Choose the base at random.
- **Overlapping matches.** In `aaaa`, `aa` appears 3 times. After a match, continue from the prefix table, not from zero.

## At principal level
- **`rsync` uses a rolling hash** to find blocks that both sides already have, even if they moved. A weak fast hash finds candidates, and a strong hash confirms.
- **Splitting files by content.** Backup systems cut where the rolling hash matches a pattern. Inserting one byte then changes only the chunks near it, not all the later ones.
- **Search engines do not scan text.** They use an inverted index: word to list of documents. String matching helps only on the few results left.
- **Regular expressions from users are a risk.** Backtracking engines can take exponential time. Use an engine with a linear-time guarantee.

## Problems
### Find all matches | Medium | KMP
Return every start position of a non-empty pattern in a text, including overlaps.
@hint After a mismatch at pattern position k, the text just matched the first k letters. How much of that can you keep?
@approach `fail[i]` is the length of the longest proper prefix of the pattern that is also a suffix ending at i. Use it both to build the table and to search.
@cost Time O(n + m), space O(m).
```python
def build_fail(pattern):
    fail = [0] * len(pattern)
    k = 0
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = fail[k - 1]
        if pattern[i] == pattern[k]:
            k += 1
        fail[i] = k
    return fail

def find_all(text, pattern):
    fail = build_fail(pattern)
    out, k = [], 0
    for i, ch in enumerate(text):
        while k and ch != pattern[k]:
            k = fail[k - 1]
        if ch == pattern[k]:
            k += 1
        if k == len(pattern):
            out.append(i - k + 1)
            k = fail[k - 1]              # allow overlaps
    return out
```
@followup The table also finds repetition: if `p = m - fail[m-1]` is less than m and divides m, the string is a block of length p repeated.
### Longest repeated part | Hard | Rolling hash + binary search
Find the longest substring that appears at least twice. Overlaps are allowed.
@hint If a part of length 10 repeats, does some part of length 9 repeat? What method does that allow?
@approach The rule is monotonic, so binary search the length. For each length, use a rolling hash with a map of positions. Verify the letters on every hash match.
@cost Expected time O(n log n), space O(n).
```python
import random

def longest_repeat(s):
    MOD = (1 << 61) - 1
    BASE = random.randrange(256, MOD)

    def repeated(length):
        h, power = 0, pow(BASE, length, MOD)
        seen = {}
        for i, ch in enumerate(s):
            h = (h * BASE + ord(ch)) % MOD
            if i >= length:
                h = (h - ord(s[i - length]) * power) % MOD
            if i >= length - 1:
                start = i - length + 1
                for old in seen.get(h, []):
                    if s[old:old + length] == s[start:start + length]:
                        return s[start:start + length]
                seen.setdefault(h, []).append(start)
        return ""

    lo, hi, best = 1, len(s) - 1, ""
    while lo <= hi:
        mid = (lo + hi) // 2
        found = repeated(mid)
        if found:
            best, lo = found, mid + 1
        else:
            hi = mid - 1
    return best
```
@followup A suffix array with neighbour comparison also solves it, with no chance involved.
### Longest palindrome part | Medium | Grow from the centre
Find the longest part that reads the same both ways.
@hint Every palindrome has a centre. How many possible centres are there?
@approach There are 2n - 1 centres: each letter, and each gap between letters. Grow outward from each one.
@cost Time O(n^2), space O(1) apart from the result.
```python
def longest_palindrome(s):
    best = (0, 0)
    for center in range(len(s)):
        for lo, hi in ((center, center), (center, center + 1)):
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                lo -= 1
                hi += 1
            if hi - lo - 1 > best[1] - best[0]:
                best = (lo + 1, hi)
    return s[best[0]:best[1]]
```
@followup Manacher's algorithm does it in O(n) by reusing mirrored answers. Mention it. You are rarely expected to code it.

## Q&A
? Would you write KMP in production?
No. I would use the library's search, which is tuned for the processor. I would think about KMP or Aho-Corasick when I need a guaranteed worst case, a stream, or many patterns at once.
? Why is KMP linear when it has a loop inside a loop?
k goes up by at most one for each text letter. Each step of the inner loop makes k smaller. It cannot go down more than it went up, so all inner steps together are at most n.
? How would you search 10,000 banned words in live chat?
Aho-Corasick: build once, then one pass for each message. Also handle letter tricks, word borders and updates to the list. Build the new version aside and switch it in one step.
? How do you check quickly whether two parts of a string are equal?
Prepare prefix hashes. Then the hash of any part is O(1), and equal hashes mean very likely equal. For certainty, compare the letters.
? How do you find near-duplicate documents?
Split each into short overlapping pieces, make a small MinHash signature, and use locality-sensitive hashing to compare only likely pairs. It estimates similarity without comparing all pairs.

## Quiz
? What is the last value of the KMP table for "ababa"?
* 3
- 2
- 1
- 5
= "aba" is both a prefix and a suffix. The whole string does not count, because the prefix must be shorter.
? A rolling hash says two windows match. What next?
* Compare the letters
- Report a match
- Rehash with the same base
- Skip the window
= Different strings can share a hash. The check removes false matches.
