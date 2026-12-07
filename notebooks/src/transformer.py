# %% [markdown]
# # A transformer block in NumPy
#
# Assemble LayerNorm, causal attention and an MLP into a pre-norm decoder block, then count parameters.

# %%
rng = np.random.default_rng(0)

def softmax(z, axis=-1):
    z = z - z.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)

def causal_attention(X, Wq, Wk, Wv, Wo):
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    s = Q @ K.T / np.sqrt(K.shape[-1]) + np.triu(np.full((len(X), len(X)), -np.inf), 1)
    return softmax(s) @ V @ Wo

# %% [markdown]
# ## Exercise 1: LayerNorm
# Normalize each row (token) to mean 0 and variance 1, then scale by `gamma` and shift by `beta`.

# %%
def layer_norm(X, gamma, beta, eps=1e-5):
    # TODO
    raise NotImplementedError

# %% [check]
_X = rng.normal(3, 5, size=(4, 8))
check("per-token mean 0", lambda: np.allclose(layer_norm(_X, np.ones(8), np.zeros(8)).mean(-1), 0, atol=1e-6))
check("per-token var 1", lambda: np.allclose(layer_norm(_X, np.ones(8), np.zeros(8)).var(-1), 1, atol=1e-3))

# %% [solution]
def layer_norm(X, gamma, beta, eps=1e-5):
    mu = X.mean(-1, keepdims=True)
    var = X.var(-1, keepdims=True)
    return gamma * (X - mu) / np.sqrt(var + eps) + beta

# %% [markdown]
# ## Exercise 2: the MLP
# `gelu(X @ W1 + b1) @ W2 + b2`, using the tanh approximation of GELU given below.

# %%
def gelu(x):
    return 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x**3)))

def mlp(X, W1, b1, W2, b2):
    # TODO
    raise NotImplementedError

# %% [check]
_d = 8
_P = dict(W1=rng.normal(size=(_d, 4*_d)) * 0.1, b1=np.zeros(4*_d), W2=rng.normal(size=(4*_d, _d)) * 0.1, b2=np.zeros(_d))
check("shape preserved", lambda: mlp(_X, **_P).shape == _X.shape)

# %% [solution]
def mlp(X, W1, b1, W2, b2):
    return gelu(X @ W1 + b1) @ W2 + b2

# %% [markdown]
# ## Exercise 3: the block, with residuals
# Pre-norm: `x = x + attn(ln1(x))`, then `x = x + mlp(ln2(x))`. `p` is a dict of parameters.

# %%
def block(X, p):
    # TODO
    raise NotImplementedError

# %% [check]
def _params(d):
    r = np.random.default_rng(1)
    s = 0.02
    return dict(
        g1=np.ones(d), b1n=np.zeros(d), g2=np.ones(d), b2n=np.zeros(d),
        Wq=r.normal(size=(d, d)) * s, Wk=r.normal(size=(d, d)) * s, Wv=r.normal(size=(d, d)) * s, Wo=r.normal(size=(d, d)) * s,
        W1=r.normal(size=(d, 4*d)) * s, b1=np.zeros(4*d), W2=r.normal(size=(4*d, d)) * s, b2=np.zeros(d))
check("shape preserved", lambda: block(_X, _params(8)).shape == _X.shape)
check("small weights ≈ identity (residuals!)", lambda: np.allclose(block(_X, _params(8)), _X, atol=0.5))
check("causal: token 0 ignores later tokens", lambda: np.allclose(block(_X, _params(8))[0], block(_X[:1], _params(8))[0]))

# %% [solution]
def block(X, p):
    X = X + causal_attention(layer_norm(X, p["g1"], p["b1n"]), p["Wq"], p["Wk"], p["Wv"], p["Wo"])
    X = X + mlp(layer_norm(X, p["g2"], p["b2n"]), p["W1"], p["b1"], p["W2"], p["b2"])
    return X

# %% [markdown]
# ## Exercise 4: count parameters
# Return the exact parameter count of one block of width `d` (count every array in `_params(d)`), then
# compare it with the 12·d² rule of thumb.

# %%
def block_params(d):
    # TODO: attention 4·d², MLP 8·d² + biases, two LayerNorms
    raise NotImplementedError

# %% [check]
check("exact count", lambda: block_params(64) == sum(v.size for v in _params(64).values()))

# %% [solution]
def block_params(d):
    return 4 * d * d + (d * 4 * d + 4 * d + 4 * d * d + d) + 4 * d

# %%
try:
    print("d=4096 block:", f"{block_params(4096):,}", "vs 12·d² =", f"{12 * 4096**2:,}")
except NotImplementedError:
    pass
