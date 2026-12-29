import os
from typing import BinaryIO
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import regex as re
from collections import Counter
from itertools import repeat


def pre_tokenize(filepath,chunk_start,chunk_end,special_tokens):
    counts = Counter()
    PAT = r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""
    with open(filepath, "rb") as file:
        file.seek(chunk_start)
        text = file.read(chunk_end - chunk_start).decode("utf-8")
    pattern = "|".join(re.escape(t) for t in special_tokens)
    stories = re.split(pattern, text)
    for story in stories:
        for i in re.finditer(PAT,story):
            counts[i.group()] += 1
    return dict(counts)
        

def find_chunk_boundaries(
    filepath,
    desired_num_chunks: int,
    split_special_token: bytes,
) -> list[int]:
    """
    Chunk the file into parts that can be counted independently.
    May return fewer chunks if the boundaries end up overlapping.
    """
    with open(filepath, "rb") as file:
        # Get total file size in bytes
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        chunk_size = file_size // desired_num_chunks
        chunk_boundaries = [i * chunk_size for i in range(desired_num_chunks + 1)]
        chunk_boundaries[-1] = file_size

        mini_chunk_size = 4096  # Read ahead by 4k bytes at a time

        for bi in range(1, len(chunk_boundaries) - 1):
            initial_position = chunk_boundaries[bi]
            file.seek(initial_position)  # Start at boundary guess
            while True:
                mini_chunk = file.read(mini_chunk_size)  # Read a mini chunk

                # If EOF, this boundary should be at the end of the file
                if mini_chunk == b"":
                    chunk_boundaries[bi] = file_size
                    break

                # Find the special token in the mini chunk
                found_at = mini_chunk.find(split_special_token)
                if found_at != -1:
                    chunk_boundaries[bi] = initial_position + found_at
                    break
                initial_position += mini_chunk_size

    # Make sure all boundaries are unique, but might be fewer than desired_num_chunks
    return sorted(set(chunk_boundaries))


def parallel_pre_tokenize(filepath,special_tokens, desired_chunks=10,num_processes=4):

    boundaries = find_chunk_boundaries(filepath, desired_chunks, special_tokens[0].encode("utf-8"))
    starts = boundaries[:-1]   # [0, 100, 250]
    ends = boundaries[1:]      # [100, 250, 400]
    
    with ProcessPoolExecutor(max_workers=num_processes) as pool:
        results = list(pool.map(pre_tokenize, repeat(filepath),starts, ends,repeat(special_tokens)))
    
    total = Counter()
    
    for r in results:
        total.update(r)
    
    return dict(total.most_common())

def serial_pre_tokenize(special_tokens, filepath, desired_chunks):

    boundaries = find_chunk_boundaries(filepath, desired_chunks, special_tokens[0].encode("utf-8"))
    starts = boundaries[:-1]
    ends = boundaries[1:]

    total = Counter()

    for start, end in zip(starts, ends):
        total.update(pre_tokenize(filepath, start, end, special_tokens))

    return dict(total.most_common())

    

## Usage

if __name__ == "__main__":
    special_tokens = ["<|endoftext|>"]
    filepath = "tests/fixtures/tinystories_sample.txt"
    parallel_pre_tokenize(filepath,special_tokens)



    