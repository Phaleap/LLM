# %% [markdown]
# # Fine-tuning & LoRA
#
# Build a LoRA layer, train it to absorb a weight change, and implement the SFT loss mask.

# %%
rng = np.random.default_rng(0)

# %% [markdown]
# ## Exercise 1: LoRA forward pass
# `y = x @ (W + (alpha/r) · B @ A)`, with `W (d_in, d_out)` frozen, `B (d_in, r)` and `A (r, d_out)`.
# With LoRA's standard init (one factor all zeros), the output must equal the original layer's.

# %%
def lora_forward(x, W, A, B, alpha, r):
    # TODO
    raise NotImplementedError

# %% [check]
_d, _r = 64, 4
_W = rng.normal(size=(_d, _d)); _x = rng.normal(size=(10, _d))
_A = rng.normal(size=(_r, _d)) * 0.01; _B = np.zeros((_d, _r))
check("starts identical to the base layer", lambda: np.allclose(lora_forward(_x, _W, _A, _B, 8, _r), _x @ _W))

# %% [solution]
def lora_forward(x, W, A, B, alpha, r):
    return x @ W + (alpha / r) * (x @ B) @ A

# %% [markdown]
# ## Exercise 2: trainable parameters
# Return `(full, lora, ratio)` for adapting one `d_in × d_out` matrix with rank `r`.

# %%
def lora_param_count(d_in, d_out, r):
    # TODO
    raise NotImplementedError

# %% [check]
check("4096², r=16", lambda: lora_param_count(4096, 4096, 16)[:2] == (16_777_216, 131_072))

# %% [solution]
def lora_param_count(d_in, d_out, r):
    full, lora = d_in * d_out, r * (d_in + d_out)
    return full, lora, lora / full

# %% [markdown]
# ## Exercise 3: train LoRA by gradient descent
# A "fine-tuned" layer has weights `W + Δ`, where Δ is low-rank. Learn `A, B` so the LoRA layer matches the target
# outputs. Loss: MSE. Return the final loss.
# Gradients for `pred = x@W + s·(x@B)@A` with the loss averaged over all output entries:
# `G = 2(pred - y) / pred.size`, then `dA = s·(x@B)ᵀ G` and `dB = s·xᵀ (G Aᵀ)`.
# **Experiment afterwards:** try `lr=5`. What happens, and why?

# %%
true_delta = rng.normal(size=(_d, 2)) @ rng.normal(size=(2, _d)) * 0.1   # rank-2 change
X_train = rng.normal(size=(256, _d))
Y_train = X_train @ (_W + true_delta)

def train_lora(r=4, alpha=4, lr=1.0, steps=800, seed=1):
    # TODO
    raise NotImplementedError

# %% [check]
check("learns the low-rank update", lambda: train_lora() < 0.01 * ((X_train @ true_delta) ** 2).mean())

# %% [solution]
def train_lora(r=4, alpha=4, lr=1.0, steps=800, seed=1):
    g = np.random.default_rng(seed)
    A = g.normal(size=(r, _d)) * 0.1
    B = np.zeros((_d, r))           # B = 0 → the adapter starts as a no-op
    s = alpha / r
    for _ in range(steps):
        XB = X_train @ B
        pred = X_train @ _W + s * XB @ A
        G = 2 * (pred - Y_train) / pred.size
        dA = s * XB.T @ G
        dB = s * X_train.T @ (G @ A.T)
        A -= lr * dA
        B -= lr * dB
    return float(((X_train @ _W + s * (X_train @ B) @ A - Y_train) ** 2).mean())

# %% [markdown]
# ## Exercise 4: the SFT loss mask
# In SFT, you only train on the **response** tokens. Given per-token losses and the prompt length, return the mean
# loss over response tokens only.

# %%
def sft_loss(token_losses, prompt_len):
    # TODO
    raise NotImplementedError

# %% [check]
check("ignores the prompt", lambda: sft_loss(np.array([9.0, 9.0, 9.0, 1.0, 2.0, 3.0]), 3) == 2.0)

# %% [solution]
def sft_loss(token_losses, prompt_len):
    return float(np.asarray(token_losses)[prompt_len:].mean())
