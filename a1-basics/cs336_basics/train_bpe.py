from collections import Counter
from cs336_basics.pretokenization import parallel_pre_tokenize
import time
import pickle
import sys, resource

#chunk1
# convert the frequency dict to bytes !
# we make one pass over the entire frequency dict after pretokenization and get this dict !

def get_encoded_freq_dict(freq_dict):
    encoded_freq_dict = {}
    for k, v in freq_dict.items():
        test_list = []
        k = k.encode("utf-8")
        for b in k:
            test_list.append(bytes([b]))
        encoded_freq_dict[tuple(test_list)] = v
    return encoded_freq_dict


# the main thing that was slowing down the previous implementation was that we were making frequent passes over the encoded frequency dicts !
# so no we build two helper dicts to prevent that !

def build_helper_dicts(encoded_freq_dict):
    pair2count = Counter()
    pair2words = dict()
    for k, v in encoded_freq_dict.items():
        for i in range(0, len(k) - 1):
            pair = (k[i], k[i + 1])
            pair2count[pair] = pair2count[pair] + v
            if pair not in pair2words.keys():
                pair2words[pair] = {k}
            else:
                pair2words[pair].add(k)

    return dict(pair2count), pair2words


#chunk2
# We have two helper dicts
# pair -> counts like the older one we used to have.
# pair -> words. This one is the new one which tells us which pair is present in which word !
# Now we have the pairs, the next step is to choose the winning pair ! 

def get_merge_pair(paired_freq_dict):
    best = max(paired_freq_dict, key=lambda p: (paired_freq_dict[p], p))
    return best

# we resuse the same function from the older slow implemenatation! 
def merge_pair_in_word(encoded_word,pair):
    i = 0
    test=[]
    while i<len(encoded_word):
        if i< len(encoded_word) -1 and encoded_word[i] == pair[0] and encoded_word[i+1] == pair[1]:
            test.append(pair[0]+pair[1])
            i = i+2
        else:
            test.append(encoded_word[i])
            i = i+1
    return tuple(test)


#chunk3 
# we now have the winning pair and now the first step is to change the encoded frequency dict !
# before we used to run through the entire dict search if the pair was there in every word and then change it ! 
# now we have words where the pair is so we just mainpulate them ! 

def change_dicts(encoded_freq_dict,pair2words,winning_pair,pair2count):
    #step1
    #first find what words do we have to replace
    words2replace = list(pair2words[winning_pair])
    for i in words2replace:
        v = encoded_freq_dict[i]
        #first we change the encoded_frequency_dict
        new_key = merge_pair_in_word(i,winning_pair)
        encoded_freq_dict[new_key] = encoded_freq_dict.pop(i)
        #then we change the pair2counts !
        for j in range(0,len(i)-1):
            pair2count[(i[j],i[j+1])] = pair2count[(i[j],i[j+1])] - v

            if (i[j],i[j+1]) in pair2words:
                pair2words[(i[j],i[j+1])].discard(i)

            if (i[j],i[j+1]) in pair2count:
                if pair2count[(i[j],i[j+1])] == 0 :
                    pair2count.pop((i[j],i[j+1]))

            if (i[j],i[j+1]) in pair2words:
                if not pair2words[(i[j],i[j+1])]:
                    del pair2words[(i[j],i[j+1])]

        for k in range(0,len(new_key)-1):
            if (new_key[k],new_key[k+1]) in pair2count:
                pair2count[(new_key[k],new_key[k+1])] = pair2count[(new_key[k],new_key[k+1])] + v
            else :
                pair2count[(new_key[k],new_key[k+1])] = v
            if (new_key[k],new_key[k+1]) in pair2words:
                pair2words[(new_key[k],new_key[k+1])].add(new_key)
            else:
                pair2words[(new_key[k],new_key[k+1])] = {new_key}

    return encoded_freq_dict,pair2words,pair2count

def train_bpe_helper(freq_dict,vocab,num_merges=100):
    merges = []
    encoded_freq_dict = get_encoded_freq_dict(freq_dict)
    pair2count, pair2words = build_helper_dicts(encoded_freq_dict)
    for i in range(num_merges):
        if not pair2count:
            break
        pair_to_merge = get_merge_pair(pair2count)
        encoded_freq_dict,pair2words,pair2count = change_dicts(encoded_freq_dict,pair2words,pair_to_merge,pair2count)
        merges.append(pair_to_merge)
        vocab[len(vocab)]= pair_to_merge[0]+pair_to_merge[1]
    return vocab,merges

def build_intial_vocab(special_tokens):
    initial_vocab = {}
    for i in range(256):
        initial_vocab[i]=bytes([i])

    for i in range (len(special_tokens)):
        initial_vocab[len(initial_vocab)] = special_tokens [i].encode("utf-8")
    return initial_vocab

def train_bpe(filepath,special_tokens,vocab_size):
    freq_dict = parallel_pre_tokenize(filepath,special_tokens,desired_chunks=20)
    initial_vocab = build_intial_vocab(special_tokens)
    vocab,merges = train_bpe_helper(freq_dict,initial_vocab,vocab_size-len(initial_vocab))
    return vocab,merges


#claude generated !
def peak_mb(who):
    peak = resource.getrusage(who).ru_maxrss
    return peak / 1024**2 if sys.platform == "darwin" else peak / 1024



if __name__ == "__main__":
    time_start = time.perf_counter()
    special_tokens = ["<|endoftext|>"]
    filepath = "data/owt_train.txt"
    vocab_size = 32000
    vocab,merges = train_bpe(filepath,special_tokens,vocab_size)

    with open("data/owl_vocab.pkl", "wb") as f:
        pickle.dump(vocab, f)

    with open("data/owl_merges.pkl", "wb") as f:
        pickle.dump(merges, f)

    print(f"Time: {time.perf_counter() - time_start:.2f} s")
    print(f"Peak memory (main): {peak_mb(resource.RUSAGE_SELF):.1f} MB")
    print(f"Peak memory (largest worker): {peak_mb(resource.RUSAGE_CHILDREN):.1f} MB")
