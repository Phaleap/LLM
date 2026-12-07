"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

type Entry = { slug: string; title: string; summary: string; tags: string[]; track: string; color: string; planned: boolean };

// Client-side search over a small in-memory index. Scoring is deliberately
// simple: every query word must match somewhere; title hits rank above tags,
// tags above summary. Fine for hundreds of topics; swap for Pagefind beyond that.
function score(e: Entry, words: string[]): number {
  let s = 0;
  const title = e.title.toLowerCase();
  const tags = e.tags.join(" ").toLowerCase();
  const summary = e.summary.toLowerCase();
  for (const w of words) {
    if (title.includes(w)) s += title.startsWith(w) ? 6 : 4;
    else if (tags.includes(w)) s += 2;
    else if (summary.includes(w)) s += 1;
    else return 0;
  }
  return s;
}

export function Search({ index }: { index: Entry[] }) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const openRef = useRef(open);
  useEffect(() => {
    openRef.current = open;
  }, [open]);

  const results = useMemo(() => {
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) return index.filter((e) => !e.planned).slice(0, 8);
    return index
      .map((e) => ({ e, s: score(e, words) }))
      .filter((r) => r.s > 0)
      // Written topics rank above planned ones with the same score.
      .sort((a, b) => b.s - a.s || Number(a.e.planned) - Number(b.e.planned))
      .slice(0, 8)
      .map((r) => r.e);
  }, [q, index]);

  useEffect(() => {
    function onKey(ev: KeyboardEvent) {
      if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {
        ev.preventDefault();
        if (openRef.current) setOpen(false);
        else show();
      } else if (ev.key === "/" && !(ev.target instanceof HTMLInputElement)) {
        ev.preventDefault();
        show();
      } else if (ev.key === "Escape") {
        setOpen(false);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // Reset state when opening (in the event, not an effect, to avoid an extra render).
  function show() {
    setQ("");
    setActive(0);
    setOpen(true);
  }

  function go(slug: string) {
    setOpen(false);
    router.push(`/topics/${slug}`);
  }

  return (
    <>
      <button
        onClick={show}
        className="flex items-center gap-3 rounded-lg border border-line bg-bg-elev px-3 py-1.5 text-sm text-faint hover:text-muted"
      >
        <span>Search topics…</span>
        <kbd className="rounded border border-line px-1.5 text-[11px]">Ctrl K</kbd>
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 px-4 pt-[12vh]"
          onMouseDown={() => setOpen(false)}
        >
          <div
            className="w-full max-w-xl overflow-hidden rounded-2xl border border-line bg-bg-elev shadow-2xl"
            onMouseDown={(e) => e.stopPropagation()}
          >
            <input
              ref={inputRef}
              autoFocus
              value={q}
              onChange={(e) => {
                setQ(e.target.value);
                setActive(0);
              }}
              onKeyDown={(e) => {
                if (e.key === "ArrowDown") {
                  e.preventDefault();
                  setActive((a) => Math.min(a + 1, results.length - 1));
                } else if (e.key === "ArrowUp") {
                  e.preventDefault();
                  setActive((a) => Math.max(a - 1, 0));
                } else if (e.key === "Enter" && results[active]) {
                  go(results[active].slug);
                }
              }}
              placeholder="Search: attention, rag, lora, evals…"
              className="w-full border-b border-line bg-transparent px-5 py-4 text-base outline-none placeholder:text-faint"
            />
            <ul className="max-h-[50vh] overflow-y-auto p-2">
              {results.length === 0 && <li className="px-3 py-6 text-center text-sm text-faint">No topics match.</li>}
              {results.map((r, i) => (
                <li key={r.slug}>
                  <Link
                    href={`/topics/${r.slug}`}
                    onClick={() => setOpen(false)}
                    onMouseEnter={() => setActive(i)}
                    className={`block rounded-lg px-3 py-2.5 ${i === active ? "bg-bg-soft" : ""}`}
                  >
                    <div className="flex items-center gap-2 text-sm font-medium">
                      <span className="h-2 w-2 rounded-full" style={{ background: r.color }} />
                      <span className={r.planned ? "text-muted" : ""}>{r.title}</span>
                      {r.planned && <span className="rounded border border-dashed border-line px-1.5 text-[10px] font-normal text-faint">planned</span>}
                      <span className="ml-auto text-xs font-normal text-faint">{r.track}</span>
                    </div>
                    <p className="mt-0.5 line-clamp-1 pl-4 text-xs text-muted">{r.summary}</p>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </>
  );
}
