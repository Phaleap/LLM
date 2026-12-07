# %% [markdown]
# # Softmax & Probability
#
# You'll implement a numerically stable softmax, add temperature, and sample from it.

# %% [markdown]
# ## Exercise 1: stable softmax
# Subtract the max before `np.exp`, so large logits don't overflow.
# **Predict:** what does a naive version return for `[1000, 1001]`?

# %%
def softmax(z, T=1.0):
    # TODO: divide by T, subtract the max, exponentiate, normalize
    raise NotImplementedError

# %% [check]
check("sums to 1", lambda: abs(softmax(np.array([2.0, 1.0, -0.5])).sum() - 1) < 1e-9)
check("known values", lambda: np.allclose(softmax(np.array([2.0, 1.0, -0.5])), [0.6897, 0.2537, 0.0566], atol=1e-3))
check("no overflow", lambda: np.allclose(softmax(np.array([1000.0, 1001.0])), [0.2689, 0.7311], atol=1e-3))

# %% [solution]
def softmax(z, T=1.0):
    z = np.asarray(z, dtype=float) / T
    e = np.exp(z - z.max())
    return e / e.sum()

# %% [markdown]
# ## Exercise 2: temperature
# Return the probability of the **top** token at temperatures 0.2, 1.0 and 5.0 for the logits below.
# **Predict** the order before running.

# %%
logits = np.array([3.0, 2.0, 1.0, 0.0])

def top_prob_by_temperature(logits, temps=(0.2, 1.0, 5.0)):
    # TODO: return a list of the max probability at each temperature
    raise NotImplementedError

# %% [check]
check("sharper at low T", lambda: (lambda p: p[0] > p[1] > p[2])(top_prob_by_temperature(logits)))
check("T=0.2 is nearly greedy", lambda: top_prob_by_temperature(logits)[0] > 0.99)

# %% [solution]
def top_prob_by_temperature(logits, temps=(0.2, 1.0, 5.0)):
    return [softmax(logits, T).max() for T in temps]

# %% [markdown]
# ## Exercise 3: sample tokens
# Draw `n` samples (token indices) from `softmax(logits, T)` using `rng.choice`.
# Empirical frequencies should match the probabilities.

# %%
rng = np.random.default_rng(0)

def sample(logits, n, T=1.0):
    # TODO
    raise NotImplementedError

# %% [check]
check("frequencies match", lambda: np.allclose(np.bincount(sample(logits, 50_000), minlength=4) / 50_000, softmax(logits), atol=0.01))

# %% [solution]
def sample(logits, n, T=1.0):
    return rng.choice(len(logits), size=n, p=softmax(logits, T))

# %% [markdown]
# ## Experiment
# Plot the distribution at several temperatures.

# %%
import matplotlib.pyplot as plt
for T in (0.3, 1.0, 3.0):
    plt.plot(softmax(logits, T), marker="o", label=f"T={T}")
plt.xlabel("token"); plt.ylabel("probability"); plt.legend(); plt.show()
