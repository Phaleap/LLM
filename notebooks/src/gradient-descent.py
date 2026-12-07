# %% [markdown]
# # Gradient Descent
#
# Train a linear model with full-batch and mini-batch gradient descent, then break it on
# purpose with bad learning rates.

# %%
rng = np.random.default_rng(0)
x = rng.uniform(-1, 1, 500)
y = 3 * x + 0.5 + rng.normal(0, 0.1, 500)

# %% [markdown]
# ## Exercise 1: one gradient step
# For the prediction `w*x + b` and the MSE loss, return the updated `(w, b)` after one step with learning rate `lr`.
# Gradients: `dL/dw = 2·mean(err·x)`, `dL/db = 2·mean(err)`, where `err = w*x + b - y`.

# %%
def step(w, b, x, y, lr):
    # TODO
    raise NotImplementedError

# %% [check]
check("first step from zero", lambda: np.allclose(step(0.0, 0.0, x, y, 0.1), (0.2 * (x * y).mean(), 0.2 * y.mean())))

# %% [solution]
def step(w, b, x, y, lr):
    err = w * x + b - y
    return w - lr * 2 * (err * x).mean(), b - lr * 2 * err.mean()

# %% [markdown]
# ## Exercise 2: training loop with mini-batches
# Run `steps` updates, each on a random batch of `batch` points. Return `(w, b, losses)`, where
# `losses` is the full-data MSE after each step.

# %%
def train(x, y, lr=0.1, steps=300, batch=32, seed=0):
    # TODO
    raise NotImplementedError

# %% [check]
check("recovers w≈3, b≈0.5", lambda: (lambda r: abs(r[0] - 3) < 0.1 and abs(r[1] - 0.5) < 0.1)(train(x, y)))
check("loss decreases", lambda: (lambda r: r[2][-1] < r[2][0] / 10)(train(x, y)))

# %% [solution]
def train(x, y, lr=0.1, steps=300, batch=32, seed=0):
    r = np.random.default_rng(seed)
    w = b = 0.0
    losses = []
    for _ in range(steps):
        idx = r.integers(0, len(x), batch)
        w, b = step(w, b, x[idx], y[idx], lr)
        losses.append(((w * x + b - y) ** 2).mean())
    return w, b, losses

# %% [markdown]
# ## Exercise 3: find the divergence threshold
# For `L(w) = w²`, the update is `w ← w - lr·2w`. Return the **smallest** learning rate in `candidates`
# for which |w| grows after 20 steps, starting from w = 1.

# %%
candidates = [0.1, 0.5, 0.9, 0.99, 1.01, 1.5]

def first_diverging(candidates):
    # TODO
    raise NotImplementedError

# %% [check]
check("diverges just above 1", lambda: first_diverging(candidates) == 1.01)

# %% [solution]
def first_diverging(candidates):
    for lr in candidates:
        w = 1.0
        for _ in range(20):
            w -= lr * 2 * w
        if abs(w) > 1:
            return lr

# %% [markdown]
# ## Experiment: learning-rate sweep
# Plot the loss curves for several learning rates. **Predict** which one diverges.

# %%
import matplotlib.pyplot as plt
for lr in (0.01, 0.1, 0.5, 1.2):
    try:
        plt.plot(train(x, y, lr=lr, steps=100)[2], label=f"lr={lr}")
    except NotImplementedError:
        pass
plt.yscale("log"); plt.legend(); plt.xlabel("step"); plt.ylabel("MSE"); plt.show()
