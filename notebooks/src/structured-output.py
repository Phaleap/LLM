# %% [markdown]
# # Structured Output
#
# The pattern is constrain → validate → recover. You'll write the validator and the retry loop against a
# **fake model** that makes realistic mistakes, then swap in real Gemini with a JSON schema.

# %%
import json
import re

# %% [markdown]
# ## Exercise 1: validate an invoice
# Return a list of error strings (an empty list means valid). Rules:
# - keys: `isInvoice` (bool), `vendor` (str or None), `date` (`YYYY-MM-DD` or None), `currency` ("USD", "KHR" or None), `total` (number ≥ 0 or None)
# - **business rule:** if `subtotal` and `tax` are both present, `subtotal + tax` must equal `total`

# %%
def validate_invoice(d):
    # TODO
    raise NotImplementedError

# %% [check]
_good = {"isInvoice": True, "vendor": "Lucky Mart", "date": "2026-03-12", "currency": "KHR", "total": 45000}
check("valid passes", lambda: validate_invoice(_good) == [])
check("bad date", lambda: len(validate_invoice({**_good, "date": "12/03/2026"})) == 1)
check("bad currency", lambda: len(validate_invoice({**_good, "currency": "EUR"})) == 1)
check("nulls allowed", lambda: validate_invoice({**_good, "vendor": None, "total": None}) == [])
check("arithmetic rule", lambda: len(validate_invoice({**_good, "subtotal": 100, "tax": 10, "total": 120})) == 1)

# %% [solution]
def validate_invoice(d):
    errs = []
    if not isinstance(d.get("isInvoice"), bool):
        errs.append("isInvoice must be a boolean")
    if d.get("vendor") is not None and not isinstance(d["vendor"], str):
        errs.append("vendor must be a string or null")
    if d.get("date") is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d["date"])):
        errs.append("date must be YYYY-MM-DD or null")
    if d.get("currency") not in ("USD", "KHR", None):
        errs.append("currency must be USD, KHR or null")
    t = d.get("total")
    if t is not None and (not isinstance(t, (int, float)) or t < 0):
        errs.append("total must be a non-negative number or null")
    if "subtotal" in d and "tax" in d and t is not None and abs(d["subtotal"] + d["tax"] - t) > 0.005:
        errs.append("subtotal + tax must equal total")
    return errs

# %% [markdown]
# ## Exercise 2: parse, validate, retry
# `llm(prompt) -> str` is any model function. Call it; if the output isn't valid JSON or fails validation, call it
# again with the error appended to the prompt. Give up after `attempts` tries by raising `ValueError`.
# Return `(data, attempts_used)`.

# %%
def extract(llm, text, attempts=3):
    # TODO
    raise NotImplementedError

# %% [check]
def _fake_model():
    replies = iter([
        "Sure! Here is the JSON: {oops",                                            # not JSON
        '{"isInvoice": true, "vendor": "Lucky Mart", "date": "12/03/2026", "currency": "KHR", "total": 45000}',  # bad date
        '{"isInvoice": true, "vendor": "Lucky Mart", "date": "2026-03-12", "currency": "KHR", "total": 45000}',  # ok
    ])
    seen = []
    def llm(prompt):
        seen.append(prompt)
        return next(replies)
    return llm, seen
check("succeeds on 3rd try", lambda: extract(_fake_model()[0], "Lucky Mart ...")[1] == 3)
check("feeds the error back", lambda: (lambda m: (extract(m[0], "x"), "date" in m[1][2])[1])(_fake_model()))

def _gives_up():
    try:
        extract(lambda p: "nope", "x", attempts=2)
    except ValueError:
        return True
    return False
check("gives up loudly", _gives_up)

# %% [solution]
def extract(llm, text, attempts=3):
    prompt, last = f"Extract the invoice as JSON.\n\n{text}", ""
    for i in range(1, attempts + 1):
        raw = llm(prompt + (f"\n\nYour previous output was invalid: {last}. Return only valid JSON." if last else ""))
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            last = f"not JSON ({e.msg})"
            continue
        errs = validate_invoice(data)
        if not errs:
            return data, i
        last = "; ".join(errs)
    raise ValueError(f"extraction failed after {attempts} attempts: {last}")

# %% [markdown]
# ## With Gemini: schema-constrained output (needs an API key)
# Constrained decoding makes JSON syntax errors essentially impossible, but your validator still catches
# rule violations.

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

schema = {
    "type": "object",
    "properties": {
        "isInvoice": {"type": "boolean"},
        "vendor": {"type": ["string", "null"]},
        "date": {"type": ["string", "null"], "description": "YYYY-MM-DD"},
        "currency": {"type": ["string", "null"], "enum": ["USD", "KHR", None]},
        "total": {"type": ["number", "null"]},
    },
    "required": ["isInvoice", "vendor", "date", "currency", "total"],
}

def gemini(prompt):
    r = client.models.generate_content(
        model="gemini-2.5-flash", contents=prompt,
        config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json",
                                           response_json_schema=schema))
    return r.text

for doc in ["Lucky Mart 12/03/2026 Total 45.000៛", "Meeting moved to 3pm"]:
    print(doc, "→", extract(gemini, doc))
