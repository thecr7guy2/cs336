# X drafts

## Day 1 (Dec 23), not posted yet

I've tried to finish Stanford's CS336 four times. Never made it.

Starting again today, from an empty folder, and posting every day until it's done.

Assignment 1: build a language model from scratch. 46 tests.

Passing so far: 0.

## Day 5 (Dec 28), not posted yet

Day 5 of CS336: my slow BPE trainer passes all 3 of its tests. 3/46.

Then I ran it on all of TinyStories (2.2 GB, 10k vocab): 7 min 15 s. I'd guessed 10.

Why so quick for the slow version? 2.2 GB of stories has only 59,933 unique words, and BPE only loops over those.

## Day 6 (Dec 29), not posted yet

Day 6 of CS336: my BPE trainer on TinyStories went from 7 min 15 s to 72 s, same merges.

The trick: after a merge, only touch the words that contain the pair. Take away the old word's pair counts, add the new word's.

I first tried updating only the neighbours. "stst" broke it.

## Day 7 (Dec 30), not posted yet

Day 7 of CS336: my BPE encoder, loaded with GPT-2's merges, gives exactly the same ids as GPT-2's own tokenizer on every test. 26/46.

Best bug: decoding token by token turned 😊 into ����. An emoji is 4 bytes, and one byte alone isn't a character. Join the bytes first, then decode.
