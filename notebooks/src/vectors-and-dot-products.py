# %% [markdown]
# # Vectors & Dot Products
#
# You'll build the similarity functions that power semantic search, then use
# them to rank a tiny "document collection".

# %% [markdown]
# ## Exercise 1: dot product and norm
# Implement both **without** `np.dot`, `@` or `np.linalg`: use elementwise `*` and `.sum()`.

# %%
def dot(a, b):
    # TODO: sum of elementwise products
    raise NotImplementedError

def norm(a):
    # TODO: length of the vector = sqrt(a · a)
    raise NotImplementedError

# %% [check]
check("dot", lambda: dot(np.array([2, -1, 3]), np.array([1, 4, 0])) == -2)
check("norm", lambda: abs(norm(np.array([3.0, 4.0])) - 5) < 1e-9)

# %% [solution]
def dot(a, b):
    return (np.asarray(a) * np.asarray(b)).sum()

def norm(a):
    return np.sqrt(dot(a, a))

# %% [markdown]
# ## Exercise 2: cosine similarity
# Return a value in [-1, 1]. **Predict first:** what is cosine([1, 0], [0, 1])? And cosine([1, 1], [-2, -2])?

# %%
def cosine(a, b):
    # TODO
    raise NotImplementedError

# %% [check]
check("same direction", lambda: abs(cosine(np.array([1, 2, 3]), np.array([2, 4, 6])) - 1) < 1e-9)
check("orthogonal", lambda: abs(cosine(np.array([1, 0]), np.array([0, 1]))) < 1e-9)
check("opposite", lambda: abs(cosine(np.array([1, 1]), np.array([-2, -2])) + 1) < 1e-9)

# %% [solution]
def cosine(a, b):
    return dot(a, b) / (norm(a) * norm(b))

# %% [markdown]
# ## Exercise 3: rank documents for a query
# Each row of `docs` is a document vector. Return the **indices** of the top-k rows by cosine
# similarity to `query`, best first. Do it vectorized: normalize the rows, then one matrix-vector product.

# %%
docs = np.array([
    [0.9, 0.1, 0.0],   # 0: about invoices
    [0.1, 0.9, 0.1],   # 1: about holidays
    [0.8, 0.0, 0.3],   # 2: about invoices + payments
    [5.0, 5.0, 5.0],   # 3: long, generic vector
])
query = np.array([1.0, 0.0, 0.2])

def top_k(docs, query, k=2):
    # TODO: normalize rows of docs and the query, compute similarities, argsort descending
    raise NotImplementedError

# %% [check]
check("top-2 are the invoice docs", lambda: list(top_k(docs, query, 2)) == [2, 0])

# %% [solution]
def top_k(docs, query, k=2):
    D = docs / np.linalg.norm(docs, axis=1, keepdims=True)
    q = query / np.linalg.norm(query)
    sims = D @ q
    return np.argsort(-sims)[:k]

# %% [markdown]
# ## Experiment
# Rank with the **raw dot product** instead (`docs @ query`). Which document wins now, and why?
# That's the length bias from the lesson.

# %%
print("raw dot product ranking:", np.argsort(-(docs @ query)))
