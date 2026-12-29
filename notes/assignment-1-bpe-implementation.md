# Assignment 1: BPE implementation

## Pre-tokenization

### 1. Chunk boundaries

- `file.seek(0, os.SEEK_END)` jumps to the end, `file.tell()` gives the position = file size. Instant, the OS already knows the size.
- Open with `"rb"`, so positions are byte counts.
- Boundaries start as even guesses (`file_size // num_chunks`), then each moves forward to the next `<|endoftext|>`.
- Cut only there: no pre-token crosses it, so the counts don't change. A cut inside `newest` would count `new` and `est`.
- Can return fewer chunks than asked, when two guesses land in the same story.
- `tinystories_sample.txt`, 4 chunks → `[0, 1412, 1940, 3780, 3794]`. The last chunk is just `<|endoftext|>\n`, 14 bytes.

### 2. Splitting on special tokens

- `|` in a regex means "or". Unescaped, `<|endoftext|>` means `<` or `endoftext` or `>`.
- Before escaping, chunk 0 counted `'|': 2`.
- `re.escape` → `<\|endoftext\|>`. Escape each token, then join with `|`.
- My first try reassigned the loop variable: `t = re.escape(t)`. The list didn't change.

> ❓ **Why didn't `t = re.escape(t)` inside the loop change the list?** (open)

- `re.split("", "abc")` → `['', 'a', 'b', 'c', '']`. Not a problem: training always has `<|endoftext|>`.

### 3. Pre-tokenizing and counting

- `import regex as re`. The built-in `re` fails with `bad escape \p`, it doesn't know `\p{L}`.
- `finditer`, not `findall`: same pass, but `findall` keeps every pre-token in a list, about 500 million for TinyStories.
- `finditer` gives match objects, `.group()` gives the text. On the iterator itself: `'_regex.Scanner' object has no attribute 'group'`.
- An iterator works once. After `list(it)`, a loop over `it` gets nothing.
- `'\n'` is its own pre-token: only a space can go before a word.
- Count strings, convert to bytes once at the end.

### 4. Parallel

- Workers get the path, not an open file: an open file can't be pickled.
- `with open(...)` closes the file when the indented block ends → `ValueError: seek of closed file`.
- `pool.map` with `repeat(path)` and `repeat(special_tokens)` for what's the same for every chunk.
- Each worker returns its own dict, `Counter.update` adds them. No shared dict, no race condition.

> ❓ **Why does the usage code need `if __name__ == "__main__":`?** (open)

### 5. Timing and profiling

- Validation file: 22,502,601 bytes, `text.count("<|endoftext|>")` → 27,630 stories, about 814 bytes each. I guessed 25,500, then 40,000.
- `.count()` also counts inside longer words: `"low low lower".count("low")` → 3. Fine for `<|endoftext|>`, it's never part of a word.
- Timed with `time.perf_counter()` around just the call: 1 process 1.46 s, 4 processes 0.48 s. I guessed 15 min and 2.5 min, about 600× too high.
- 3× faster, not 4×: every worker starts a fresh Python, imports everything and pickles its dict back. That fixed cost shows when the real work is only 0.5 s.
- 10 chunks, 4 workers: the chunks wait in a queue, a worker takes the next one when it's done. `pool.map` still returns results in chunk order.
- `pool.map`'s `chunksize` is something else: how many tasks a worker takes at once.
- cProfile records every call, so millions of tiny calls slow it down a lot, and it only sees the main process.
- py-spy samples instead, barely slows the program, and follows workers with `--subprocesses`. Needs `sudo` on a Mac.
- `sudo ~/.local/bin/py-spy record -o profile.svg --rate 500 -- .venv/bin/python cs336_basics/pretokenization_time.py`

**Reading a flame graph**

- Width = time. Hover shows samples, samples / rate = seconds. 734 samples at 500/s = 1.47 s, same as the timer.
- The bar on top is what the bar below calls. Colours mean nothing.
- Percentages are of all threads in all processes, waiting ones too.
- With the pool, most of the graph is waiting (`wait`, `select`). Profile without the pool first.
- Same function, different lines: py-spy splits `pre_tokenize` by line number.

**Result, without the pool**

- Line 19, `re.finditer` finding pre-tokens: 447 samples, 0.89 s, 2/3 of the time.
- Line 20, `counts[i.group()] += 1`: 218 samples, 0.44 s, 1/3.
- Nothing on top of line 19: the regex runs in C, py-spy only sees Python, so the time lands on the line that called it.
- The regex can't be made faster from Python, so the fix is running it on more cores.

## BPE merges

Plan: correct and slow first on the toy corpus, then the real function and tests, then fast. The slow version stays as the reference: the fast one must give the same merges.

### 1. Words → tuples of bytes

- `tuple("low".encode("utf-8"))` → `(108, 111, 119)`. Looping over bytes gives ints, not bytes.
- `b"low"[0]` → `108`, but `b"low"[0:1]` → `b'l'`.
- `bytes([108])` → `b'l'`: the list says "a bytes object holding these values". `bytes(108)` would give 108 zero bytes.
- `{"low": 5}` → `{(b'l', b'o', b'w'): 5}`. Runs once, on the unique words only.

