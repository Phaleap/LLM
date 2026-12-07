# %% [markdown]
# # Embeddings & semantic search
#
# First you'll build search with a classic sparse vector (TF-IDF) and see where it fails. Then (optional)
# you'll compare it with real neural embeddings from Gemini.

# %%
import re
from collections import Counter

docs = [
    "Invoice total amount due is 1,240 USD, payable within 30 days.",
    "Our office opens at 9am and closes at 5pm on weekdays.",
    "Please pay the outstanding balance by bank transfer or ABA.",
    "The team holiday party is on Friday evening.",
    "Late payments incur a 2% fee per month on the unpaid amount.",
]

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())

# %% [markdown]
# ## Exercise 1: TF-IDF vectors
# Build a vocabulary from `docs`. Each document becomes a vector where entry j is
# `tf(term_j, doc) * idf(term_j)`, with `idf = log(N / df)`. Return `(matrix, vocab)`, where `vocab` is a list.

# %%
def tfidf(docs):
    # TODO
    raise NotImplementedError

# %% [check]
check("shape", lambda: (lambda M, V: M.shape == (len(docs), len(V)))(*tfidf(docs)))
check("rare words weigh more", lambda: (lambda M, V: M[3, V.index("holiday")] > M[0, V.index("amount")])(*tfidf(docs)))

# %% [solution]
def tfidf(docs):
    toks = [tokenize(d) for d in docs]
    vocab = sorted({t for ts in toks for t in ts})
    index = {t: i for i, t in enumerate(vocab)}
    N = len(docs)
    df = Counter(t for ts in toks for t in set(ts))
    M = np.zeros((N, len(vocab)))
    for i, ts in enumerate(toks):
        for t, c in Counter(ts).items():
            M[i, index[t]] = c * np.log(N / df[t])
    return M, vocab

# %% [markdown]
# ## Exercise 2: search
# Embed the query with the same vocabulary (ignore unknown words), then return the doc indices ranked by cosine similarity.

# %%
def search(query, docs, k=2):
    # TODO
    raise NotImplementedError

# %% [check]
check("finds the late-fee doc", lambda: search("late fee on unpaid amount", docs)[0] == 4)

# %% [solution]
def search(query, docs, k=2):
    M, vocab = tfidf(docs)
    index = {t: i for i, t in enumerate(vocab)}
    N = len(docs)
    df = (M > 0).sum(axis=0)
    q = np.zeros(len(vocab))
    for t, c in Counter(tokenize(query)).items():
        if t in index:
            q[index[t]] = c * np.log(N / df[index[t]])
    sims = (M @ q) / (np.linalg.norm(M, axis=1) * (np.linalg.norm(q) + 1e-12) + 1e-12)
    return list(np.argsort(-sims)[:k])

# %% [markdown]
# ## Exercise 3: where keyword vectors fail
# Find a query that *means* the same as document 2 ("pay the outstanding balance") but shares **no words**
# with it. Return it as a string. TF-IDF can't match it; neural embeddings usually can.

# %%
def paraphrase_query():
    # TODO: e.g. something about "settling what I owe"
    raise NotImplementedError

# %% [check]
check("no shared words with doc 2", lambda: not set(tokenize(paraphrase_query())) & set(tokenize(docs[2])))

# %% [solution]
def paraphrase_query():
    return "how do I settle what I owe"

# %% [markdown]
# ## Neural embeddings with Gemini (needs a free API key)
# In Colab: 🔑 Secrets → add `GEMINI_API_KEY` (get one at aistudio.google.com) → allow this notebook.

# %% [colab]
!pip install -q google-genai

# %% [api]
import os
from google import genai
try:
    from google.colab import userdata
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass
client = genai.Client()

def embed(texts):
    res = client.models.embed_content(model="gemini-embedding-001", contents=texts)
    E = np.array([e.values for e in res.embeddings])
    return E / np.linalg.norm(E, axis=1, keepdims=True)

D = embed(docs)
q = embed([paraphrase_query()])[0]
print("ranking with neural embeddings:", np.argsort(-(D @ q)))
