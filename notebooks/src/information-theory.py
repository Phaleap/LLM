# %% [markdown]
# # Entropy, Cross-Entropy & KL
#
# Implement the quantities behind every classification and LLM loss.

# %% [markdown]
# ## Exercise 1: entropy in bits
# `H(p) = -Σ p log2 p`, skipping zero entries (0·log 0 = 0).

# %%
def entropy(p):
    # TODO
    raise NotImplementedError

# %% [check]
check("fair coin = 1 bit", lambda: abs(entropy([0.5, 0.5]) - 1) < 1e-12)
check("fair 8-sided die = 3 bits", lambda: abs(entropy([1 / 8] * 8) - 3) < 1e-12)
check("certain = 0", lambda: entropy([1.0, 0.0]) == 0)

# %% [solution]
def entropy(p):
    p = np.asarray(p, dtype=float)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())

# %% [markdown]
# ## Exercise 2: cross-entropy loss from logits
# Given raw `logits` (shape `(n, K)`) and integer `targets` (shape `(n,)`), return the **mean** loss in
# nats. Use log-softmax via the log-sum-exp trick, never `log(softmax(...))`.

# %%
def cross_entropy(logits, targets):
    # TODO: logsumexp = m + log(sum(exp(z - m))); loss = logsumexp - z[target]
    raise NotImplementedError

# %% [check]
_logits = np.array([[2.0, 1.0, 0.1], [0.5, 2.5, 0.2]])
_targets = np.array([0, 1])
def _ref():
    p = np.exp(_logits) / np.exp(_logits).sum(1, keepdims=True)
    return -np.log(p[np.arange(2), _targets]).mean()
check("matches reference", lambda: abs(cross_entropy(_logits, _targets) - _ref()) < 1e-9)
check("stable for huge logits", lambda: np.isfinite(cross_entropy(np.array([[1000.0, 0.0]]), np.array([1]))))

# %% [solution]
def cross_entropy(logits, targets):
    z = np.asarray(logits, dtype=float)
    m = z.max(axis=1, keepdims=True)
    lse = (m + np.log(np.exp(z - m).sum(axis=1, keepdims=True))).squeeze(1)
    return float((lse - z[np.arange(len(targets)), targets]).mean())

# %% [markdown]
# ## Exercise 3: KL divergence
# `D_KL(p || q) = Σ p log(p/q)` (natural log). Show it's asymmetric.

# %%
def kl(p, q):
    # TODO
    raise NotImplementedError

# %% [check]
_p, _q = np.array([0.9, 0.1]), np.array([0.5, 0.5])
check("zero for identical", lambda: abs(kl(_p, _p)) < 1e-12)
check("positive", lambda: kl(_p, _q) > 0)
check("asymmetric", lambda: abs(kl(_p, _q) - kl(_q, _p)) > 0.01)

# %% [solution]
def kl(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    mask = p > 0
    return float((p[mask] * np.log(p[mask] / q[mask])).sum())

# %% [markdown]
# ## Experiment: perplexity
# A model's mean cross-entropy per token is `L` nats, so its perplexity is `e^L`. What perplexity does a model
# have if it gives the right token probability 0.25 every time?

# %%
print("perplexity:", np.exp(-np.log(0.25)))
