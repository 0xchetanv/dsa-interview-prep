# Binary trees and search trees
id: trees
summary: Data with a hierarchy, or sorted data that must also change quickly.
viz: bst,inorder
---
## The problem it solves
A **sorted array** finds things fast but inserts slowly. A **linked list** inserts fast but finds slowly. A **binary search tree (BST)** gives both in O(log n), as long as it stays balanced.

Trees also describe things that are naturally nested: folders, web pages, company charts, and parsed code.

## How it works
Every node has at most two children. In a BST, everything in the left subtree is smaller than the node, and everything in the right subtree is larger. This is true for the **whole subtree**, not only the direct children.

**Four ways to walk a tree:**

| Walk | Order | Use it when |
|---|---|---|
| Preorder | Node, left, right | Copying or saving a tree |
| Inorder | Left, node, right | Reading a BST in sorted order |
| Postorder | Left, right, node | The parent needs its children's answers (height, size) |
| Level order | Row by row, with a queue | Shortest depth, view by level |

**The key question for tree problems:** "If my left and right children gave me their answers, could I work out mine?" If yes, use postorder recursion. Decide exactly what each call *returns*. The returned value may differ from the final answer.

## Cost
| Operation | Balanced BST | Worst BST (a line) |
|---|---|---|
| Find, insert, delete | O(log n) | O(n) |
| Read all in order | O(n) | O(n) |
| Recursion space | O(log n) | O(n) |

If you insert 1, 2, 3, 4, 5 in order, a plain BST becomes a line. Real libraries use balanced trees to prevent this.

## Pros and cons
+ Keeps data sorted while it changes
+ Supports range search, nearest value, smallest and largest
+ Recursive code is short and close to the definition
- A plain BST can become O(n) on sorted input
- Two pointers per node and poor cache use
- For exact lookups only, a hash table is faster and simpler

## Traps
- **Checking a BST using only direct children.** A value deep in the left subtree can still be too large. Pass down limits.
- **Mixing "height" and "depth".** Also agree if height counts nodes or edges.
- **A leaf has no children.** A node with one child is not a leaf. This breaks many "minimum depth" answers.

## At principal level
- **Who uses BSTs?** In memory, usually red-black trees: Java `TreeMap`, and commonly C++ `std::map`. On disk, B-trees, because each step is a slow read.
- **Recursion on user data is a risk.** A deeply nested JSON document can overflow the stack. Set a depth limit or use an explicit stack.
- **Changing trees safely.** Copy only the path from the root to the change, then switch the root pointer. Old readers keep a stable version. This is a *persistent* tree, and it is how copy-on-write databases such as LMDB work.

## Problems
### Validate a BST | Medium | Pass limits down
Check that a tree is a correct BST with no duplicates.
@hint What range of values is allowed at each node, given the path from the root?
@approach Start with no limits. Going left, the node's value becomes the upper limit. Going right, it becomes the lower limit.
@cost Time O(n), space O(h), where h is the height.
```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def is_bst(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    if not low < node.val < high:
        return False
    return (is_bst(node.left, low, node.val) and
            is_bst(node.right, node.val, high))
```
@followup Another way: an inorder walk must be strictly increasing. That version is easy to make iterative.
### Lowest common ancestor | Medium | Postorder
Find the lowest node that has both p and q below it. A node counts as below itself. Both nodes are in the tree.
@hint What should a subtree report to its parent?
@approach Return the node if it is p or q. If both sides return something, this node is the answer. If only one side does, pass that result up.
@cost Time O(n), space O(h).
```python
def lowest_common_ancestor(node, p, q):
    if node is None or node is p or node is q:
        return node
    left = lowest_common_ancestor(node.left, p, q)
    right = lowest_common_ancestor(node.right, p, q)
    if left and right:
        return node
    return left or right
```
@followup In a BST, walk down until p and q are on different sides: O(h). For many queries on one fixed tree, prepare jump pointers (binary lifting) and answer each in O(log n).
### Maximum path sum | Hard | Return one thing, record another
Find the largest sum along any path. The path may start and end anywhere.
@hint A path can bend at a node. But can a parent use a path that has already bent?
@approach Each call returns the best *straight* path going down from the node. Separately, record the best *bent* path through the node. Ignore negative branches.
@cost Time O(n), space O(h).
```python
def max_path_sum(root):
    best = float("-inf")

    def down(node):
        nonlocal best
        if node is None:
            return 0
        left = max(down(node.left), 0)
        right = max(down(node.right), 0)
        best = max(best, node.val + left + right)   # bent here
        return node.val + max(left, right)          # straight, for the parent

    down(root)
    return best
```
@followup Tree diameter and longest equal-value path use the same trick: return one value, record another.
### Save and load a tree | Hard | Preorder with markers
Turn a binary tree into text and back.
@hint Preorder alone is not enough. What extra information shows where a branch ends?
@approach Write a marker for each missing child. When reading, take the next item: it is the node, followed by its whole left side, then its whole right side.
@cost Time O(n), space O(n).
```python
def serialize(root):
    out = []
    def walk(node):
        if node is None:
            out.append("#")
            return
        out.append(str(node.val))
        walk(node.left)
        walk(node.right)
    walk(root)
    return ",".join(out)

def deserialize(text):
    items = iter(text.split(","))
    def build():
        item = next(items)
        if item == "#":
            return None
        node = TreeNode(int(item))
        node.left = build()
        node.right = build()
        return node
    return build()
```
@followup In a real system, add a version number to the format, limit size and depth, and never trust the input.

## Q&A
? When do you choose a balanced BST over a hash map?
When order matters: ranges, next larger key, smallest key, or sorted output. Also when you need a guaranteed O(log n) worst case.
? How do you delete a node with two children from a BST?
Find its inorder successor, which is the smallest node in the right subtree. Copy its value into the node, then delete the successor. The successor has at most one child, so that step is easy.
? Can you rebuild a tree from preorder and inorder walks?
Yes, if all values are different. The first preorder item is the root. Its position in the inorder list splits left from right. Repeat, using a map of positions to make it O(n).
? How do you find the k-th smallest item, and what if it is asked often?
Walk inorder and stop at k: O(h + k). If asked often, store the subtree size in each node. Then you can choose left or right directly, in O(h).
? BFS or DFS on a tree: how do you choose?
BFS for shortest depth or level views, with memory up to the widest level. DFS for path or subtree questions, with memory equal to the height.

## Quiz
? What does an inorder walk of a BST produce?
* The values in sorted order
- The values level by level
- The root first
- The leaves first
= Left is smaller and right is larger, so left, node, right is increasing.
? You insert the keys 1 to n in order into a plain BST. What is the total cost?
* O(n^2)
- O(n log n)
- O(n)
- O(log n)
= Each new key walks the whole line to the end: 0 + 1 + 2 + ... + (n-1).
