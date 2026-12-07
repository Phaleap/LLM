# %% [markdown]
# # Pretraining in miniature: a character-level language model
#
# The objective is the same as for GPT: predict the next token and minimize cross-entropy. Here the model is
# a simple **bigram** table, so you can see every number.

# %%
text = ("the cat sat on the mat. the dog sat on the log. "
        "a cat and a dog sat together on the mat. ") * 20
chars = sorted(set(text))
stoi = {c: i for i, c in enumerate(chars)}
itos = {i: c for c, i in stoi.items()}
V = len(chars)
data = np.array([stoi[c] for c in text])
print("vocab size:", V, "· tokens:", len(data))

# %% [markdown]
# ## Exercise 1: count bigrams
# Return a `(V, V)` matrix `C` where `C[i, j]` = how often char j follows char i.

# %%
def bigram_counts(data, V):
    # TODO
    raise NotImplementedError

# %% [check]
check("total = n - 1", lambda: bigram_counts(data, V).sum() == len(data) - 1)
check("'t'→'h' is common", lambda: bigram_counts(data, V)[stoi["t"], stoi["h"]] > 50)

# %% [solution]
def bigram_counts(data, V):
    C = np.zeros((V, V))
    np.add.at(C, (data[:-1], data[1:]), 1)
    return C

# %% [markdown]
# ## Exercise 2: probabilities with smoothing
# Turn the counts into next-char probabilities. Add `alpha` to every count first, so no probability is exactly 0.

# %%
def bigram_probs(C, alpha=1.0):
    # TODO: each row sums to 1
    raise NotImplementedError

# %% [check]
check("rows sum to 1", lambda: np.allclose(bigram_probs(bigram_counts(data, V)).sum(1), 1))
check("no zeros", lambda: bigram_probs(bigram_counts(data, V)).min() > 0)

# %% [solution]
def bigram_probs(C, alpha=1.0):
    P = C + alpha
    return P / P.sum(axis=1, keepdims=True)

# %% [markdown]
# ## Exercise 3: the training loss
# The average cross-entropy (nats) of predicting `data[t+1]` from `data[t]`. Compare it with a uniform model,
# which has loss `log(V)`.

# %%
def avg_nll(P, data):
    # TODO
    raise NotImplementedError

# %% [check]
check("beats uniform", lambda: avg_nll(bigram_probs(bigram_counts(data, V)), data) < np.log(V) - 1)

# %% [solution]
def avg_nll(P, data):
    return float(-np.log(P[data[:-1], data[1:]]).mean())

# %% [markdown]
# ## Exercise 4: generate text
# Start from `start` and sample `n` characters, one at a time: this is autoregressive generation.

# %%
def generate(P, start="t", n=60, seed=0):
    # TODO
    raise NotImplementedError

# %% [check]
check("length", lambda: len(generate(bigram_probs(bigram_counts(data, V)))) == 61)

# %% [solution]
def generate(P, start="t", n=60, seed=0):
    r = np.random.default_rng(seed)
    out = [stoi[start]]
    for _ in range(n):
        out.append(r.choice(V, p=P[out[-1]]))
    return "".join(itos[i] for i in out)

# %%
try:
    P = bigram_probs(bigram_counts(data, V))
    print("loss:", round(avg_nll(P, data), 3), "uniform:", round(np.log(V), 3), "perplexity:", round(np.exp(avg_nll(P, data)), 2))
    print(generate(P))
except NotImplementedError:
    print("Finish the exercises to train and sample your model.")

# %% [markdown]
# ## Think about it
# A bigram model only sees **one** previous character. A transformer sees thousands of previous tokens through
# attention. That's the whole difference in power: the objective is identical.
