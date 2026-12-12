META = {
    "title": "The Interview Drills",
    "chapter": 14,
    "kind": "case",
    "concepts": ["coding interviews", "Big-O", "hash maps", "sliding window", "sorting",
                 "recursion", "edge cases"],
    "story": (
        "The final interview at the agency is a live coding round. Seven short problems, the "
        "same ones that appear, in one form or another, in almost every data science "
        "interview. None is hard. What interviewers watch is HOW you get there: clarify the "
        "question, try a small example, get something correct, then make it fast, and never "
        "forget the empty input."
    ),
    "predict": {
        "code": "# Checking 'is x in my_list?' for a list of n items takes about n steps.\n# Checking 'is x in my_set?' takes about how many steps, for any n?\n# (1 / n)",
        "answer": "1",
        "explain": (
            "A set (or dict) jumps straight to where x would be stored: about ONE step no matter "
            "how big it is. That is O(1), against O(n) for a list. Swapping a list lookup inside "
            "a loop for a set or dict lookup is the single most common interview speed-up, "
            "turning O(n squared) into O(n)."
        ),
    },
    "hints": [
        "two_sum: one pass with a dict seen = {value: index}; for each j, x: if target - x is in "
        "seen, return (seen[target - x], j); otherwise remember x (if it is not already there). "
        "top_k_frequent: count, then sorted(counts, key=lambda w: (-counts[w], w))[:k]. "
        "moving_average: [sum(nums[i:i + window]) / window for i in range(len(nums) - window + 1)].",
        "merge_intervals: sort by start; for each interval, if it starts at or before the last "
        "merged one's end, stretch that end to the max; otherwise start a new one. is_anagram: "
        "compare sorted(a.replace(\" \", \"\").lower()) with the same for b. first_unique: count, "
        "then the first character whose count is 1. flatten: for each item, extend with "
        "flatten(item) if it is a list, otherwise append it.",
    ],
    "variants": [
        {"id": "counter", "label": "Use collections.Counter for the counting problems",
         "require": ["Counter("], "bonus": 10,
         "hint": "Counter(words) counts in one call, and Counter(a) == Counter(b) is an anagram test "
                 "that runs in O(n) rather than sorting's O(n log n).",
         "example": '''
from collections import Counter


def two_sum(nums, target):
    seen = {}
    for j, x in enumerate(nums):
        if target - x in seen:
            return (seen[target - x], j)
        seen.setdefault(x, j)
    return None


def top_k_frequent(words, k):
    counts = Counter(words)
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]


def moving_average(nums, window):
    return [sum(nums[i:i + window]) / window for i in range(len(nums) - window + 1)]


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(iv) for iv in merged]


def is_anagram(a, b):
    def clean(s):
        return Counter(s.replace(" ", "").lower())
    return clean(a) == clean(b)


def first_unique(s):
    counts = Counter(s)
    for ch in s:
        if counts[ch] == 1:
            return ch
    return ""


def flatten(nested):
    out = []
    for item in nested:
        if isinstance(item, list):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out
'''},
        {"id": "sliding_window", "label": "Make moving_average O(n) with a running sum",
         "require": ["-="], "bonus": 15,
         "hint": "Keep a running window_sum: add the new number, and once the window is full subtract "
                 "the one falling out (window_sum -= nums[i - window]). Each number is touched twice "
                 "instead of `window` times.",
         "example": '''
def two_sum(nums, target):
    seen = {}
    for j, x in enumerate(nums):
        if target - x in seen:
            return (seen[target - x], j)
        seen.setdefault(x, j)
    return None


def top_k_frequent(words, k):
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]


def moving_average(nums, window):
    out = []
    window_sum = 0
    for i, x in enumerate(nums):
        window_sum += x
        if i >= window:
            window_sum -= nums[i - window]
        if i >= window - 1:
            out.append(window_sum / window)
    return out


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(iv) for iv in merged]


def is_anagram(a, b):
    return sorted(a.replace(" ", "").lower()) == sorted(b.replace(" ", "").lower())


def first_unique(s):
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    for ch in s:
        if counts[ch] == 1:
            return ch
    return ""


def flatten(nested):
    out = []
    for item in nested:
        if isinstance(item, list):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out
'''},
        {"id": "iterative_flatten", "label": "Flatten without recursion, using an explicit stack",
         "require": [".pop()"], "forbid": ["flatten(item)"], "bonus": 15,
         "hint": "stack = [iter(nested)]; while stack: take the next item from the top iterator; push "
                 "iter(item) for a list, append anything else; pop the iterator when it is exhausted. "
                 "Recursion IS a hidden stack. This makes it visible, and never hits Python's recursion limit.",
         "example": '''
def two_sum(nums, target):
    seen = {}
    for j, x in enumerate(nums):
        if target - x in seen:
            return (seen[target - x], j)
        seen.setdefault(x, j)
    return None


def top_k_frequent(words, k):
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]


def moving_average(nums, window):
    return [sum(nums[i:i + window]) / window for i in range(len(nums) - window + 1)]


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(iv) for iv in merged]


def is_anagram(a, b):
    return sorted(a.replace(" ", "").lower()) == sorted(b.replace(" ", "").lower())


def first_unique(s):
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    for ch in s:
        if counts[ch] == 1:
            return ch
    return ""


def flatten(nested):
    out = []
    stack = [iter(nested)]
    while stack:
        try:
            item = next(stack[-1])
        except StopIteration:
            stack.pop()
            continue
        if isinstance(item, list):
            stack.append(iter(item))
        else:
            out.append(item)
    return out
'''},
    ],
    "review": [
        {"q": "What does O(n) versus O(n squared) mean in plain words?",
         "a": "O(n): the work grows in step with the input (10x the data, 10x the time). O(n squared): 10x the data, 100x the time. Nested loops over the same data are the usual cause."},
        {"q": "What is the hash-map trick behind two_sum?",
         "a": "Remember what you have seen in a dict as you go, so 'have I seen the complement?' is one O(1) lookup instead of a second loop."},
        {"q": "What is a sliding window?",
         "a": "Keep a running total: add the element entering the window and subtract the one leaving, so each step costs O(1) instead of re-summing the whole window."},
        {"q": "What is recursion, and what must every recursive function have?",
         "a": "A function that calls itself on a smaller piece of the problem. It needs a base case that stops it, such as 'not a list, so just append it'."},
        {"q": "What should you do first in a coding interview, before writing code?",
         "a": "Restate the problem, ask about edge cases (empty input, duplicates, ties), and walk through a small example out loud."},
    ],
}

