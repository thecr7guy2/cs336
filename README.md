# CS336, start to finish

Working through Stanford's [CS336: Language Modeling from Scratch](https://cs336.stanford.edu/) (Spring 2026), started on Dec 23, 2026.
Every part of a language model gets built by hand: the tokenizer, the Transformer, the optimizer and the training loop, then systems,
scaling, data and alignment.

## Progress

**Assignment 1 (basics): 26 of 46 tests passing.**

| part | tests | status |
|---|---|---|
| BPE training | 3 | ✅ done |
| Tokenizer: encode and decode | 23 | ✅ done (2 memory tests run on Linux only) |
| Linear, Embedding | 2 | next |
| RMSNorm, SiLU, SwiGLU | 3 | |
| RoPE | 1 | |
| Softmax, attention, multi-head attention | 5 | |
| Transformer block and full model | 3 | |
| Cross-entropy | 1 | |
| AdamW, cosine schedule, gradient clipping | 3 | |
| Batches and checkpoints | 2 | |

The count only moves through `tools/score.py`, which runs the real test suite.

## Results so far

BPE tokenizer trained on TinyStories (2.2 GB of text, vocabulary 10,000):

| version | total time | merging |
|---|---|---|
| slow: recount every pair after each merge | 7 min 15 s | about 385 s |
| fast: update only the words that contain the merged pair | **72 s** | about 23 s |

Both versions produce exactly the same 9,743 merges.

The fast version on the OpenWebText sample (11 GB, vocabulary 32,000): 4 h 24 min, peak memory 8.3 GB, almost all of it in
the merges, on one core.

Things that surprised me along the way:

- 2.2 GB of stories has only 59,933 unique words. BPE loops over those, not over the text.
- The pre-tokenization regex takes about two thirds of pre-tokenization time. It runs in C, so the fix is more cores, not faster Python.
- My first fast version updated only the neighbours of each merge. Words with the pair twice in a row, like `stst` or `aaaa`, broke it.
  Taking away the old word's pair counts and adding the new word's was simpler and correct by construction.
- The longest TinyStories token is ` accomplishment`.

## What's here

```
a1-basics/            Assignment 1: Stanford's starter code and tests
  cs336_basics/       my implementation
    pretokenization.py   parallel pre-tokenization, split at <|endoftext|>
    train_bpe_slow.py    the reference version: simple, used to check the fast one
    train_bpe.py         the fast version
    tokenizer.py         encode and decode with the trained merges
notes/                notes per assignment, in the order things were built
dashboard/            source of my progress page
tools/score.py        runs the tests and updates the scoreboard
recall.md             rebuild-from-memory schedule (1, 3, 10 and 30 days)
```

## Running it

Needs [uv](https://github.com/astral-sh/uv).

```sh
cd a1-basics
uv run pytest tests/test_train_bpe.py      # the BPE tests
uv run pytest tests/test_tokenizer.py      # the tokenizer tests
uv run pytest                              # everything (most still fail: not built yet)
```

The datasets go in `a1-basics/data/`. The download commands are in [a1-basics/README.md](a1-basics/README.md).

## How I work

- I write all the assignment code myself.
- Claude acts as a tutor under [Stanford's AI policy for the course](a1-basics/CLAUDE.md): it explains ideas, asks questions,
  reviews my code and runs checks, but writes no assignment code or pseudocode. The working rules are in [CLAUDE.md](CLAUDE.md).
- Every important idea gets rebuilt from a blank page 1, 3, 10 and 30 days after I first learn it.
- A slow, obviously correct version comes first. The fast one has to match it exactly.

## Credits

Course, handouts, starter code and tests: Stanford CS336, MIT licensed ([a1-basics/LICENSE](a1-basics/LICENSE)).
The tutoring skill in `.claude/skills/socratic-tutor` is from Jane Street, unmodified, with its license.