### 2. Counting pairs

- Each word adds its own count to every pair in it: `newest` ×6 gives `(e, s)` +6.
- `range(len(word) - 1)`: `low` gives `l o` and `o w`. With `len(word)`, `word[i+1]` runs past the end.
- Toy corpus: 11 pairs, `e s` 9, `s t` 9, `w e` 8, `l o` 7, `o w` 7.

### 3. Picking the winner

- `max(pairs, key=lambda p: (pairs[p], p))`: for each pair, compare `(count, pair)`.
- Tuples compare element by element: the count first, the pair only on a tie.
- `(9, (b'e', b's'))` vs `(9, (b's', b't'))`: same count, `s` > `e`, so `s t` wins.
- Without `p` in the key, `max` returns the first pair with 9, `e s`: wrong.
- Not `most_common()[0]`: on a tie it keeps insertion order, and `e s` came first.
- Not sorting: `max` is one pass, about 100,000 comparisons for 100,000 pairs. Sorting is about 1.7 million, every merge, to use one entry.
- A plain dict has no order, so finding the max means looking at every pair. A heap keeps the max on top, but updating counts inside it is fiddly. Only if the profiler says `max` is slow.

### 4. Merging the pair

- Tuples can't change, so build a new list and turn it into a tuple.
- `while`, not `for`: on a match I move 2, otherwise 1. A `for` loop always moves 1.
- `i < len(k) - 1` before looking at `k[i+1]`: the last piece has no neighbour.
- Moving 2 after a match: `(a, a, a)` with `(a, a)` → `(aa, a)`, not `(aa, aa)`.
- `b's' + b't'` → `b'st'`.
- `list(d.items())` to add and remove keys while looping. Changing a dict's size while looping over it directly is a `RuntimeError`.
- After merging `s t`: `(n,e,w,e,st): 6`, `(w,i,d,e,st): 3`. Only 3 of 11 pair counts changed: `e s` and `s t` gone, `e st` 9 new.

### 5. The loop

- One round: count the pairs → pick the winner → write it down → merge it in every word.
- `count_pairs` moved out of `merge_pairs`, which now returns only the words. The loop recounts at the start of every round: that's what makes this the slow version.
- `merges` is a list of pairs, not a dict: the order matters, the tokenizer applies them in that order.
- Toy, 6 merges: `s t`, `e st`, `o w`, `l ow`, `w est`, `n e`. Same as the handout.

### 6. Stopping early

- A word of one piece has no pairs: `range(0, len(k)-1)` is `range(0, 0)`.
- Once every word is one piece, `count_pairs` returns `{}`, and `max` on it fails: `ValueError: max() arg is an empty sequence`.
- Check between counting and picking: `if not pairs: break`. The `return` after the loop still runs.
- Toy, 100 asked: stops after 12, every word one piece (`low`, `lower`, `widest`, `newest`).
- The tie rule at work: `w i`, `i d` and `d est` all at 3 → `w i`, the highest first byte.

### 7. The vocab

- `dict[int, bytes]`, not a list: the test calls `vocab.keys()`.
- IDs 0 to 255 → `bytes([i])`, then each special token `.encode("utf-8")`, then each merge `a + b`. Next free ID = `len(vocab)`.
- Number of merges = `vocab_size - 256 - len(special_tokens)`. 500 → 243.
- The test compares only the sets of IDs and bytes, so where the special token goes doesn't matter. The IDs must have no gaps.
- Adding to the vocab inside the function changes the dict that was passed in, there's no copy: `len(initial_vocab)` is 263 afterwards, not 257.

### 8. The real function and the tests

- Pre-tokenize the file → starting vocab → merges. Called from `run_train_bpe` in `tests/adapters.py`.
- The argument order differs: `run_train_bpe(input_path, vocab_size, special_tokens)`, mine is `(filepath, special_tokens, vocab_size)`.
- Toy check on a file first: one word per story, separated by `<|endoftext|>`, no spaces. With spaces the regex gives ` low`, and the merges differ from the handout's.
- `corpus.en` has no `<|endoftext|>`, so it's one chunk: nothing runs in parallel.
- `corpus.en`, 243 merges, 1.03 s. All 3 BPE training tests pass: 3 of 46.

### 9. TinyStories train, slow version

- 2.2 GB, vocab 10,000 → 9,743 merges. I guessed 10 minutes.
- Pre-tokenization 49 s. Only 59,933 unique words: the stories keep reusing simple words.
- Merging 385 s: 4.7 s per 100 merges at the start, 3.4 s at the end, as words have fewer pieces.
- Total 434.6 s, about 7 min 15 s. Handout limit 30 min, hint under 2 min.
- Longest token: `b' accomplishment'`.
- Every merge goes over all 59,933 words, but only a few pair counts change. OpenWebText has many more unique words and 31,743 merges, limit 12 hours: that needs the fast version.
