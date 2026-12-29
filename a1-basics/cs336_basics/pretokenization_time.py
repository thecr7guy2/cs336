import os
import time
from cs336_basics.pretokenization import parallel_pre_tokenize,serial_pre_tokenize


if __name__ == "__main__":
    special_tokens = ["<|endoftext|>"]
    filepath = "data/TinyStoriesV2-GPT4-valid.txt"
    with open(filepath, "rb") as file:
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        print(file_size)
        text = file.read().decode("utf-8")

    print(text[0:100])
    print(text.count("<|endoftext|>"))

    time_start = time.perf_counter()

    freq_dict = parallel_pre_tokenize(filepath,special_tokens)
    
    print(time.perf_counter() - time_start)
    
    time_start = time.perf_counter()
    freq_dict = serial_pre_tokenize(special_tokens,filepath,4)
    print(time.perf_counter() - time_start)


    


    