# %% [markdown]
# # Inference: sampling, KV cache & quantization
#
# Implement the decoding strategies, prove that a KV cache gives identical outputs with less work, and
# quantize weights to int8.

# %%
rng = np.random.default_rng(0)

def softmax(z):
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)

logits = np.array([2.0, 1.5, 0.3, 0.2, -1.0, -3.0])

# %% [markdown]
# ## Exercise 1: top-k and top-p filtering
# Return a **probability vector** that keeps only (a) the k most likely tokens, or (b) the smallest set whose
# probability reaches p. Renormalize so it sums to 1.

# %%
def top_k_probs(logits, k):
    # TODO
    raise NotImplementedError

def top_p_probs(logits, p):
    # TODO: sort descending, cumulative sum, keep tokens until the cumsum reaches p (include the crossing token)
    raise NotImplementedError

# %% [check]
check("top-k keeps 2", lambda: (top_k_probs(logits, 2) > 0).sum() == 2 and abs(top_k_probs(logits, 2).sum() - 1) < 1e-9)
check("top-p 0.9", lambda: set(np.nonzero(top_p_probs(logits, 0.9))[0]) == {0, 1, 2, 3})
check("top-p sums to 1", lambda: abs(top_p_probs(logits, 0.9).sum() - 1) < 1e-9)

# %% [solution]
def top_k_probs(logits, k):
    p = softmax(logits)
    keep = np.argsort(-p)[:k]
    out = np.zeros_like(p); out[keep] = p[keep]
    return out / out.sum()

def top_p_probs(logits, p):
    probs = softmax(logits)
    order = np.argsort(-probs)
    cum = np.cumsum(probs[order])
    n = int(np.searchsorted(cum, p) + 1)
    out = np.zeros_like(probs); out[order[:n]] = probs[order[:n]]
    return out / out.sum()

# %% [markdown]
# ## Exercise 2: a KV cache
# `full_attention_last` recomputes K and V for the whole prefix, every step. Implement `CachedAttention.step`,
# which only computes q, k, v for the **new** token, appends k and v to the cache, and returns the attention
# output for that token. The outputs must match.

# %%
d = 16
Wq, Wk, Wv = rng.normal(size=(3, d, d)) / np.sqrt(d)

def full_attention_last(X):
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    w = softmax(Q[-1] @ K.T / np.sqrt(d))
    return w @ V

class CachedAttention:
    def __init__(self):
        self.K, self.V = np.zeros((0, d)), np.zeros((0, d))

    def step(self, x):
        # TODO
        raise NotImplementedError

# %% [check]
def _compare():
    X = rng.normal(size=(7, d))
    cache = CachedAttention()
    return all(np.allclose(cache.step(X[t]), full_attention_last(X[: t + 1])) for t in range(7))
check("cache == recompute", _compare)

# %% [solution]
def _step(self, x):
    q, k, v = x @ Wq, x @ Wk, x @ Wv
    self.K = np.vstack([self.K, k]); self.V = np.vstack([self.V, v])
    w = softmax(q @ self.K.T / np.sqrt(d))
    return w @ self.V
CachedAttention.step = _step

# %% [markdown]
# ## Exercise 3: int8 quantization
# Symmetric per-row quantization: `scale = max|row| / 127`, `q = round(w / scale)` as int8. Return `(q, scale)`, and
# a `dequantize` function. The relative error should be small (about 1%).

# %%
def quantize(W):
    # TODO
    raise NotImplementedError

def dequantize(q, scale):
    # TODO
    raise NotImplementedError

# %% [check]
_Wbig = rng.normal(size=(256, 256))
check("int8 dtype", lambda: quantize(_Wbig)[0].dtype == np.int8)
check("small error", lambda: np.linalg.norm(dequantize(*quantize(_Wbig)) - _Wbig) / np.linalg.norm(_Wbig) < 0.02)

# %% [solution]
def quantize(W):
    scale = np.abs(W).max(axis=1, keepdims=True) / 127
    return np.round(W / scale).astype(np.int8), scale

def dequantize(q, scale):
    return q.astype(np.float32) * scale

# %% [markdown]
# ## Experiment
# Bytes for the weights: float32 vs int8. That ratio is why 4-bit and 8-bit models fit on consumer GPUs.

# %%
print("float32:", _Wbig.astype(np.float32).nbytes, "bytes · int8:", _Wbig.astype(np.int8).nbytes, "bytes")
