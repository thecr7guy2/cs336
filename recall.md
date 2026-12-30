# Rebuild from memory

| idea | learned | +1 day | +3 | +10 | +30 |
|---|---|---|---|---|---|
| BPE training: start to stop, why pre-tokenize, the tie rule | 2026-12-23 | 2026-12-24 | 2026-12-26 | 2027-01-02 | 2027-01-22 |
| BPE fast version: the three dicts, what changes per merge | 2026-12-29 | 2026-12-30 | 2027-01-01 | 2027-01-08 | 2027-01-28 |
| Tokenizer: encode (special split, pre-tokenize, lowest-rank merges, ids) and decode (join bytes, then decode) | 2026-12-30 | 2026-12-31 | 2027-01-02 | 2027-01-09 | 2027-01-29 |

Rebuilds done: BPE training on 2026-12-25 and 2026-12-28 (order right; start vocab, what repeats and the number of merges only on follow-up).
BPE fast version, 2026-12-29 at /done: order right (winner's words from pair2words, then freq dict, counts, lookup in one loop). Missing: how
counts change (minus count for each old pair, plus count for each new pair, delete at 0) and how the lookup changes. Restarted at 1 day (built in full today).

## Skill map (socratic-tutor), BPE training, 2026-12-29

    algorithm start to stop      3/5  needed prompts for start vocab and the stop rule
    pre-tokenization             2/5  mixed up pairs and pre-tokens; needed the answer for pairs across cuts
    counting pairs, tie rule     4/5  counts and ties right, in code and by hand
    merging a pair               3/5  first count looked at one row only (l o is 7, not 5)
    vocab and special tokens     4/5  243 merges for vocab 500, unprompted
    making it fast               3/5  built F1 to F5, same merges as slow, 72 s on TinyStories; at /done could not say how counts change

Misconceptions to re-test: a pair's count is over all words, not one; without pre-tokenization pairs cross word boundaries (`of_the`);
`{k}` is a set, not a dict.

Misconceptions from 2026-12-29: in Python, `and` checks left to right, so the length check must come before `i[j+1]`; after a match
the next position is j+2 (aaa with (a,a) merges once); a plain dict needs `key in d` before reading, a Counter does not.

Misconceptions from 2026-12-30 (tokenizer), re-ask later: decode uses vocab (id -> bytes), encode uses reverse vocab (bytes -> id);
why `.encode("utf-8")` before the loop (str has no bytes, looping over a str gives characters, `bytes(['t'])` crashes; `'t' != b't'`);
why bytes at all (256 start tokens cover any text, nothing unknown); merges applied in training order (`the` with (h,e) before (t,h) -> [t, he]).
merges is a list of pairs (tuples), not a dict: no .items(), use enumerate for index + pair.
Repeat (Dec 29 and 30): read i+1 only after the length check; a 2-tuple pair is read with [0] and [1], not [i].
decode: join all bytes first, then .decode once; decoding token by token turns a multi-byte character (emoji = 4 bytes) into ����. Also: do not overwrite the caller's list.

Tokenizer, 2026-12-30 at /done: recall not done (Sai tired). Ask "how does encode turn 'the cat' into ids" first thing on Dec 31.
Fast-version rebuild due Dec 30 not done; still due.
