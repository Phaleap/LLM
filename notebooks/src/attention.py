# %% [markdown]
# # Attention from scratch
#
# Implement scaled dot-product attention with a causal mask, then multi-head attention: the exact
# operation inside every LLM layer.

# %%
rng = np.random.default_rng(0)

def softmax(z, axis=-1):
    z = z - z.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)

# %% [markdown]
# ## Exercise 1: causal mask
# Return an `(n, n)` matrix with 0 on and below the diagonal and `-inf` above it.

# %%
def causal_mask(n):
    # TODO
    raise NotImplementedError

# %% [check]
check("shape and values", lambda: np.array_equal(np.isinf(causal_mask(3)), np.array([[0, 1, 1], [0, 0, 1], [0, 0, 0]], bool)))

# %% [solution]
def causal_mask(n):
    return np.triu(np.full((n, n), -np.inf), k=1)

# %% [markdown]
# ## Exercise 2: scaled dot-product attention
# `softmax(Q Kᵀ / sqrt(d) + mask) V`. Return `(output, weights)`.

# %%
def attention(Q, K, V, causal=True):
    # TODO
    raise NotImplementedError

# %% [check]
_n, _d = 5, 8
_Q, _K, _V = rng.normal(size=(3, _n, _d))
check("rows sum to 1", lambda: np.allclose(attention(_Q, _K, _V)[1].sum(-1), 1))
check("no peeking at the future", lambda: np.allclose(np.triu(attention(_Q, _K, _V)[1], 1), 0))
check("first token only sees itself", lambda: np.allclose(attention(_Q, _K, _V)[0][0], _V[0]))

# %% [solution]
def attention(Q, K, V, causal=True):
    scores = Q @ K.T / np.sqrt(K.shape[-1])
    if causal:
        scores = scores + causal_mask(len(Q))
    w = softmax(scores)
    return w @ V, w

# %% [markdown]
# ## Exercise 3: multi-head attention
# Project `X (n, d_model)` with `Wq, Wk, Wv (d_model, d_model)`, split into `h` heads of size `d_model/h`,
# run attention per head, concatenate, and project with `Wo`.

# %%
def multi_head(X, Wq, Wk, Wv, Wo, h):
    # TODO
    raise NotImplementedError

# %% [check]
_dm, _h = 16, 4
_X = rng.normal(size=(6, _dm))
_W = [rng.normal(size=(_dm, _dm)) / np.sqrt(_dm) for _ in range(4)]
check("output shape", lambda: multi_head(_X, *_W, h=_h).shape == (6, _dm))
check("1 head == plain attention", lambda: np.allclose(multi_head(_X, *_W, h=1), attention(_X @ _W[0], _X @ _W[1], _X @ _W[2])[0] @ _W[3]))

# %% [solution]
def multi_head(X, Wq, Wk, Wv, Wo, h):
    n, dm = X.shape
    dh = dm // h
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    heads = [attention(Q[:, i*dh:(i+1)*dh], K[:, i*dh:(i+1)*dh], V[:, i*dh:(i+1)*dh])[0] for i in range(h)]
    return np.concatenate(heads, axis=-1) @ Wo

# %% [markdown]
# ## Experiment: why divide by √d?
# Without the scaling, how peaked do the attention weights get as d grows?

# %%
for d in (4, 64, 1024):
    Q, K = rng.normal(size=(2, 8, d))
    w_scaled = softmax(Q @ K.T / np.sqrt(d))
    w_raw = softmax(Q @ K.T)
    print(f"d={d:<5} max weight scaled={w_scaled.max(-1).mean():.2f}  unscaled={w_raw.max(-1).mean():.2f}")
