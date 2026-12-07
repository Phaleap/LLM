# %% [markdown]
# # Statistics: Mean, Variance, Sampling
#
# Tools for deciding whether "model B is better" is real or just noise.

# %%
rng = np.random.default_rng(0)

# %% [markdown]
# ## Exercise 1: summary statistics
# Return a dict with `mean`, `median`, `std` (sample, ddof=1) and `p95` for latency data.

# %%
latency = np.concatenate([rng.normal(120, 10, 990), rng.normal(2500, 300, 10)])

def summarize(x):
    # TODO
    raise NotImplementedError

# %% [check]
check("median is robust", lambda: abs(summarize(latency)["median"] - 120) < 3)
check("mean is pulled up", lambda: summarize(latency)["mean"] > 140)
check("p95", lambda: abs(summarize(latency)["p95"] - np.percentile(latency, 95)) < 1e-9)
check("sample std", lambda: abs(summarize(latency)["std"] - latency.std(ddof=1)) < 1e-9)

# %% [solution]
def summarize(x):
    return {"mean": x.mean(), "median": np.median(x), "std": x.std(ddof=1), "p95": np.percentile(x, 95)}

# %% [markdown]
# ## Exercise 2: confidence interval for accuracy
# Return the 95% interval `(low, high)` = p ± 1.96·sqrt(p(1-p)/n).

# %%
def accuracy_ci(correct, n):
    # TODO
    raise NotImplementedError

# %% [check]
check("82/100", lambda: np.allclose(accuracy_ci(82, 100), (0.7447, 0.8953), atol=1e-3))
check("narrower with more data", lambda: np.ptp(accuracy_ci(820, 1000)) < np.ptp(accuracy_ci(82, 100)) / 3)

# %% [solution]
def accuracy_ci(correct, n):
    p = correct / n
    m = 1.96 * np.sqrt(p * (1 - p) / n)
    return p - m, p + m

# %% [markdown]
# ## Exercise 3: permutation test
# `a` and `b` are arrays of 0/1 (incorrect/correct) for two prompts on different eval cases.
# Return the two-sided p-value for the gap in their means, using `n_perm` random shuffles.

# %%
def permutation_test(a, b, n_perm=5_000, seed=0):
    # TODO: pool, shuffle, split, record gaps; p = fraction with |gap| >= |observed|
    raise NotImplementedError

# %% [check]
_a = (rng.random(200) < 0.80).astype(int)
_b = (rng.random(200) < 0.82).astype(int)
_big = (rng.random(2000) < 0.70).astype(int), (rng.random(2000) < 0.80).astype(int)
check("small gap is not significant", lambda: permutation_test(_a, _b) > 0.05)
check("large gap is significant", lambda: permutation_test(*_big) < 0.01)

# %% [solution]
def permutation_test(a, b, n_perm=5_000, seed=0):
    r = np.random.default_rng(seed)
    observed = b.mean() - a.mean()
    pooled = np.concatenate([a, b]).astype(float)
    gaps = np.empty(n_perm)
    for i in range(n_perm):
        r.shuffle(pooled)
        gaps[i] = pooled[len(a):].mean() - pooled[:len(a)].mean()
    return (np.abs(gaps) >= abs(observed)).mean()

# %% [markdown]
# ## Experiment: how big an eval set do you need?
# For a true accuracy of 0.8, see how much measured accuracy varies at different eval sizes.

# %%
for n in (50, 200, 1000):
    runs = (rng.random((2000, n)) < 0.8).mean(axis=1)
    print(f"n={n:<5} measured accuracy ranges ~{np.percentile(runs, 2.5):.3f}–{np.percentile(runs, 97.5):.3f}")
