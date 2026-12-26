=== Growable array
> a = DynamicArray()
> for x in range(20): a.append(x * x)
a.get(0) == 0
a.get(19) == 361
=== Maximum subarray
max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6
max_subarray([-3, -1, -2]) == -1
max_subarray([5]) == 5
=== Product of all others
product_except_self([1, 2, 3, 4]) == [24, 12, 8, 6]
product_except_self([0, 2, 3]) == [6, 0, 0]
product_except_self([0, 0, 5]) == [0, 0, 0]
=== Reverse a linked list
> def read(n):
>     out = []
>     while n: out.append(n.val); n = n.next
>     return out
read(reverse_list(Node(1, Node(2, Node(3))))) == [3, 2, 1]
reverse_list(None) == None
=== Two sum
two_sum([2, 7, 11, 15], 9) == [0, 1]
two_sum([3, 3], 6) == [0, 1]
two_sum([1, 2], 9) == None
=== Group anagrams
sorted(sorted(g) for g in group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
group_anagrams([]) == []
=== Longest consecutive run
longest_consecutive([100, 4, 200, 1, 3, 2]) == 4
longest_consecutive([]) == 0
longest_consecutive([1, 1, 2]) == 2
=== LRU cache
> c = LRUCache(2); c.put("a", 1); c.put("b", 2)
c.get("a") == 1
> c.put("c", 3)
c.get("b") == None
c.get("a") == 1
c.get("c") == 3
=== Valid brackets
valid_brackets("([]{})") == True
valid_brackets("([)]") == False
valid_brackets("(") == False
valid_brackets("") == True
=== Bounded blocking queue
> q = BoundedQueue(2); q.put("a"); q.put("b")
q.get() == "a"
> q.put("c")
q.get() == "b"
q.get() == "c"
=== Merge k sorted lists
list(merge_k([[1, 4], [2, 6], [0]])) == [0, 1, 2, 4, 6]
list(merge_k([])) == []
list(merge_k([[], [3]])) == [3]
=== Median of a stream
> m = RunningMedian(); m.add(5)
m.median() == 5
> m.add(1)
m.median() == 3
> m.add(9)
m.median() == 5
=== Top k frequent items
sorted(top_k_frequent(["a", "b", "a", "c", "c", "a"], 2)) == ["a", "c"]
top_k_frequent([7], 1) == [7]
=== Validate a BST
is_bst(TreeNode(5, TreeNode(3), TreeNode(8))) == True
is_bst(TreeNode(5, TreeNode(3, None, TreeNode(6)), TreeNode(8))) == False
is_bst(None) == True
=== Lowest common ancestor
> a, b = TreeNode(4), TreeNode(6); five = TreeNode(5, a, b); c = TreeNode(9); top = TreeNode(7, five, c)
lowest_common_ancestor(top, a, b).val == 5
lowest_common_ancestor(top, a, c).val == 7
lowest_common_ancestor(top, five, b).val == 5
=== Maximum path sum
max_path_sum(TreeNode(-10, TreeNode(9), TreeNode(20, TreeNode(15), TreeNode(7)))) == 42
max_path_sum(TreeNode(-3)) == -3
=== Save and load a tree
> def show(n): return (n.val, show(n.left), show(n.right)) if n else None
> t = TreeNode(1, TreeNode(2), TreeNode(3, TreeNode(4)))
show(deserialize(serialize(t))) == show(t)
deserialize(serialize(None)) == None
=== Treap: a balanced tree you can write in an interview
> root = None
> for k in range(200): root = treap_insert(root, k)
> def tall(n): return 1 + max(tall(n.left), tall(n.right)) if n else 0
treap_contains(root, 77) == True
treap_contains(root, 999) == False
tall(root) < 40
=== Height-balanced check
is_balanced(TreeNode(1, TreeNode(2), TreeNode(3))) == True
is_balanced(TreeNode(1, TreeNode(2, TreeNode(3)))) == False
is_balanced(None) == True
=== Build a trie
> t = Trie(); t.insert("car"); t.insert("card")
t.search("car") == True
t.search("ca") == False
t.starts_with("ca") == True
t.starts_with("x") == False
=== Range minimum with updates
> t = MinTree([5, 2, 8, 6])
t.query(0, 3) == 2
> t.update(1, 9)
t.query(0, 2) == 5
=== Range sum with updates
> f = Fenwick(5)
> for i, x in enumerate([3, 1, 4, 1, 5]): f.add(i, x)
f.prefix(3) == 8
f.prefix(0) == 0
> f.add(1, 10)
f.prefix(2) == 14
=== Count smaller items to the right
needs: Range sum with updates
count_smaller_right([5, 2, 6, 1]) == [2, 1, 1, 0]
count_smaller_right([]) == []
count_smaller_right([1, 1]) == [0, 0]
=== Union-find
> u = UnionFind(5); u.union(0, 1); u.union(3, 4)
u.find(0) == u.find(1)
u.find(0) != u.find(3)
> u.union(1, 3)
u.find(0) == u.find(4)
=== Merge accounts
needs: Union-find
len(merge_accounts([["Ana", "a@x", "b@x"], ["Ana", "b@x", "c@x"], ["Ben", "d@x"]])) == 2
=== Bloom filter
> b = BloomFilter(100)
> for i in range(100): b.add(f"item{i}")
all(b.might_contain(f"item{i}") for i in range(100)) == True
sum(b.might_contain(f"other{i}") for i in range(1000)) < 60
=== Count-Min Sketch
> c = CountMin()
> for i in range(500): c.add("a"); c.add(f"x{i}")
c.estimate("a") >= 500
c.estimate("a") < 520
=== Subarray sum equals k
subarrays_with_sum([1, 1, 1], 2) == 2
subarrays_with_sum([1, -1, 0], 0) == 3
subarrays_with_sum([], 0) == 0
=== Three numbers that sum to zero
sorted(sorted(t) for t in three_sum([-1, 0, 1, 2, -1, -4])) == [[-1, -1, 2], [-1, 0, 1]]
len(three_sum([0, 0, 0, 0])) == 1
len(three_sum([1, 2])) == 0
=== Container with most water
max_water([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
max_water([1, 1]) == 1
=== Longest substring without repeats
longest_unique("abcabcbb") == 3
longest_unique("bbbb") == 1
longest_unique("abba") == 2
longest_unique("") == 0
=== Minimum window substring
min_window("ADOBECODEBANC", "ABC") == "BANC"
min_window("a", "aa") == ""
=== Find where a cycle starts
needs: Reverse a linked list
> a, b, c = Node(1), Node(2), Node(3); a.next = b; b.next = c; c.next = b
cycle_start(a) is b
cycle_start(Node(1, Node(2))) == None
=== Days until warmer
days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
days_until_warmer([5, 5]) == [0, 0]
=== Largest rectangle in a histogram
largest_rectangle([2, 1, 5, 6, 2, 3]) == 10
largest_rectangle([4]) == 4
largest_rectangle([1, 2, 3]) == 4
=== Sliding window maximum
window_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
window_max([9], 1) == [9]
=== First and last position
search_range([5, 7, 7, 8, 8, 10], 8) == [3, 4]
search_range([5, 7], 6) == [-1, -1]
search_range([], 0) == [-1, -1]
=== Search in a rotated array
search_rotated([4, 5, 6, 7, 0, 1, 2], 0) == 4
search_rotated([4, 5, 6, 7, 0, 1, 2], 3) == -1
search_rotated([1], 1) == 0
=== Ship packages in D days
ship_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15
ship_capacity([3, 2, 2, 4, 1, 4], 3) == 6
=== Merge sort and counting inversions
> r = count_inversions([3, 1, 2])
2 in (r if isinstance(r, tuple) else (r,))
=== Sort three colours
> a = [2, 0, 2, 1, 1, 0]; sort_colors(a)
a == [0, 0, 1, 1, 2, 2]
=== K-th largest item
kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
kth_largest([7], 1) == 7
kth_largest([4, 4, 4], 2) == 4
=== All subsets with duplicates
sorted(subsets_unique([1, 2, 2])) == [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]
subsets_unique([]) == [[]]
=== N queens
count_queens(4) == 2
count_queens(6) == 4
count_queens(1) == 1
=== Word search in a grid
word_exists([["A", "B", "C"], ["S", "F", "C"], ["A", "D", "E"]], "ABCC") == True
word_exists([["A", "B"], ["C", "D"]], "ABA") == False
=== Merge intervals
[list(x) for x in merge_intervals([[1, 3], [2, 6], [8, 10]])] == [[1, 6], [8, 10]]
len(merge_intervals([])) == 0
=== Fewest meeting rooms
min_rooms([[0, 30], [5, 10], [15, 20]]) == 2
min_rooms([[7, 10], [2, 4]]) == 1
=== Most meetings in one room
most_meetings([[1, 3], [2, 4], [3, 5]]) == 2
most_meetings([]) == 0
=== Jump game
fewest_jumps([2, 3, 1, 1, 4]) == 2
fewest_jumps([0]) == 0
=== Rotting oranges
minutes_to_rot([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
minutes_to_rot([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
minutes_to_rot([[0, 2]]) == 0
=== Word ladder
ladder_length("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]) == 5
ladder_length("hit", "cog", ["hot", "dot"]) == 0
=== Number of islands
count_islands([[1, 1, 0], [0, 0, 0], [1, 0, 1]]) == 3
count_islands([[0]]) == 0
=== Course order
len(course_order(2, [(0, 1), (1, 0)]) or []) == 0
sorted(course_order(3, [(0, 1), (1, 2)])) == [0, 1, 2]
=== Alien dictionary
alien_order(["wrt", "wrf", "er", "ett", "rftt"]) == "wertf"
=== Shortest project time
project_time({"plan": 3, "build": 2, "test": 4}, {"build": ["plan"], "test": ["plan"]}) == 7
=== Cheapest route to all nodes
dijkstra(3, [(0, 1, 4), (0, 2, 1), (2, 1, 2)], 0) == [0, 3, 1]
=== Cheapest flight with at most k stops
cheapest_flight(3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 1) == 200
cheapest_flight(3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0) == 500
=== Coin change
coin_change([1, 2, 5], 11) == 3
coin_change([2], 3) == -1
coin_change([1], 0) == 0
=== House robber
rob([2, 7, 9, 3, 1]) == 12
rob([]) == 0
rob([5]) == 5
=== Word break
word_break("leetcode", ["leet", "code"]) == True
word_break("catsandog", ["cats", "dog", "sand", "and", "cat"]) == False
=== Split into two equal sums
can_split([1, 5, 11, 5]) == True
can_split([1, 2, 3, 5]) == False
=== Longest increasing subsequence
longest_increasing([10, 9, 2, 5, 3, 7, 101, 18]) == 4
longest_increasing([7, 7]) == 1
longest_increasing([]) == 0
=== Edit distance
edit_distance("horse", "ros") == 3
edit_distance("", "abc") == 3
edit_distance("same", "same") == 0
=== Longest common subsequence
(lambda r: r if isinstance(r, int) else len(r))(lcs("abcde", "ace")) == 3
(lambda r: r if isinstance(r, int) else len(r))(lcs("abc", "xyz")) == 0
=== Burst balloons
max_coins([3, 1, 5, 8]) == 167
max_coins([]) == 0
=== Shortest round trip
round_trip([[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]]) == 80
=== Find all matches
find_all("aaaa", "aa") == [0, 1, 2]
find_all("abc", "x") == []
=== Longest repeated part
len(longest_repeat("banana")) == 3
len(longest_repeat("abc")) == 0
=== Longest palindrome part
len(longest_palindrome("babad")) == 3
longest_palindrome("cbbd") == "bb"
=== Single number
single_number([4, 1, 2, 1, 2]) == 4
single_number([7]) == 7
=== Count bits for 0 to n
count_bits(5) == [0, 1, 1, 2, 1, 2]
count_bits(0) == [0]
=== Power with modulo
power_mod(2, 10, 1000) == 24
power_mod(3, 0, 7) == 1
power_mod(7, 200, 13) == pow(7, 200, 13)
=== Count primes
count_primes(10) == 4
count_primes(2) == 0
=== Random sample of a stream
len(set(reservoir_sample(range(100), 5))) == 5
sorted(reservoir_sample(range(3), 5)) == [0, 1, 2]
=== Consistent hash ring
> r = HashRing(); r.add("s1"); r.add("s2"); r.add("s3")
> before = [r.server_for(str(k)) for k in range(500)]; r.remove("s2")
all(b == "s2" or b == r.server_for(str(k)) for k, b in enumerate(before)) == True
set(before) == {"s1", "s2", "s3"}
=== Token bucket rate limiter
> now = [0.0]; t = TokenBucket(1, 2, clock=lambda: now[0])
[t.allow(), t.allow(), t.allow()] == [True, True, False]
> now[0] = 1.0
[t.allow(), t.allow()] == [True, False]
=== Maximum XOR of two numbers
max_xor([3, 10, 5, 25, 2, 8]) == 28
=== Search with wildcards
needs: Build a trie
> t = Trie(); t.insert("bad"); t.insert("dad")
matches(t, ".ad") == True
matches(t, "b..") == True
matches(t, "b.") == False
=== Clone a graph
> a, b = GraphNode(1), GraphNode(2); a.neighbors.append(b); b.neighbors.append(a); c = clone_graph(a)
c is not a
c.val == 1 and c.neighbors[0].val == 2
c.neighbors[0].neighbors[0] is c
clone_graph(None) == None
=== Lowest cost to connect all
needs: Union-find
connect_cost(3, [(0, 1, 5), (1, 2, 1), (0, 2, 2)]) == 3
connect_cost(3, [(0, 1, 5)]) == -1
=== Bellman-Ford with cycle check
bellman_ford(3, [(0, 1, 4), (0, 2, 5), (2, 1, -3)], 0) == [0, 2, 5]
bellman_ford(2, [(0, 1, 1), (1, 0, -2)], 0) == None
