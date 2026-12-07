# %% [markdown]
# # Alignment: reward models and DPO
#
# Implement the Bradley–Terry preference probability, a reward-model loss, the KL-penalized RLHF objective,
# and the DPO loss.

# %%
def sigmoid(x):
    return 1 / (1 + np.exp(-x))

# %% [markdown]
# ## Exercise 1: Bradley–Terry
# A reward model gives scores `r_chosen` and `r_rejected`. The probability that a human prefers the chosen
# answer is `sigmoid(r_chosen - r_rejected)`. Return the reward-model **loss**: `-log` of that probability.

# %%
def reward_model_loss(r_chosen, r_rejected):
    # TODO
    raise NotImplementedError

# %% [check]
check("equal rewards → log 2", lambda: abs(reward_model_loss(1.0, 1.0) - np.log(2)) < 1e-9)
check("correct ranking → small loss", lambda: reward_model_loss(3.0, -1.0) < 0.05)

# %% [solution]
def reward_model_loss(r_chosen, r_rejected):
    return float(-np.log(sigmoid(r_chosen - r_rejected)))

# %% [markdown]
# ## Exercise 2: the RLHF objective with a KL penalty
# For one sampled answer: `objective = reward - beta * (logp_policy - logp_ref)`. (Summed log-probs of the answer;
# their difference estimates the KL.)

# %%
def rlhf_objective(reward, logp_policy, logp_ref, beta=0.1):
    # TODO
    raise NotImplementedError

# %% [check]
check("no drift = reward", lambda: rlhf_objective(2.0, -10.0, -10.0) == 2.0)
check("drift is penalized", lambda: rlhf_objective(2.0, -5.0, -15.0, beta=0.1) == 1.0)

# %% [solution]
def rlhf_objective(reward, logp_policy, logp_ref, beta=0.1):
    return reward - beta * (logp_policy - logp_ref)

# %% [markdown]
# ## Exercise 3: DPO loss
# `-log σ(β[(logπ(y_w) - logπ_ref(y_w)) - (logπ(y_l) - logπ_ref(y_l))])`

# %%
def dpo_loss(lp_w, lp_l, ref_w, ref_l, beta=0.1):
    # TODO
    raise NotImplementedError

# %% [check]
check("policy == reference → log 2", lambda: abs(dpo_loss(-10, -12, -10, -12) - np.log(2)) < 1e-9)
check("moving toward chosen lowers loss", lambda: dpo_loss(-8, -14, -10, -12) < np.log(2))
check("moving toward rejected raises loss", lambda: dpo_loss(-12, -10, -10, -12) > np.log(2))

# %% [solution]
def dpo_loss(lp_w, lp_l, ref_w, ref_l, beta=0.1):
    margin = (lp_w - ref_w) - (lp_l - ref_l)
    return float(-np.log(sigmoid(beta * margin)))

# %% [markdown]
# ## Experiment: what β does
# Plot the DPO loss against the log-ratio margin for several β values. Higher β pushes harder on small margins.

# %%
import matplotlib.pyplot as plt
m = np.linspace(-20, 20, 200)
for beta in (0.05, 0.1, 0.5):
    plt.plot(m, -np.log(sigmoid(beta * m)), label=f"β={beta}")
plt.xlabel("margin (chosen vs rejected, relative to reference)"); plt.ylabel("loss"); plt.legend(); plt.show()
