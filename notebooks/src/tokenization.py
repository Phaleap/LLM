# %% [markdown]
# # Tokenization: build BPE from scratch
#
# You'll implement Byte-Pair Encoding, the algorithm behind GPT-style tokenizers, then compare it
# with a real tokenizer.

# %%
from collections import Counter

corpus = "low low low lower lower newest newest newest newest widest widest"

# %% [markdown]
# ## Exercise 1: count adjacent pairs
# Given a list of token sequences (each a list of strings), count every adjacent pair.

# %%
def pair_counts(seqs):
    # TODO: return a Counter of (a, b) -> count
    raise NotImplementedError

# %% [check]
check("counts pairs", lambda: pair_counts([["l", "o", "w"], ["l", "o"]]) == Counter({("l", "o"): 2, ("o", "w"): 1}))

# %% [solution]
def pair_counts(seqs):
    c = Counter()
    for s in seqs:
        for a, b in zip(s, s[1:]):
            c[(a, b)] += 1
    return c

# %% [markdown]
# ## Exercise 2: merge a pair everywhere
# Replace every occurrence of the adjacent pair `(a, b)` with the single token `a + b`.

# %%
def merge(seq, pair):
    # TODO
    raise NotImplementedError

# %% [check]
check("merges", lambda: merge(["l", "o", "w", "l", "o"], ("l", "o")) == ["lo", "w", "lo"])
check("non-overlapping", lambda: merge(["a", "a", "a"], ("a", "a")) == ["aa", "a"])

# %% [solution]
def merge(seq, pair):
    out, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and (seq[i], seq[i + 1]) == pair:
            out.append(seq[i] + seq[i + 1])
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return out

# %% [markdown]
# ## Exercise 3: train BPE
# Start from characters (each word separately, with a trailing `_` for the word boundary). Repeat
# `num_merges` times: find the most frequent pair (break ties by first occurrence) and merge it everywhere.
# Return the list of merges, in order.

# %%
def train_bpe(text, num_merges):
    # TODO
    raise NotImplementedError

# %% [check]
check("learns the word ending 'st_' early", lambda: "st_" in {a + b for a, b in train_bpe(corpus, 3)})
check("first merge is most frequent", lambda: train_bpe(corpus, 1)[0] == max(pair_counts([list(w) + ["_"] for w in corpus.split()]).items(), key=lambda kv: kv[1])[0])

# %% [solution]
def train_bpe(text, num_merges):
    seqs = [list(w) + ["_"] for w in text.split()]
    merges = []
    for _ in range(num_merges):
        counts = pair_counts(seqs)
        if not counts:
            break
        best = max(counts.items(), key=lambda kv: kv[1])[0]   # dicts keep insertion order → ties by first seen
        merges.append(best)
        seqs = [merge(s, best) for s in seqs]
    return merges

# %% [markdown]
# ## Exercise 4: encode new text
# Apply the learned merges **in order** to a new word.

# %%
def encode(word, merges):
    # TODO
    raise NotImplementedError

# %% [check]
check("unseen word reuses pieces", lambda: encode("lowest", train_bpe(corpus, 10))[-1].endswith("_"))
check("fewer tokens than chars", lambda: len(encode("newest", train_bpe(corpus, 10))) < len("newest_"))

# %% [solution]
def encode(word, merges):
    seq = list(word) + ["_"]
    for pair in merges:
        seq = merge(seq, pair)
    return seq

# %%
try:
    m = train_bpe(corpus, 10)
    for w in ["lowest", "newer", "wider"]:
        print(w, "→", encode(w, m))
except NotImplementedError:
    print("Finish the exercises to see your tokenizer in action.")

# %% [markdown]
# ## Compare with a real tokenizer (Colab)
# `tiktoken` is OpenAI's open-source BPE tokenizer. Compare English and Khmer token counts.

# %% [colab]
!pip install -q tiktoken

# %% [api]
import tiktoken
enc = tiktoken.get_encoding("o200k_base")
for text in ["How much do I owe on this invoice?", "តើខ្ញុំជំពាក់ប៉ុន្មានលើវិក្កយបត្រនេះ?"]:
    ids = enc.encode(text)
    print(len(text), "chars →", len(ids), "tokens:", [enc.decode([i]) for i in ids][:12])
