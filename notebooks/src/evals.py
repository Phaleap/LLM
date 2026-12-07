# %% [markdown]
# # Evals: test your AI feature like software
#
# Build a small eval harness: cases with categories, code graders, per-category scores, and a regression
# report comparing two versions of a system. The "systems" are fake extractors so it runs offline; plug in
# your real one later.

# %%
import re

CASES = [
    {"cat": "usd",       "input": "ABC Shop total $12.50",            "expect": {"currency": "USD", "total": 12.5}},
    {"cat": "usd",       "input": "Coffee 2x $3.50 = $7.00",          "expect": {"currency": "USD", "total": 7.0}},
    {"cat": "khr",       "input": "Lucky Mart Total 45,000៛",         "expect": {"currency": "KHR", "total": 45000}},
    {"cat": "khr",       "input": "Market 12.000 riel",               "expect": {"currency": "KHR", "total": 12000}},
    {"cat": "khr",       "input": "Total: 8 500៛",                    "expect": {"currency": "KHR", "total": 8500}},
    {"cat": "not_invoice", "input": "Meeting moved to 3pm",           "expect": {"isInvoice": False}},
]

def system_v1(text):
    """Baseline: last number in the text; '$' means USD."""
    nums = re.findall(r"\d+(?:[.,]\d+)?", text)
    if not nums:
        return {"isInvoice": False}
    total = float(nums[-1].replace(",", ""))
    return {"isInvoice": True, "currency": "USD" if "$" in text else "KHR", "total": total}

def system_v2(text):
    """'Improved': handles thousand separators for riel, but breaks USD decimals."""
    if not re.search(r"\d", text) or "pm" in text:
        return {"isInvoice": False}
    nums = re.findall(r"\d[\d.,\s]*\d|\d", text)
    total = float(re.sub(r"[.,\s]", "", nums[-1]))
    return {"isInvoice": True, "currency": "USD" if "$" in text else "KHR", "total": total}

# %% [markdown]
# ## Exercise 1: grade one case
# A case passes if **every** expected key matches the output exactly. Return `(passed, failures)`, where failures is
# a list like `["total: expected 12.5, got 1250.0"]`.

# %%
def grade(output, expect):
    # TODO
    raise NotImplementedError

# %% [check]
check("pass", lambda: grade({"currency": "USD", "total": 7.0, "extra": 1}, {"currency": "USD", "total": 7.0}) == (True, []))
check("fail message", lambda: grade({"total": 1250.0}, {"total": 12.5}) == (False, ["total: expected 12.5, got 1250.0"]))
check("missing key", lambda: grade({}, {"isInvoice": False})[0] is False)

# %% [solution]
def grade(output, expect):
    fails = [f"{k}: expected {v}, got {output.get(k)}" for k, v in expect.items() if output.get(k) != v]
    return not fails, fails

# %% [markdown]
# ## Exercise 2: run the suite
# Run `system` on every case. Return `{"overall": acc, "by_cat": {cat: acc}, "failures": [(input, [msgs])]}`.

# %%
def run_suite(system, cases=CASES):
    # TODO
    raise NotImplementedError

# %% [check]
check("v1 overall", lambda: abs(run_suite(system_v1)["overall"] - 3 / 6) < 1e-9)
check("v1 per category", lambda: (lambda b: b["usd"] == 1.0 and abs(b["khr"] - 1 / 3) < 1e-9 and b["not_invoice"] == 0.0)(run_suite(system_v1)["by_cat"]))

# %% [solution]
def run_suite(system, cases=CASES):
    by_cat, failures = {}, []
    for c in cases:
        ok, msgs = grade(system(c["input"]), c["expect"])
        by_cat.setdefault(c["cat"], []).append(ok)
        if not ok:
            failures.append((c["input"], msgs))
    flat = [ok for v in by_cat.values() for ok in v]
    return {"overall": sum(flat) / len(flat), "by_cat": {k: sum(v) / len(v) for k, v in by_cat.items()}, "failures": failures}

# %% [markdown]
# ## Exercise 3: the regression report
# Compare two runs. Return a list of categories whose score **dropped**, plus the overall change.
# **Predict first:** is v2 better or worse overall? Which category regresses?

# %%
def regressions(old, new):
    # TODO: return (overall_delta, [cats that got worse])
    raise NotImplementedError

# %% [check]
check("finds the USD regression", lambda: regressions(run_suite(system_v1), run_suite(system_v2))[1] == ["usd"])
check("overall improved anyway", lambda: regressions(run_suite(system_v1), run_suite(system_v2))[0] > 0)

# %% [solution]
def regressions(old, new):
    worse = [c for c in old["by_cat"] if new["by_cat"].get(c, 0) < old["by_cat"][c]]
    return new["overall"] - old["overall"], worse

# %%
try:
    v1, v2 = run_suite(system_v1), run_suite(system_v2)
    print("v1", v1["overall"], v1["by_cat"]); print("v2", v2["overall"], v2["by_cat"])
    print("regressions:", regressions(v1, v2))
    print("v2 failures:", v2["failures"])
    print("\nThe average went up, but USD broke completely. Would you ship v2?")
except NotImplementedError:
    pass

# %% [markdown]
# ## LLM-as-judge (needs an API key)
# For outputs without one right answer (tone, helpfulness), grade with a rubric. Always ask for the reasoning before the score.

# %% [colab]
!pip install -q google-genai

# %% [api]
import os, json
from google import genai
from google.genai import types
try:
    from google.colab import userdata
    os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass
client = genai.Client()

RUBRIC = """Score the support reply from 1 to 5.
5 = polite, answers the question, gives a next step. 3 = correct but curt or missing a next step. 1 = rude or wrong.
Return JSON: {"reasoning": "...", "score": n}"""

def judge(question, reply):
    r = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"{RUBRIC}\n\nCustomer: {question}\nReply: {reply}",
        config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json"))
    return json.loads(r.text)

print(judge("My invoice total looks wrong.", "Totals are always correct."))
print(judge("My invoice total looks wrong.", "Sorry about that! Could you send the invoice number? I'll check the line items and tax today."))
