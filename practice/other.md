=== Sum of a list
js
function total(nums) {
  let result = 0;
  for (const x of nums) result += x;
  return result;
}
cpp
int total(const vector<int>& nums) {
    int result = 0;
    for (int x : nums) result += x;
    return result;
}
=== Count a letter
js
function countLetter(text, letter) {
  let count = 0;
  for (const ch of text) if (ch === letter) count++;
  return count;
}
cpp
int countLetter(const string& text, const string& letter) {
    int count = 0;
    for (char ch : text)
        if (ch == letter[0]) count++;
    return count;
}
=== Fizz and buzz
js
function fizzBuzz(n) {
  const out = [];
  for (let x = 1; x <= n; x++) {
    if (x % 15 === 0) out.push("FizzBuzz");
    else if (x % 3 === 0) out.push("Fizz");
    else if (x % 5 === 0) out.push("Buzz");
    else out.push(String(x));
  }
  return out;
}
cpp
vector<string> fizzBuzz(int n) {
    vector<string> out;
    for (int x = 1; x <= n; x++) {
        if (x % 15 == 0) out.push_back("FizzBuzz");
        else if (x % 3 == 0) out.push_back("Fizz");
        else if (x % 5 == 0) out.push_back("Buzz");
        else out.push_back(to_string(x));
    }
    return out;
}
=== Is there a duplicate?
js
function hasDuplicate(nums) {
  const seen = new Set();
  for (const x of nums) {
    if (seen.has(x)) return true;
    seen.add(x);
  }
  return false;
}
cpp
bool hasDuplicate(const vector<int>& nums) {
    unordered_set<int> seen;
    for (int x : nums)
        if (!seen.insert(x).second) return true;
    return false;
}
=== Move zeros to the end
js
function moveZeros(nums) {
  let write = 0;
  for (let read = 0; read < nums.length; read++) {
    if (nums[read] !== 0) {
      [nums[write], nums[read]] = [nums[read], nums[write]];
      write++;
    }
  }
  return nums;
}
cpp
vector<int> moveZeros(vector<int> nums) {
    size_t write = 0;
    for (size_t read = 0; read < nums.size(); read++)
        if (nums[read] != 0) swap(nums[write++], nums[read]);
    return nums;
}
=== Maximum subarray
js
function maxSubarray(nums) {
  let best = nums[0], here = nums[0];
  for (let i = 1; i < nums.length; i++) {
    here = Math.max(nums[i], here + nums[i]);
    best = Math.max(best, here);
  }
  return best;
}
cpp
int maxSubarray(const vector<int>& nums) {
    int best = nums[0], here = nums[0];
    for (size_t i = 1; i < nums.size(); i++) {
        here = max(nums[i], here + nums[i]);
        best = max(best, here);
    }
    return best;
}
=== Same letters?
js
function sameLetters(a, b) {
  if (a.length !== b.length) return false;
  const count = new Map();
  for (const ch of a) count.set(ch, (count.get(ch) ?? 0) + 1);
  for (const ch of b) {
    if (!count.get(ch)) return false;
    count.set(ch, count.get(ch) - 1);
  }
  return true;
}
cpp
bool sameLetters(const string& a, const string& b) {
    if (a.size() != b.size()) return false;
    unordered_map<char, int> count;
    for (char ch : a) count[ch]++;
    for (char ch : b)
        if (count[ch]-- == 0) return false;
    return true;
}
=== Which number is missing?
js
function missingNumber(nums) {
  const n = nums.length;
  return n * (n + 1) / 2 - nums.reduce((a, b) => a + b, 0);
}
cpp
int missingNumber(const vector<int>& nums) {
    long long n = nums.size(), sum = n * (n + 1) / 2;
    for (int x : nums) sum -= x;
    return sum;
}
=== Longest consecutive run
js
function longestConsecutive(nums) {
  const values = new Set(nums);
  let best = 0;
  for (const x of values) {
    if (values.has(x - 1)) continue;
    let end = x;
    while (values.has(end + 1)) end++;
    best = Math.max(best, end - x + 1);
  }
  return best;
}
cpp
int longestConsecutive(const vector<int>& nums) {
    unordered_set<int> values(nums.begin(), nums.end());
    int best = 0;
    for (int x : values) {
        if (values.count(x - 1)) continue;
        int end = x;
        while (values.count(end + 1)) end++;
        best = max(best, end - x + 1);
    }
    return best;
}
=== Typing with a delete key
js
function typed(text) {
  const stack = [];
  for (const ch of text) {
    if (ch !== "#") stack.push(ch);
    else stack.pop();
  }
  return stack.join("");
}
cpp
string typed(const string& text) {
    string stack;
    for (char ch : text) {
        if (ch != '#') stack.push_back(ch);
        else if (!stack.empty()) stack.pop_back();
    }
    return stack;
}
=== Valid brackets
js
function validBrackets(s) {
  const open = {")": "(", "]": "[", "}": "{"}, stack = [];
  for (const ch of s) {
    if (!(ch in open)) stack.push(ch);
    else if (stack.pop() !== open[ch]) return false;
  }
  return stack.length === 0;
}
cpp
bool validBrackets(const string& s) {
    unordered_map<char, char> open = {{')', '('}, {']', '['}, {'}', '{'}};
    vector<char> stack;
    for (char ch : s) {
        if (!open.count(ch)) {
            stack.push_back(ch);
        } else {
            if (stack.empty() || stack.back() != open[ch]) return false;
            stack.pop_back();
        }
    }
    return stack.empty();
}
=== Smash the heaviest stones
js
// JavaScript has no built-in heap. For short lists, sorting again is fine.
function lastStone(stones) {
  const a = [...stones];
  while (a.length > 1) {
    a.sort((x, y) => x - y);
    const d = a.pop() - a.pop();
    if (d) a.push(d);
  }
  return a[0] ?? 0;
}
cpp
int lastStone(const vector<int>& stones) {
    priority_queue<int> heap(stones.begin(), stones.end());
    while (heap.size() > 1) {
        int a = heap.top(); heap.pop();
        int b = heap.top(); heap.pop();
        if (a != b) heap.push(a - b);
    }
    return heap.empty() ? 0 : heap.top();
}
=== Running total
js
function runningTotal(nums) {
  let total = 0;
  return nums.map(x => total += x);
}
cpp
vector<int> runningTotal(vector<int> nums) {
    partial_sum(nums.begin(), nums.end(), nums.begin());
    return nums;
}
=== Reverse a list in place
js
function reverse(items) {
  let left = 0, right = items.length - 1;
  while (left < right) {
    [items[left], items[right]] = [items[right], items[left]];
    left++;
    right--;
  }
  return items;
}
cpp
vector<int> reverse(vector<int> items) {
    int left = 0, right = (int)items.size() - 1;
    while (left < right) swap(items[left++], items[right--]);
    return items;
}
=== Best k days in a row
js
function bestDays(nums, k) {
  let window = 0;
  for (let i = 0; i < k; i++) window += nums[i];
  let best = window;
  for (let i = k; i < nums.length; i++) {
    window += nums[i] - nums[i - k];
    best = Math.max(best, window);
  }
  return best;
}
cpp
int bestDays(const vector<int>& nums, int k) {
    int window = accumulate(nums.begin(), nums.begin() + k, 0), best = window;
    for (size_t i = k; i < nums.size(); i++) {
        window += nums[i] - nums[i - k];
        best = max(best, window);
    }
    return best;
}
=== Longest substring without repeats
js
function longestUnique(s) {
  const last = new Map();
  let start = 0, best = 0;
  for (let i = 0; i < s.length; i++) {
    if (last.has(s[i])) start = Math.max(start, last.get(s[i]) + 1);
    last.set(s[i], i);
    best = Math.max(best, i - start + 1);
  }
  return best;
}
cpp
int longestUnique(const string& s) {
    unordered_map<char, int> last;
    int start = 0, best = 0;
    for (int i = 0; i < (int)s.size(); i++) {
        if (last.count(s[i])) start = max(start, last[s[i]] + 1);
        last[s[i]] = i;
        best = max(best, i - start + 1);
    }
    return best;
}
=== Next larger number
js
function nextLarger(nums) {
  const out = nums.map(() => -1), waiting = [];
  nums.forEach((x, i) => {
    while (waiting.length && nums[waiting.at(-1)] < x) out[waiting.pop()] = x;
    waiting.push(i);
  });
  return out;
}
cpp
vector<int> nextLarger(const vector<int>& nums) {
    vector<int> out(nums.size(), -1), waiting;
    for (int i = 0; i < (int)nums.size(); i++) {
        while (!waiting.empty() && nums[waiting.back()] < nums[i]) {
            out[waiting.back()] = nums[i];
            waiting.pop_back();
        }
        waiting.push_back(i);
    }
    return out;
}
=== Find a number
js
function find(nums, x) {
  let low = 0, high = nums.length - 1;
  while (low <= high) {
    const mid = (low + high) >> 1;
    if (nums[mid] === x) return mid;
    if (nums[mid] < x) low = mid + 1;
    else high = mid - 1;
  }
  return -1;
}
cpp
int find(const vector<int>& nums, int x) {
    int low = 0, high = (int)nums.size() - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;
        if (nums[mid] == x) return mid;
        if (nums[mid] < x) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}
