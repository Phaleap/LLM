# %% [markdown]
# # Probability Basics
#
# Use simulation to build intuition, then check it against Bayes' rule.

# %%
rng = np.random.default_rng(0)

# %% [markdown]
# ## Exercise 1: simulate two dice
# Estimate P(sum = 7) from `n` simulated rolls of two dice.

# %%
def p_sum_seven(n=200_000):
    # TODO: use rng.integers(1, 7, size=...)
    raise NotImplementedError

# %% [check]
check("≈ 1/6", lambda: abs(p_sum_seven() - 1 / 6) < 0.005)

# %% [solution]
def p_sum_seven(n=200_000):
    d = rng.integers(1, 7, size=(n, 2))
    return (d.sum(axis=1) == 7).mean()

# %% [markdown]
# ## Exercise 2: Bayes' rule
# Return P(A | B) given P(B | A), P(A) and P(B | not A).

# %%
def bayes(p_b_given_a, p_a, p_b_given_not_a):
    # TODO
    raise NotImplementedError

# %% [check]
check("fraud example ≈ 0.20", lambda: abs(bayes(0.99, 0.005, 0.02) - 0.1991) < 1e-3)
check("spam example = 0.8", lambda: abs(bayes(0.30, 0.40, 0.05) - 0.8) < 1e-9)

# %% [solution]
def bayes(p_b_given_a, p_a, p_b_given_not_a):
    p_b = p_b_given_a * p_a + p_b_given_not_a * (1 - p_a)
    return p_b_given_a * p_a / p_b

# %% [markdown]
# ## Exercise 3: verify Bayes by simulation
# Simulate `n` transactions: fraud with probability 0.005; a flag fires with probability 0.99 for fraud
# and 0.02 otherwise. Return the fraction of **flagged** transactions that are fraud.

# %%
def simulate_fraud(n=2_000_000):
    # TODO
    raise NotImplementedError

# %% [check]
check("simulation agrees with Bayes", lambda: abs(simulate_fraud() - 0.1991) < 0.01)

# %% [solution]
def simulate_fraud(n=2_000_000):
    fraud = rng.random(n) < 0.005
    flag = np.where(fraud, rng.random(n) < 0.99, rng.random(n) < 0.02)
    return fraud[flag].mean()

# %% [markdown]
# ## Experiment: the Gaussian
# Sample 10,000 values from N(170, 8²) (heights in cm). What fraction lies within 1 standard deviation?
# (The answer should be ≈ 68%.)

# %%
import matplotlib.pyplot as plt
h = rng.normal(170, 8, 10_000)
print("within 1σ:", (np.abs(h - 170) < 8).mean())
plt.hist(h, bins=50); plt.show()