LESSON = """
LESSON 68 - Interview drills
============================

How to answer ANY coding question
---------------------------------
  1. CLARIFY: restate it. What about an empty input? Duplicates? Ties? Ask.
  2. EXAMPLE: walk through a small case by hand, out loud.
  3. CORRECT FIRST: get a simple version working, even if it is slow.
  4. THEN FAST: say its cost, then improve it.
  5. EDGES: test the empty input, a single item and ties before you say "done".

Interviewers care more about steps 1 and 5 than you would think.

Big-O: how work grows with the input
------------------------------------
    O(1)        the same work, whatever the size       dict / set lookup
    O(n)        one pass                               a single loop
    O(n log n)  sorting                                sorted()
    O(n^2)      a loop inside a loop over the same data    usually the thing to fix

    'x in a_list'   O(n): it checks every item
    'x in a_set'    O(1): it jumps straight there (Lesson 8)

The patterns behind most questions
----------------------------------
HASH MAP: "have I seen this before?" in O(1).
    two_sum: for each number, is (target - number) already in my dict? One pass
    instead of checking every pair.

COUNT, THEN SORT WITH A KEY (Lessons 7 and 12):
    top_k_frequent: sorted(counts, key=lambda w: (-counts[w], w)), with ties A to Z.

SLIDING WINDOW: never recompute what you can update.
    moving average: add the number entering, subtract the one leaving.

SORT FIRST, then one pass:
    merge_intervals: once sorted by start, overlapping intervals sit next to each other.

RECURSION: solve a smaller version of the same problem.
    flatten([1, [2, [3, 4]], 5]) -> [1, 2, 3, 4, 5]
    For each item: if it is a list, flatten IT (the same function, on a smaller
    piece) and add those; otherwise just add the item. Every recursive function
    needs a BASE CASE that stops it: here, "not a list".

YOUR CASE
---------
    two_sum(nums, target)       -> (i, j) with i < j and nums[i] + nums[j] == target, or None
    top_k_frequent(words, k)    -> the k most frequent words, ties alphabetical
    moving_average(nums, window)-> the average of every full window ([] if the window is too big)
    merge_intervals(intervals)  -> merged, sorted list of (start, end) tuples; touching ones merge
    is_anagram(a, b)            -> True if they use the same letters, ignoring case and spaces
    first_unique(s)             -> the first character that appears exactly once, else ""
    flatten(nested)             -> a flat list from lists nested to any depth
"""

