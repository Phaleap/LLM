# %% [markdown]
# # Matrices & Matrix Multiplication
#
# Implement matrix multiply yourself, then see matrices as transformations and as
# neural-network layers.

# %% [markdown]
# ## Exercise 1: matmul from scratch
# Implement `C[i, j] = sum_k A[i, k] * B[k, j]` with loops (or one loop + a dot product).
# Raise `ValueError` if the inner dimensions don't match.

# %%
def matmul(A, B):
    # TODO
    raise NotImplementedError

# %% [check]
_A = np.arange(6).reshape(2, 3).astype(float)
_B = np.arange(12).reshape(3, 4).astype(float)
check("matches @", lambda: np.allclose(matmul(_A, _B), _A @ _B))

def _raises():
    try:
        matmul(_A, _A)
    except ValueError:
        return True
    return False
check("rejects bad shapes", _raises)

# %% [solution]
def matmul(A, B):
    if A.shape[1] != B.shape[0]:
        raise ValueError(f"inner dims differ: {A.shape} @ {B.shape}")
    C = np.zeros((A.shape[0], B.shape[1]))
    for i in range(A.shape[0]):
        for j in range(B.shape[1]):
            C[i, j] = (A[i, :] * B[:, j]).sum()
    return C

# %% [markdown]
# ## Exercise 2: build transformations
# Return 2×2 matrices that (a) rotate by `theta` radians counter-clockwise, (b) scale x by `sx` and y by `sy`.

# %%
def rotation(theta):
    # TODO
    raise NotImplementedError

def scaling(sx, sy):
    # TODO
    raise NotImplementedError

# %% [check]
check("rotate 90°", lambda: np.allclose(rotation(np.pi / 2) @ [1, 0], [0, 1]))
check("scale", lambda: np.allclose(scaling(2, 0.5) @ [1, 1], [2, 0.5]))
check("order matters", lambda: not np.allclose(rotation(np.pi / 2) @ scaling(2, 1), scaling(2, 1) @ rotation(np.pi / 2)))

# %% [solution]
def rotation(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, -s], [s, c]])

def scaling(sx, sy):
    return np.array([[sx, 0.0], [0.0, sy]])

# %% [markdown]
# ## Exercise 3: a dense layer
# Implement `dense(X, W, b) = relu(X @ W + b)` for a whole batch, and return the number of parameters.

# %%
def dense(X, W, b):
    # TODO
    raise NotImplementedError

def n_params(W, b):
    # TODO
    raise NotImplementedError

# %% [check]
_rng = np.random.default_rng(0)
_X, _W, _b = _rng.normal(size=(32, 768)), _rng.normal(size=(768, 3072)), np.zeros(3072)
check("output shape", lambda: dense(_X, _W, _b).shape == (32, 3072))
check("relu applied", lambda: dense(_X, _W, _b).min() >= 0)
check("parameter count", lambda: n_params(_W, _b) == 768 * 3072 + 3072)

# %% [solution]
def dense(X, W, b):
    return np.maximum(X @ W + b, 0)

def n_params(W, b):
    return W.size + b.size

# %% [markdown]
# ## Experiment: see a transformation
# Plot a square before and after a matrix. Try a matrix with determinant 0.

# %%
import matplotlib.pyplot as plt
square = np.array([[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]).T
M = np.array([[1.0, 0.8], [0.0, 1.0]])   # shear; try [[1, 0], [0, 0]]
plt.plot(*square, label="before"); plt.plot(*(M @ square), label="after")
plt.axis("equal"); plt.legend(); plt.show()
