# Tries (prefix trees)
id: tries
summary: Store words by their letters, so shared beginnings are stored once.
viz: trie
---
## The problem it solves
A user types "pre" and you must suggest words. A hash table can check a *whole* word, but it cannot answer "which words start with pre?" without scanning everything.

A trie stores words as paths of letters. Walk three steps, p, r, e, and everything below is a match. The cost depends on the **length of the prefix**, not on how many words you store.

## How it works
Each node is a prefix. Each edge is one letter. A flag marks "a word ends here". You need this flag because "car" is a word and also the start of "card".

To insert, follow the letters and create missing nodes. To search, follow the letters and check the flag at the end.

## Cost
L is the length of the word.

| Operation | Trie | Hash set |
|---|---|---|
| Insert, find a word | O(L) | O(L) on average |
| Any word with this prefix? | O(L) | O(all words) |
| List words in sorted order | Natural walk | Must sort |
| Memory | High: many small nodes | Lower |

## Pros and cons
+ Prefix search does not depend on the number of words
+ Can stop early: the first missing letter ends the search
+ Gives words in sorted order, and the longest matching prefix
- Uses much memory, with a map or array in every node
- Many pointer jumps, so poor cache use
- For exact matches only, a hash set is simpler and usually faster

## Traps
- **Forgetting the end flag**, so "ca" is reported as a word.
- **26 fixed slots per node.** Fine for a-z. Wasteful or wrong for Unicode.
- **Deleting carelessly.** Remove a node only if it has no children and no word ends there.

## At principal level
- **Compressed tries** (radix trees) join chains of single children into one edge. They are used for IP routing with *longest prefix match*, and in HTTP routers.
- **Autocomplete is a ranking problem.** Walking the whole subtree is slow for short prefixes. Store the top results at each node, built offline, and refresh them regularly.
- **Alternatives.** A sorted array with binary search also answers prefix questions, and is compact and cache friendly. It is a great choice for data that rarely changes. Lucene stores its term index as a finite state transducer, which shares endings as well as beginnings.

## Problems
### Build a trie | Medium | Core structure
Support insert, search, and "does any word start with this?"
@hint What must a node hold? Its children, and one flag.
@approach Use a dictionary for children. Share one private walk function between search and prefix check.
@cost O(L) for each operation. Space up to O(total letters).
```python
class Trie:
    def __init__(self):
        self.children = {}
        self.is_word = False

    def insert(self, word):
        node = self
        for ch in word:
            node = node.children.setdefault(ch, Trie())
        node.is_word = True

    def _walk(self, text):
        node = self
        for ch in text:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.is_word

    def starts_with(self, prefix):
        return self._walk(prefix) is not None
```
@followup Note that `setdefault` builds a new Trie object even when the letter exists. In a hot path, check first.
### Search with wildcards | Medium | Trie + DFS
Find if any stored word matches a pattern where `.` stands for any one letter.
@hint A normal letter gives one path. What does a dot give?
@approach For a letter, follow one child. For a dot, try every child.
@cost O(L) without dots. In the worst case, with only dots, it visits all nodes down to depth L.
```python
def matches(node, pattern, i=0):
    if i == len(pattern):
        return node.is_word
    ch = pattern[i]
    if ch == ".":
        return any(matches(child, pattern, i + 1)
                   for child in node.children.values())
    child = node.children.get(ch)
    return child is not None and matches(child, pattern, i + 1)
```
@followup If users write the patterns, limit the number of dots. Otherwise one query can scan the whole dictionary.
### Maximum XOR of two numbers | Medium | Bit trie
Find the largest `a XOR b` among pairs in a list of non-negative integers.
@hint XOR is large when high bits differ. For each number, which bit do you want at every step?
@approach Put numbers in a trie by bits, highest first. For each number, follow the opposite bit when it exists.
@cost Time O(n x bits), space O(n x bits).
```python
def max_xor(nums):
    bits = max(nums).bit_length()
    root, best = {}, 0
    for x in nums:
        node = root
        for b in range(bits - 1, -1, -1):
            node = node.setdefault((x >> b) & 1, {})
        node, value = root, 0
        for b in range(bits - 1, -1, -1):
            want = 1 - ((x >> b) & 1)
            if want in node:
                value |= 1 << b
            else:
                want = 1 - want
            node = node[want]
        best = max(best, value)
    return best
```
@followup This shows that a trie is not only for text. Any key you can split into ordered pieces will work.

## Q&A
? Trie or hash set for a spell checker?
For "is this word correct?" a hash set is enough. For suggestions, prefix search or small spelling mistakes, a trie helps, because one walk can explore many similar words together.
? How do you reduce the memory of a trie?
Compress single-child chains, use small arrays instead of maps, store nodes in one flat array with integer links, or share endings in an automaton (DAWG).
? How would you design autocomplete for millions of users?
Keep the top results for each prefix, computed offline from logs. Cache short prefixes, because they are few and very popular. Split by prefix, but watch for hot shards. Add fresh trends through a small separate layer.
? How does longest prefix match work in a router?
Walk the destination address bit by bit and remember the last node that had a route. When you cannot go further, use that remembered route.
? Can a sorted array replace a trie?
Often yes. Two binary searches find the range of words with a prefix in O(L log n). It is compact and fast to read, but slow to update.

## Quiz
? Why does a trie node need an "end of word" flag?
* A word can be the prefix of a longer word
- To save memory
- To allow deleting letters
- To keep children sorted
= "car" is inside the path of "card". Without the flag you cannot tell if "car" was added.
? You store 10 million words. A prefix check for a 4-letter prefix takes about how many steps?
* 4
- 24
- 10 million
- It depends on the longest word
= You follow one edge per letter, no matter how many words are stored.
