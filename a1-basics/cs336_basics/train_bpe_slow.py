from collections import Counter
from cs336_basics.pretokenization import parallel_pre_tokenize
import time
#chunk 1
#convert the frequency dict to bytes !
def get_encoded_freq_dict(freq_dict):
    encoded_freq_dict = {}
    for k,v in freq_dict.items():
        test_list = []
        k=k.encode("utf-8")
        for b in k:
            test_list.append(bytes([b]))
        encoded_freq_dict[tuple(test_list)] = v

    return encoded_freq_dict

#chunk 2
#count the pairs!
def count_pairs(encoded_freq_dict):
    pair_counter = Counter()
    for k,v in encoded_freq_dict.items():
        for i in range(0,len(k)-1):
            pair = (k[i],k[i+1])
            pair_counter[pair] += v
    return dict(pair_counter)

#chunk 3
#pick the winning pair!
def get_merge_pair(paired_freq_dict):
    best = max(paired_freq_dict, key=lambda p: (paired_freq_dict[p], p))
    return best

#chunk 4
#Take the winninng pair and merge it !
def merge_pairs(best_pair,encoded_freq_dict):
    merged_pair = best_pair[0]+best_pair[1]
    for k,v in list(encoded_freq_dict.items()):
        temp = []
        i =0 
        while (i<len(k)):
            if i < len(k)-1 and k[i] == best_pair[0] and k [i+1] == best_pair[1]:
                temp.append(merged_pair)
                i = i+2 
            else:
                temp.append(k[i])
                i = i+1
        new_k = tuple(temp)
        if new_k != k:
            encoded_freq_dict.pop(k)
            encoded_freq_dict[new_k] = v
    return encoded_freq_dict



def train_slow_bpe(freq_dict,vocab,num_merges=100):
    merges = []
    encoded_freq_dict = get_encoded_freq_dict(freq_dict)
    for i in range(num_merges):
        paired_freq_dict = count_pairs(encoded_freq_dict)
        if not paired_freq_dict:
            break
        pair_to_merge = get_merge_pair(paired_freq_dict)
        merges.append(pair_to_merge)
        vocab[len(vocab)]= pair_to_merge[0]+pair_to_merge[1]
        encoded_freq_dict = merge_pairs(pair_to_merge,encoded_freq_dict)
    return vocab,merges


def build_intial_vocab(special_tokens):
    initial_vocab = {}
    for i in range(256):
        initial_vocab[i]=bytes([i])

    for i in range (len(special_tokens)):
        initial_vocab[len(initial_vocab)] = special_tokens [i].encode("utf-8")
    return initial_vocab

def slow_train_bpe(filepath,special_tokens,vocab_size):
    freq_dict = parallel_pre_tokenize(filepath,special_tokens)
    initial_vocab = build_intial_vocab(special_tokens)
    vocab,merges = train_slow_bpe(freq_dict,initial_vocab,vocab_size-len(initial_vocab))
    return vocab,merges
    
if __name__ == "__main__":
    time_start = time.perf_counter()
    special_tokens = ["<|endoftext|>"]
    filepath = "data/TinyStoriesV2-GPT4-train.txt"
    vocab_size = 10000
    vocab,merges = slow_train_bpe(filepath,special_tokens,vocab_size)
    print(time.perf_counter() - time_start)


    

    

    