SOLUTION = '''def two_sum(nums, target):
    seen = {}
    for j, x in enumerate(nums):
        if target - x in seen:
            return (seen[target - x], j)
        seen.setdefault(x, j)
    return None


def top_k_frequent(words, k):
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]


def moving_average(nums, window):
    return [sum(nums[i:i + window]) / window for i in range(len(nums) - window + 1)]


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(iv) for iv in merged]


def is_anagram(a, b):
    return sorted(a.replace(" ", "").lower()) == sorted(b.replace(" ", "").lower())


def first_unique(s):
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    for ch in s:
        if counts[ch] == 1:
            return ch
    return ""


def flatten(nested):
    out = []
    for item in nested:
        if isinstance(item, list):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out
'''


def check(m, t):
    import time

    ts = t.has(m, "two_sum")
    t.eq("two_sum", ts([2, 7, 11, 15], 9), (0, 1), "Return the two POSITIONS as a tuple (i, j).")
    t.eq("two_sum later pair", ts([3, 2, 4], 6), (1, 2), "3 + 3 would reuse one number: not allowed.")
    t.eq("two_sum with a repeated value", ts([3, 3], 6), (0, 1), "Two different positions holding the same value is fine.")
    t.eq("two_sum with no answer", ts([1, 2, 3], 100), None, "No pair adds up: return None.")
    t.eq("two_sum on an empty list", ts([], 5), None, "")
    big = list(range(20000))
    start = time.perf_counter()
    t.eq("two_sum on 20,000 numbers", ts(big, 39997), (19998, 19999), "")
    took = time.perf_counter() - start
    t.ok(f"two_sum must be O(n), one pass with a dict (took {took:.2f}s)", took < 0.5,
         "Checking every pair is O(n squared): far too slow. Remember what you have seen in a dict.")

    tk = t.has(m, "top_k_frequent")
    words = ["fraud", "theft", "fraud", "arson", "theft", "fraud", "burglary"]
    t.eq("top_k_frequent", tk(words, 2), ["fraud", "theft"], "Count, then sort by count, highest first.")
    t.eq("top_k_frequent ties are alphabetical", tk(words, 4), ["fraud", "theft", "arson", "burglary"],
         "arson and burglary both appear once: A to Z. Sort key: (-count, word).")
    t.eq("top_k_frequent on nothing", tk([], 3), [], "")

    ma = t.has(m, "moving_average")
    t.allclose("moving_average", ma([1, 2, 3, 4, 5], 2), [1.5, 2.5, 3.5, 4.5], tip="One average per FULL window.")
    t.allclose("moving_average window 3", ma([3, 6, 9, 12], 3), [6.0, 9.0])
    t.eq("moving_average window larger than the list", ma([1, 2], 5), [], "No full window: an empty list.")
    t.allclose("moving_average window 1", ma([4, 8], 1), [4.0, 8.0])

    mi = t.has(m, "merge_intervals")
    t.eq("merge_intervals", mi([(1, 3), (2, 6), (8, 10), (15, 18)]), [(1, 6), (8, 10), (15, 18)],
         "Sort by start, then merge whatever overlaps the last merged interval.")
    t.eq("merge_intervals unsorted input", mi([(8, 10), (1, 4), (2, 3)]), [(1, 4), (8, 10)],
         "(2, 3) sits entirely inside (1, 4): keep the larger end with max().")
    t.eq("merge_intervals touching", mi([(1, 3), (3, 5)]), [(1, 5)], "Touching intervals merge: start <= end.")
    t.eq("merge_intervals empty", mi([]), [], "")

    ia = t.has(m, "is_anagram")
    t.eq("is_anagram", ia("Listen", "Silent"), True, "Ignore case.")
    t.eq("is_anagram with spaces", ia("dormitory", "dirty room"), True, "Ignore spaces.")
    t.eq("is_anagram false", ia("abc", "abd"), False, "")
    t.eq("is_anagram different counts", ia("aab", "abb"), False, "The same letters, but in different amounts.")

    fu = t.has(m, "first_unique")
    t.eq("first_unique", fu("swiss"), "w", "s repeats; w is the first that appears exactly once.")
    t.eq("first_unique none", fu("aabb"), "", "Nothing appears once: return an empty string.")
    t.eq("first_unique empty", fu(""), "", "")

    fl = t.has(m, "flatten")
    t.eq("flatten", fl([1, [2, [3, 4]], 5]), [1, 2, 3, 4, 5], "If an item is a list, flatten IT too.")
    t.eq("flatten deep", fl([[[[["deep"]]]]]), ["deep"], "Any depth.")
    t.eq("flatten empty lists", fl([[], [1, []], []]), [1], "Empty lists contribute nothing.")
    t.eq("flatten keeps strings whole", fl(["ab", ["cd"]]), ["ab", "cd"],
         "Only LISTS are opened up; a string is a single item.")
