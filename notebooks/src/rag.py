# %% [markdown]
# # RAG: build the whole pipeline
#
# Chunk → index → retrieve → build a cited prompt → measure retrieval quality. Retrieval here uses a small
# offline bag-of-words embedding so everything runs without a key; the last section swaps in Gemini.

# %%
import re
from collections import Counter

handbook = """# Payments
Invoices are due within 30 days of the issue date. Customers can pay by ABA, ACLEDA or bank transfer.
Late payments incur a fee of 2% per month on the unpaid balance.

# Refunds
Refunds are issued within 7 business days after approval. Digital services are non-refundable after delivery.

# Support hours
Support is available Monday to Friday, 8am to 5pm Phnom Penh time. Urgent issues can be reported by phone.

# Data retention
Customer documents are stored for 5 years, then deleted. Customers can request earlier deletion in writing."""

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())

# %% [markdown]
# ## Exercise 1: structure-aware chunking
# Split on markdown headings (`# ...`). Each chunk is a dict `{"id": i, "title": heading, "text": body}`, with the
# body stripped and the heading excluded.

# %%
def chunk_by_heading(doc):
    # TODO
    raise NotImplementedError

# %% [check]
check("4 chunks", lambda: len(chunk_by_heading(handbook)) == 4)
check("titles", lambda: [c["title"] for c in chunk_by_heading(handbook)] == ["Payments", "Refunds", "Support hours", "Data retention"])
check("bodies don't include headings", lambda: not any(c["text"].startswith("#") for c in chunk_by_heading(handbook)))

# %% [solution]
def chunk_by_heading(doc):
    chunks = []
    for i, part in enumerate(p for p in re.split(r"^# ", doc, flags=re.M) if p.strip()):
        title, _, body = part.partition("\n")
        chunks.append({"id": i, "title": title.strip(), "text": body.strip()})
    return chunks

# %% [markdown]
# ## Exercise 2: retrieve top-k
# Embed chunks as bag-of-words vectors (title + text) over a shared vocabulary, L2-normalize, and return the top-k
# chunk ids for a question by cosine similarity.

# %%
def build_index(chunks):
    vocab = sorted({t for c in chunks for t in tokenize(c["title"] + " " + c["text"])})
    index = {t: i for i, t in enumerate(vocab)}
    def embed(text):
        v = np.zeros(len(vocab))
        for t, n in Counter(tokenize(text)).items():
            if t in index:
                v[index[t]] = n
        return v / (np.linalg.norm(v) + 1e-12)
    M = np.array([embed(c["title"] + " " + c["text"]) for c in chunks])
    return M, embed

def retrieve(question, chunks, k=2):
    # TODO: use build_index
    raise NotImplementedError

# %% [check]
_chunks = lambda: chunk_by_heading(handbook)
check("late fee → Payments", lambda: retrieve("what is the fee for late payments", _chunks())[0] == 0)
check("refund timing → Refunds", lambda: retrieve("how many days until refunds are issued", _chunks())[0] == 1)

# %% [solution]
def retrieve(question, chunks, k=2):
    M, embed = build_index(chunks)
    return list(np.argsort(-(M @ embed(question)))[:k])

# %% [markdown]
# ## Exercise 3: the grounded prompt
# Build a prompt that numbers the sources `[1]`, `[2]`… (with their titles), tells the model to answer **only** from them
# and cite like [1], and says to reply "I don't know" if the sources don't contain the answer. The question goes last.

# %%
def rag_prompt(question, chunks, ids):
    # TODO
    raise NotImplementedError

# %% [check]
_rp = lambda: rag_prompt("When is support open?", _chunks(), [2, 0])
check("numbered sources", lambda: "[1] Support hours" in _rp() and "[2] Payments" in _rp())
check("I don't know path", lambda: "I don't know" in _rp())
check("question last", lambda: _rp().rstrip().endswith("When is support open?"))

# %% [solution]
def rag_prompt(question, chunks, ids):
    sources = "\n\n".join(f"[{n}] {chunks[i]['title']}\n{chunks[i]['text']}" for n, i in enumerate(ids, 1))
    return ("Answer using ONLY the sources below. Cite them like [1].\n"
            "If the sources don't contain the answer, say \"I don't know\".\n\n"
            f"<sources>\n{sources}\n</sources>\n\nQuestion: {question}")

# %% [markdown]
# ## Exercise 4: evaluate retrieval (recall@k)
# For each (question, correct chunk id) pair, is the correct id in the top-k? Return the fraction that are.

# %%
eval_set = [
    ("Can I pay with ACLEDA?", 0),
    ("Are digital services refundable?", 1),
    ("Is support open on Saturday?", 2),
    ("How long do you keep my documents?", 3),
    ("What happens if I pay after 30 days?", 0),
]

def recall_at_k(eval_set, chunks, k=1):
    # TODO
    raise NotImplementedError

# %% [check]
check("recall@2 is high", lambda: recall_at_k(eval_set, _chunks(), k=2) >= 0.8)
check("recall@4 is perfect", lambda: recall_at_k(eval_set, _chunks(), k=4) == 1.0)

# %% [solution]
def recall_at_k(eval_set, chunks, k=1):
    return sum(gold in retrieve(q, chunks, k) for q, gold in eval_set) / len(eval_set)

# %%
try:
    for k in (1, 2):
        print(f"recall@{k} = {recall_at_k(eval_set, _chunks(), k):.2f}")
    print("Which questions fail at k=1? Why? (Hint: which words do they share with the right chunk?)")
except NotImplementedError:
    pass

# %% [markdown]
# ## Generate the answer with Gemini (needs an API key)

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
chunks = chunk_by_heading(handbook)
for q in ["What is the late fee?", "Do you offer free shipping?"]:
    prompt = rag_prompt(q, chunks, retrieve(q, chunks, k=2))
    print(q, "→", client.models.generate_content(model="gemini-2.5-flash", contents=prompt).text, "\n")
