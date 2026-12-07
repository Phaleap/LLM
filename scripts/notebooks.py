"""Build and test the practice notebooks.

Notebooks are authored as plain Python files in notebooks/src/<slug>.py using
"percent" cell markers, because .py files diff and review well and .ipynb JSON
does not. This script turns them into Colab-ready .ipynb files.

Cell markers (one per line, at the start of a cell):
    # %% [markdown]   markdown cell; every line starts with "# "
    # %%              normal code cell
    # %% [solution]   code cell, collapsed in Colab behind a "Solution" title
    # %% [check]      code cell that grades an exercise with check(...)
    # %% [api]        needs network or an API key; skipped by `test`
    # %% [colab]      Colab-only (pip install, google.colab); skipped by `test`

Usage:
    python scripts/notebooks.py build   # write notebooks/*.ipynb + src/content/notebooks.json
    python scripts/notebooks.py test    # run every notebook offline with solutions applied
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "notebooks" / "src"
OUT = ROOT / "notebooks"
MANIFEST = ROOT / "src" / "content" / "notebooks.json"
SITE = "https://ai-hub-two-zeta.vercel.app"

MARKER = re.compile(r"^# %%(?:\s*\[(\w+)\])?\s*$")

SETUP = '''#@title ⚙️ Setup: run this cell first { display-mode: "form" }
import numpy as np
np.set_printoptions(precision=4, suppress=True)
_STRICT = False

def check(name, test):
    """Run test() and print ✅ / ❌. Exercises raise NotImplementedError until you solve them."""
    try:
        ok = test()
    except NotImplementedError:
        print(f"⏳ {name}: not implemented yet")
        if _STRICT: raise
        return
    except Exception as e:
        print(f"❌ {name}: {type(e).__name__}: {e}")
        if _STRICT: raise
        return
    if ok is False:
        print(f"❌ {name}: not quite. Read the hint and try again.")
        if _STRICT: raise AssertionError(name)
    else:
        print(f"✅ {name}")

print("Setup done.")'''


def parse(path: Path) -> list[tuple[str, str]]:
    """Split a percent-format file into (kind, source) cells."""
    cells: list[tuple[str, list[str]]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = MARKER.match(line)
        if m:
            cells.append((m.group(1) or "code", []))
        elif cells:
            cells[-1][1].append(line)
    out = []
    for kind, lines in cells:
        while lines and not lines[-1].strip():
            lines.pop()
        while lines and not lines[0].strip():
            lines.pop(0)
        if kind == "markdown":
            lines = [l[2:] if l.startswith("# ") else l.lstrip("#") for l in lines]
        if lines:
            out.append((kind, "\n".join(lines)))
    return out


def title_of(cells: list[tuple[str, str]], slug: str) -> str:
    for kind, src in cells:
        if kind == "markdown":
            for l in src.splitlines():
                if l.startswith("# "):
                    return l[2:].strip()
    return slug


def to_ipynb(slug: str, cells: list[tuple[str, str]]) -> dict:
    def md(src: str) -> dict:
        return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)}

    def code(src: str) -> dict:
        return {
            "cell_type": "code",
            "metadata": {},
            "execution_count": None,
            "outputs": [],
            "source": src.splitlines(keepends=True),
        }

    nb_cells = [
        md(
            f"*Practice notebook for [{title_of(cells, slug)}]({SITE}/topics/{slug}) on AI Atlas.*\n\n"
            "**How to use it:** run the setup cell, then work top to bottom. Each exercise has a "
            "`check` cell that prints ✅ or ❌. Solutions are hidden in collapsed cells: try first, "
            "then peek."
        ),
        code(SETUP),
    ]
    for kind, src in cells:
        if kind == "markdown":
            nb_cells.append(md(src))
        elif kind == "solution":
            nb_cells.append(code('#@title 💡 Solution (try it yourself first!) { display-mode: "form" }\n' + src))
        else:
            nb_cells.append(code(src))
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "colab": {"provenance": [], "toc_visible": True},
            "kernelspec": {"name": "python3", "display_name": "Python 3"},
            "language_info": {"name": "python"},
        },
        "cells": nb_cells,
    }


def build() -> None:
    slugs = []
    for path in sorted(SRC.glob("*.py")):
        slug = path.stem
        nb = to_ipynb(slug, parse(path))
        (OUT / f"{slug}.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        slugs.append(slug)
    MANIFEST.write_text(json.dumps(slugs, indent=2) + "\n", encoding="utf-8")
    print(f"Built {len(slugs)} notebooks → notebooks/*.ipynb, manifest → {MANIFEST.relative_to(ROOT)}")


def _stub_missing(name: str) -> None:
    """Let notebooks that plot run headless when matplotlib isn't installed locally."""
    try:
        __import__(name)
    except ImportError:
        class _Any:
            def __getattr__(self, _):
                return _Any()

            def __call__(self, *a, **k):
                return _Any()

            def __iter__(self):
                return iter([_Any(), _Any()])

        mod = types.ModuleType(name)
        mod.__getattr__ = lambda _: _Any()  # type: ignore[attr-defined]
        sys.modules[name] = mod
        sys.modules[name + ".pyplot"] = mod


def test(only: list[str]) -> int:
    _stub_missing("matplotlib")
    failures = 0
    paths = [p for p in sorted(SRC.glob("*.py")) if not only or p.stem in only]
    for path in paths:
        cells = parse(path)
        ns: dict = {"__name__": "__main__"}
        skipped = 0
        checks: list[str] = []
        log = io.StringIO()  # notebook output is noise here; shown only on failure
        try:
            with contextlib.redirect_stdout(log):
                exec(SETUP, ns)
                for kind, src in cells:
                    if kind == "markdown":
                        continue
                    if kind in ("api", "colab"):
                        skipped += 1
                        continue
                    if kind == "check":
                        checks.append(src)
                    exec(compile(src, f"{path.name}:{kind}", "exec"), ns)
                # All solutions have now replaced the stubs: every check must pass.
                ns["_STRICT"] = True
                for src in checks:
                    exec(src, ns)
            print(f"PASS {path.stem}  ({len(checks)} checks, {skipped} online-only cells skipped)")
        except Exception as e:  # noqa: BLE001
            failures += 1
            print(f"FAIL {path.stem}: {type(e).__name__}: {e}")
            print("  last output:", log.getvalue()[-600:].replace("\n", "\n  "))
    return failures


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # notebook output contains emoji; Windows consoles default to cp1252
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "test":
        sys.exit(1 if test(sys.argv[2:]) else 0)
    else:
        sys.exit(f"unknown command {cmd!r}")
