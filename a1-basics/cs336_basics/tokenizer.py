import pickle
import regex as re


#we create this function to seperate a pretoken into list of single bytes !
def splitter(pretoken):
    test = []
    pretoken_encoded = pretoken.encode("utf-8")
    for i in pretoken_encoded:
        test.append(bytes([i]))
    return test

class Tokenizer:
    def __init__(self,vocab,merges,special_tokens=None):
        self.vocab = vocab
        self.merges = merges
        if not special_tokens:
            special_tokens = []
        self.special_tokens = special_tokens
        #The encode function uses reverse vocab since we neeed convert tokens to integers ! 
        #The decode function uses the normal vocan since it converts itegers to tokens !
        self.reverse_vocab = {}
        for k,v in vocab.items():
            self.reverse_vocab[v] = k
        self.merges_dict = {}
        for i in range(0,len(merges)):
            self.merges_dict[merges[i]] = i

    # this function is intelligent instead of going through the merge list we assign ranks to the merges ! 

    def pair_picker(self,encoded_word_list):
        low_pair = ()
        low_rank = 12000000
        for i in range(0,len(encoded_word_list)-1):
            pair = (encoded_word_list[i],encoded_word_list[i+1])
            if pair not in self.merges_dict:
                continue
            else:
                if self.merges_dict[pair] < low_rank:
                    low_pair = pair
                    low_rank = self.merges_dict[pair]

        if low_rank == 12000000:
            return None
        else:
            return low_pair

    def get_final_merges(self,pretoken):
        encoded_word_list = splitter(pretoken)
        low_pair = self.pair_picker(encoded_word_list)
        while (low_pair != None):  
            i = 0
            test = []
            while(i<len(encoded_word_list)):
                if i<len(encoded_word_list)-1 and low_pair[0] == encoded_word_list[i]  and low_pair[1] == encoded_word_list[i+1] :
                    test.append(encoded_word_list[i]+encoded_word_list[i+1])
                    i = i+2 
                else:
                    test.append(encoded_word_list[i])
                    i = i+1

            encoded_word_list = test
            low_pair = self.pair_picker(encoded_word_list)

        merged_word_list = encoded_word_list

        return merged_word_list

    def get_encoded_pretoken(self,merged_word_list):
        encoded_pre_tokens = []
        for i in merged_word_list:
            encoded_pre_tokens.append(self.reverse_vocab[i])
        return encoded_pre_tokens

    def pretok(self, text):
        PAT = r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""
        if self.special_tokens:
            specials = sorted(self.special_tokens, key=len, reverse=True)
            pattern = "(" + "|".join(re.escape(t) for t in specials) + ")"
            chunks = re.split(pattern, text)
        else:
            chunks = [text]

        pre_tokens = []
        for i, chunk in enumerate(chunks):
            if i % 2 != 0:
                pre_tokens.append(chunk)   
            else:
                for match in re.finditer(PAT, chunk):
                    pre_tokens.append(match.group())

        return pre_tokens

    def encode(self,text):
        encoded_list = []
        pretokens = self.pretok(text)
        for i in pretokens:
            if i not in self.special_tokens:
                test= self.get_final_merges(i)
            else:
                test = [i.encode("utf-8")]
            encoded_list.extend(self.get_encoded_pretoken(test))
        return encoded_list

    def encode_iterable(self,iterablee):
        for i in iterablee:
            encoded_list = self.encode(i)
            for j in encoded_list:
                yield j

    def decode(self,encoded_list):
        decoded_list = []
        for i in range(len(encoded_list)):
            decoded_list.append(self.vocab[encoded_list[i]])

        a = b"".join(decoded_list)

        a = a.decode("utf-8",errors="replace")

        return a



if __name__ == "__main__":

    special_tokens = ["<|endoftext|>"]

    with open("data/tiny_vocab.pkl", "rb") as f:
        vocab = pickle.load(f)

    with open("data/tiny_merges.pkl", "rb") as f:
        merges = pickle.load(f)

    tokenizer = Tokenizer(vocab,merges,special_tokens)

    print(tokenizer.encode("the cat<|endoftext|>the"))

    print(tokenizer.decode([7199, 459, 256, 7199]))

