# %% [markdown]
# # Python, NumPy & pandas
#
# Three skills that make up most day-to-day ML code: shapes, vectorization and
# DataFrame aggregation.

# %%
import pandas as pd

# %% [markdown]
# ## Exercise 1: vectorize a loop
# Replace the loop with one NumPy expression. It should be 50× faster or more.

# %%
x = np.random.default_rng(0).normal(size=1_000_000)

def relu_squared_loop(x):
    out = []
    for v in x:
        out.append(v * v if v > 0 else 0.0)
    return np.array(out)

def relu_squared(x):
    # TODO: no Python loop
    raise NotImplementedError

# %% [check]
check("same result as the loop", lambda: np.allclose(relu_squared(x[:1000]), relu_squared_loop(x[:1000])))

# %% [solution]
def relu_squared(x):
    return np.maximum(x, 0) ** 2

# %%
import time
t = time.perf_counter(); relu_squared_loop(x); loop_s = time.perf_counter() - t
try:
    t = time.perf_counter(); relu_squared(x); vec_s = time.perf_counter() - t
    print(f"loop {loop_s:.3f}s · vectorized {vec_s:.4f}s · {loop_s / vec_s:.0f}× faster")
except NotImplementedError:
    print("Solve exercise 1 to see the speed-up.")

# %% [markdown]
# ## Exercise 2: standardize columns
# Make each column of `X` have mean 0 and std 1 using broadcasting (no loop over columns).

# %%
X = np.random.default_rng(1).normal(loc=[10, -5, 100], scale=[2, 0.5, 30], size=(500, 3))

def standardize(X):
    # TODO
    raise NotImplementedError

# %% [check]
check("means ≈ 0", lambda: np.allclose(standardize(X).mean(axis=0), 0, atol=1e-9))
check("stds ≈ 1", lambda: np.allclose(standardize(X).std(axis=0), 1, atol=1e-9))

# %% [solution]
def standardize(X):
    return (X - X.mean(axis=0)) / X.std(axis=0)

# %% [markdown]
# ## Exercise 3: pandas groupby
# Return a Series indexed by city with **total revenue** (`qty * price`), sorted descending.

# %%
sales = pd.DataFrame({
    "city":  ["Phnom Penh", "Siem Reap", "Phnom Penh", "Battambang", "Siem Reap"],
    "qty":   [3, 1, 5, 2, 4],
    "price": [10.0, 25.0, 10.0, 8.0, 25.0],
})

def revenue_by_city(df):
    # TODO: add a revenue column, group by city, sum, sort descending
    raise NotImplementedError

# %% [check]
check("totals", lambda: revenue_by_city(sales).to_dict() == {"Siem Reap": 125.0, "Phnom Penh": 80.0, "Battambang": 16.0})
check("sorted", lambda: list(revenue_by_city(sales).index) == ["Siem Reap", "Phnom Penh", "Battambang"])

# %% [solution]
def revenue_by_city(df):
    return (df.assign(revenue=df.qty * df.price)
              .groupby("city")["revenue"].sum()
              .sort_values(ascending=False))

# %% [markdown]
# ## Experiment: the shape trap
# **Predict** the shape of `a + b` before running.

# %%
a = np.arange(3)            # shape (3,)
b = np.arange(3)[:, None]   # shape (3, 1)
print((a + b).shape)        # broadcasting turns two "vectors" into a 3×3 matrix!
