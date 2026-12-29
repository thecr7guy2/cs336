# Assignment 1: Basics

## 2.1 Unicode

- Unicode maps every character to an integer called a code point.
- Unicode 17.0 defines 159,801 characters across 172 scripts.
- Example: `s` → U+0073 (115 in decimal).
- `ord()`: character → code point. `ord("s")` → `115`
- `chr()`: code point → character. `chr(115)` → `"s"`

> ❓ **Why not map characters directly to integers?**
>
> Apparently that is all they do - Codepoint is a fancy way of saying number ! So all unicode does is convert a character into a number !

> ❓ **Why write U+0073 in hexadecimal instead of 115?** (open)

## 2.2 Unicode Encodings

- Computers store only bytes, so an encoding is the rule for turning a code point into bytes: character → integer → bytes.
- One byte has 2^8 = 256 possible values (0 to 255), because it has 8 bits and each is 0 or 1.
- UTF-8 stores each character as 1 to 4 bytes. Small code points take fewer bytes, and only the first 128 (ASCII) take one.

> ❓ **If a simple character fits in 1 byte, what does UTF-8 use the other 3 bytes for?**
>
> Nothing, they don't exist. UTF-8 uses up to 4 bytes, not always 4, and the next character starts right after.
>
> Example: `"h€"` → `104 | 226 130 172`, which is 1 byte for `h` and 3 for `€`.

- `.encode()`: string → bytes. `"€".encode("utf-8")` → `226 130 172`
- `.decode()`: bytes → string. It must use the same encoding that made the bytes.
- **Why the web needs it:** data is stored and sent as bytes, including web pages, but there was no single code for all languages. Unicode was created to be that shared code, and we have maintained it ever since.
- **Why LLMs need it:** training on a vocabulary of about 150,000 code points would be hard. Even ignoring the size, sparseness is a big problem: some characters are very rare, and some may never appear in the training data at all. UTF-8 bytes solve both, with only 256 values.

> ❓ **Why don't browsers just use `.decode()` to turn the bytes into a string and then display it?**
>
> They do the same thing: decode the bytes into a string, then draw it using a font. They also need to know which encoding was used, so web pages usually declare it, for example `<meta charset="utf-8">`. With the wrong one, `é` shows up as `Ã©`.

## 2.3 Subword Tokenization

- **Why not character or byte level?** It keeps the vocabulary small, but the long sequences really hurt us, which slows down training.
- Example: `the cat sat on the mat` is 6 tokens as words, but 22 as bytes.
- **Subword tokenization (BPE):** start with the 256 bytes and keep merging the most frequent pair of neighbours into a new token, until the vocabulary reaches the size we decided.
- Example: GPT-2 has 256 bytes + 50,000 merges + 1 special token = 50,257.

## 2.4 BPE Tokenizer Training

![The stages of BPE training](images/bpe-stages.png)

### 1. Vocabulary initialization

- Start with all 256 byte values, plus any special tokens.

### 2. Pre-tokenization

- **The easy idea:** count the pairs over the entire corpus, add the most frequent pair to the vocabulary, replace it everywhere, and repeat.
- **The problem:** every merge needs another full pass over the corpus. With a big corpus and many merges, that isn't feasible.
- **The fix:** go through the corpus once, split it into words (pre-tokens) and count each one. The merges then use these counts.
- Example: `low` appears 5 times, so `l o` gets +5 in one step instead of being found 5 times.
- The easiest pre-tokenization is splitting on whitespace. Modern tokenizers use a more complex split, based on a regex.

### 3. BPE merges

- Each pre-token is represented as UTF-8 bytes.
- Find the pair with the highest frequency and add it to the vocabulary.
- Wherever those two were next to each other, they are now a single token.
- **Tie:** take the lexicographically greater pair. `s t` beats `e s`, because `s` comes after `e`.
- Repeat until the vocabulary reaches the size we decided.

> 🧩 **Worked example**
>
> **The corpus**
>
> ```
> low low low low low
> lower lower widest widest widest
> newest newest newest newest newest newest
> ```
>
> **Start:** 256 bytes + 1 special token = **257**
>
> **Pre-tokenize on whitespace:** `{low: 5, lower: 2, widest: 3, newest: 6}`
>
> **Merge 1: count the pairs**
>
> | Pair | Where it comes from | Count |
> |---|---|---|
> | **`s t`** (wins the tie) | widest 3 + newest 6 | **9** |
> | `e s` | widest 3 + newest 6 | 9 |
> | `w e` | lower 2 + newest 6 | 8 |
> | `l o` | low 5 + lower 2 | 7 |
> | `o w` | low 5 + lower 2 | 7 |
> | the rest | | 6 or less |
>
> **After each merge**
>
> | Merge | New token | `widest` becomes | `newest` becomes | Vocabulary |
> |---|---|---|---|---|
> | 1 | `s t` → **`st`** (9) | `w i d e st` | `n e w e st` | 258 |
> | 2 | `e st` → **`est`** (9) | `w i d est` | `n e w est` | 259 |
>
> Then count again and repeat.

## 2.5 Experimenting with BPE Tokenizer Training

- The corpora LLMs are trained on are really big, so we parallelize and gain speed wherever we can.
- **What we can parallelize:** pre-tokenization. It is the only step that goes through the entire corpus, and it does so once.
- In that same pass we build the frequency dict, which the merges need.
- **What we can't parallelize in Python:** the merging, because each merge depends on the one before it.
- How we built it: see Assignment 1: BPE implementation (`assignment-1-bpe-implementation.md`).
