# %% [markdown]
# # Tool Calling & the agent loop
#
# You'll write the loop that turns "the model can request a function call" into an agent, with the safeguards
# that keep it cheap and safe. A **scripted fake model** lets you test it offline; the last section uses Gemini.

# %%
import json

INVOICES = {
    "1042": {"id": "1042", "customer": "Lucky Mart", "total": 45000, "currency": "KHR", "status": "overdue"},
    "1043": {"id": "1043", "customer": "ABC Shop", "total": 12.5, "currency": "USD", "status": "paid"},
}

def get_invoice(id: str):
    return INVOICES.get(id) or {"error": f"invoice {id} not found"}

def list_overdue():
    return [i["id"] for i in INVOICES.values() if i["status"] == "overdue"]

TOOLS = {"get_invoice": get_invoice, "list_overdue": list_overdue}

# %% [markdown]
# ## Exercise 1: run a tool call safely
# `call` is a dict `{"name": ..., "args": {...}}`. Run the tool and return its result. **Never raise**:
# an unknown tool or bad arguments should return `{"error": "..."}`, so the model can recover.

# %%
def run_tool(call, tools=TOOLS):
    # TODO
    raise NotImplementedError

# %% [check]
check("runs", lambda: run_tool({"name": "get_invoice", "args": {"id": "1042"}})["customer"] == "Lucky Mart")
check("unknown tool", lambda: "error" in run_tool({"name": "delete_everything", "args": {}}))
check("bad args", lambda: "error" in run_tool({"name": "get_invoice", "args": {"wrong": 1}}))

# %% [solution]
def run_tool(call, tools=TOOLS):
    fn = tools.get(call.get("name"))
    if fn is None:
        return {"error": f"unknown tool {call.get('name')!r}"}
    try:
        return fn(**call.get("args", {}))
    except TypeError as e:
        return {"error": f"bad arguments: {e}"}

# %% [markdown]
# ## Exercise 2: the agent loop
# `model(messages) -> dict` returns either `{"tool_calls": [call, ...]}` or `{"text": "final answer"}`.
# Loop: call the model; if it gives text, return it. Otherwise run each call, append
# `{"role": "tool", "name": ..., "content": json.dumps(result)}` to messages, and continue.
# Stop with `RuntimeError` after `max_steps` model calls.

# %%
def run_agent(model, question, max_steps=5):
    # TODO
    raise NotImplementedError

# %% [check]
def _scripted(replies):
    it = iter(replies)
    log = []
    def model(messages):
        log.append([m.copy() for m in messages])
        return next(it)
    return model, log

def _happy():
    model, log = _scripted([
        {"tool_calls": [{"name": "list_overdue", "args": {}}]},
        {"tool_calls": [{"name": "get_invoice", "args": {"id": "1042"}}]},
        {"text": "Invoice 1042 (Lucky Mart, 45,000 KHR) is overdue."},
    ])
    answer = run_agent(model, "Which invoices are overdue?")
    return answer.startswith("Invoice 1042") and log[2][-1]["role"] == "tool"
check("multi-step answer", _happy)

def _loops_forever():
    model, _ = _scripted([{"tool_calls": [{"name": "list_overdue", "args": {}}]}] * 100)
    try:
        run_agent(model, "loop", max_steps=4)
    except RuntimeError:
        return True
    return False
check("step limit", _loops_forever)

# %% [solution]
def run_agent(model, question, max_steps=5):
    messages = [{"role": "user", "content": question}]
    for _ in range(max_steps):
        reply = model(messages)
        if "text" in reply:
            return reply["text"]
        for call in reply["tool_calls"]:
            messages.append({"role": "assistant", "tool_call": call})
            messages.append({"role": "tool", "name": call["name"], "content": json.dumps(run_tool(call))})
    raise RuntimeError(f"agent exceeded {max_steps} steps")

# %% [markdown]
# ## Exercise 3: confirmation for dangerous tools
# Add a `refund` tool. Wrap it so it only runs when `confirmed=True` is passed by **your code** (after asking
# the user), never because the model asked. Return `{"error": "needs user confirmation"}` otherwise.

# %%
def refund(id: str):
    INVOICES[id]["status"] = "refunded"
    return {"ok": True}

def guarded(fn, confirmed):
    # TODO: return a function with the same arguments that refuses unless confirmed
    raise NotImplementedError

# %% [check]
check("blocked by default", lambda: "error" in guarded(refund, confirmed=False)(id="1043") and INVOICES["1043"]["status"] == "paid")

# %% [solution]
def guarded(fn, confirmed):
    def wrapper(**kwargs):
        if not confirmed:
            return {"error": "needs user confirmation"}
        return fn(**kwargs)
    return wrapper

# %% [markdown]
# ## With Gemini: real function calling (needs an API key)
# The SDK can call plain Python functions automatically: it reads their names, type hints and docstrings.
# Notice the docstrings are the "tool descriptions" the model sees.

# %% [colab]
!pip install -q google-genai

# %% [api]
import os
from google import genai
from google.genai import types
try:
    from google.colab import userdata
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass
client = genai.Client()

def get_invoice_tool(id: str) -> dict:
    """Fetch one invoice by its ID (for example "1042"). Returns customer, total, currency and status."""
    return get_invoice(id)

def list_overdue_tool() -> list:
    """List the IDs of all invoices that are past their due date."""
    return list_overdue()

r = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Which invoices are overdue, and how much does each customer owe?",
    config=types.GenerateContentConfig(tools=[get_invoice_tool, list_overdue_tool]),
)
print(r.text)
