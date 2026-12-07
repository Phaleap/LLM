# %% [markdown]
# # Derivatives & Gradients
#
# Build a numerical gradient checker, the tool for verifying any hand-written gradient,
# and use it on a real loss.

# %% [markdown]
# ## Exercise 1: numerical derivative
# Use the central difference `(f(x+h) - f(x-h)) / 2h`.

# %%
def derivative(f, x, h=1e-5):
    # TODO
    raise NotImplementedError

# %% [check]
check("x² at 3", lambda: abs(derivative(lambda x: x**2, 3.0) - 6) < 1e-6)
check("sin at 0", lambda: abs(derivative(np.sin, 0.0) - 1) < 1e-6)

# %% [solution]
def derivative(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)

# %% [markdown]
# ## Exercise 2: numerical gradient
# For `f: R^n → R`, nudge each coordinate in turn. Return an array with the same shape as `x`.

# %%
def numerical_grad(f, x, h=1e-5):
    # TODO
    raise NotImplementedError

# %% [check]
_f = lambda v: 3 * v[0]**2 + 2 * v[0] * v[1] + v[1]**3
check("gradient at (1, 2)", lambda: np.allclose(numerical_grad(_f, np.array([1.0, 2.0])), [10, 14], atol=1e-4))

# %% [solution]
def numerical_grad(f, x, h=1e-5):
    x = np.asarray(x, dtype=float)
    g = np.zeros_like(x)
    for i in range(x.size):
        e = np.zeros_like(x); e.flat[i] = h
        g.flat[i] = (f(x + e) - f(x - e)) / (2 * h)
    return g

# %% [markdown]
# ## Exercise 3: analytic gradient of MSE, then check it
# Loss `L(w) = mean((X @ w - y)²)`. Derive `∇L = (2/n) Xᵀ (X w - y)` and implement it.
# Then compare it with your numerical gradient: they should agree to about 6 decimals.

# %%
rng = np.random.default_rng(0)
X = rng.normal(size=(50, 3)); y = rng.normal(size=50); w = rng.normal(size=3)
mse = lambda w: ((X @ w - y) ** 2).mean()

def mse_grad(w):
    # TODO
    raise NotImplementedError

# %% [check]
check("analytic == numerical", lambda: np.allclose(mse_grad(w), numerical_grad(mse, w), atol=1e-6))

# %% [solution]
def mse_grad(w):
    return 2 / len(y) * X.T @ (X @ w - y)

# %% [markdown]
# ## Experiment: step size
# Too-large h is inaccurate, and too-small h suffers from floating-point rounding. Find the sweet spot.

# %%
for h in [1e-1, 1e-3, 1e-5, 1e-8, 1e-12]:
    print(f"h={h:<8g} error={abs((np.exp(1 + h) - np.exp(1 - h)) / (2 * h) - np.exp(1)):.2e}")
