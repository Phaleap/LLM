# %% [markdown]
# # Eigenvectors & SVD
#
# Find eigenvectors with power iteration, then compress a matrix with SVD: the idea behind
# PCA and LoRA.

# %% [markdown]
# ## Exercise 1: power iteration
# Repeatedly multiply a random vector by `A` and re-normalize. It converges to the eigenvector
# with the largest |eigenvalue|. Return `(eigenvalue, eigenvector)`.
# Hint: the eigenvalue estimate is `v @ A @ v` once `v` has unit length.

# %%
def power_iteration(A, iters=200, seed=0):
    # TODO
    raise NotImplementedError

# %% [check]
_S = np.array([[4.0, 1.0], [1.0, 3.0]])
check("eigenvalue", lambda: abs(power_iteration(_S)[0] - np.linalg.eigvalsh(_S).max()) < 1e-6)
check("A v = λ v", lambda: (lambda lv: np.allclose(_S @ lv[1], lv[0] * lv[1], atol=1e-6))(power_iteration(_S)))

# %% [solution]
def power_iteration(A, iters=200, seed=0):
    v = np.random.default_rng(seed).normal(size=A.shape[0])
    for _ in range(iters):
        v = A @ v
        v /= np.linalg.norm(v)
    return v @ A @ v, v

# %% [markdown]
# ## Exercise 2: best rank-k approximation
# Use `np.linalg.svd(A, full_matrices=False)` and keep the top `k` singular values.

# %%
def low_rank(A, k):
    # TODO: return U_k Σ_k V_kᵀ
    raise NotImplementedError

# %% [check]
_rng = np.random.default_rng(1)
_A = _rng.normal(size=(60, 5)) @ _rng.normal(size=(5, 40)) + 0.01 * _rng.normal(size=(60, 40))
check("shape", lambda: low_rank(_A, 5).shape == _A.shape)
check("rank 5 is almost exact", lambda: np.linalg.norm(_A - low_rank(_A, 5)) / np.linalg.norm(_A) < 0.02)
check("rank 1 loses a lot", lambda: np.linalg.norm(_A - low_rank(_A, 1)) / np.linalg.norm(_A) > 0.2)

# %% [solution]
def low_rank(A, k):
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    return (U[:, :k] * s[:k]) @ Vt[:k]

# %% [markdown]
# ## Exercise 3: how much do you save?
# Storing `U_k (m×k)`, `s_k (k)` and `V_k (k×n)` instead of `A (m×n)`: return the fraction
# of numbers stored compared with the full matrix.

# %%
def storage_ratio(m, n, k):
    # TODO
    raise NotImplementedError

# %% [check]
check("LoRA-sized example", lambda: abs(storage_ratio(4096, 4096, 16) - (4096 * 16 + 16 + 16 * 4096) / 4096**2) < 1e-12)

# %% [solution]
def storage_ratio(m, n, k):
    return (m * k + k + k * n) / (m * n)

# %% [markdown]
# ## Experiment: singular value spectrum
# Real data is often close to low-rank. Plot the singular values: how fast do they drop?

# %%
import matplotlib.pyplot as plt
s = np.linalg.svd(_A, compute_uv=False)
plt.semilogy(s, marker="o"); plt.title("singular values"); plt.show()
print("energy in top 5:", (s[:5] ** 2).sum() / (s ** 2).sum())