=== Where does it belong?
js
function insertPosition(nums, x) {
  let low = 0, high = nums.length;
  while (low < high) {
    const mid = (low + high) >> 1;
    if (nums[mid] < x) low = mid + 1;
    else high = mid;
  }
  return low;
}
cpp
int insertPosition(const vector<int>& nums, int x) {
    return lower_bound(nums.begin(), nums.end(), x) - nums.begin();
}
=== Insertion sort
js
function insertionSort(a) {
  for (let i = 1; i < a.length; i++) {
    const x = a[i];
    let j = i;
    while (j > 0 && a[j - 1] > x) {
      a[j] = a[j - 1];
      j--;
    }
    a[j] = x;
  }
  return a;
}
cpp
vector<int> insertionSort(vector<int> a) {
    for (int i = 1; i < (int)a.size(); i++) {
        int x = a[i], j = i;
        while (j > 0 && a[j - 1] > x) {
            a[j] = a[j - 1];
            j--;
        }
        a[j] = x;
    }
    return a;
}
=== Merge two sorted arrays
js
function merge(a, b) {
  const out = [];
  let i = 0, j = 0;
  while (i < a.length && j < b.length) out.push(a[i] <= b[j] ? a[i++] : b[j++]);
  return [...out, ...a.slice(i), ...b.slice(j)];
}
cpp
vector<int> merge(const vector<int>& a, const vector<int>& b) {
    vector<int> out;
    size_t i = 0, j = 0;
    while (i < a.size() || j < b.size()) {
        if (j == b.size() || (i < a.size() && a[i] <= b[j])) out.push_back(a[i++]);
        else out.push_back(b[j++]);
    }
    return out;
}
=== All subsets
js
function subsets(nums) {
  const out = [], chosen = [];
  const choose = i => {
    if (i === nums.length) { out.push([...chosen]); return; }
    choose(i + 1);              // leave it out
    chosen.push(nums[i]);
    choose(i + 1);              // take it
    chosen.pop();
  };
  choose(0);
  return out;
}
cpp
vector<vector<int>> subsets(const vector<int>& nums) {
    vector<vector<int>> out;
    vector<int> chosen;
    function<void(size_t)> choose = [&](size_t i) {
        if (i == nums.size()) { out.push_back(chosen); return; }
        choose(i + 1);              // leave it out
        chosen.push_back(nums[i]);
        choose(i + 1);              // take it
        chosen.pop_back();
    };
    choose(0);
    return out;
}
=== Climb the stairs
js
function climb(n) {
  let before = 0, now = 1;
  for (let i = 0; i < n; i++) [before, now] = [now, before + now];
  return now;
}
cpp
int climb(int n) {
    int before = 0, now = 1;
    for (int i = 0; i < n; i++) {
        int next = before + now;
        before = now;
        now = next;
    }
    return now;
}
=== Coin change
js
function coinChange(coins, amount) {
  const best = Array(amount + 1).fill(Infinity);
  best[0] = 0;
  for (let a = 1; a <= amount; a++)
    for (const c of coins)
      if (c <= a) best[a] = Math.min(best[a], best[a - c] + 1);
  return best[amount] === Infinity ? -1 : best[amount];
}
cpp
int coinChange(const vector<int>& coins, int amount) {
    vector<int> best(amount + 1, amount + 1);
    best[0] = 0;
    for (int a = 1; a <= amount; a++)
        for (int c : coins)
            if (c <= a) best[a] = min(best[a], best[a - c] + 1);
    return best[amount] > amount ? -1 : best[amount];
}
=== Is it a power of two?
js
function isPowerOfTwo(n) {
  return n > 0 && (n & (n - 1)) === 0;    // for numbers below 2^31
}
cpp
bool isPowerOfTwo(int n) {
    return n > 0 && (n & (n - 1)) == 0;
}
=== Largest common divisor
js
function gcd(a, b) {
  while (b) [a, b] = [b, a % b];
  return a;
}
cpp
int gcd(int a, int b) {
    while (b) {
        int rest = a % b;
        a = b;
        b = rest;
    }
    return a;
}
