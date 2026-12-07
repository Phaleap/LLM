@AGENTS.md

# AI Atlas

A static learning site covering ML, LLMs and AI engineering. Next.js 16 (App Router, Turbopack,
Cache Components) + MDX + Tailwind v4. No database, no API routes.

## Architecture
- `src/content/tracks.ts`: the 6 tracks (id, order, color).
- `src/content/topics.ts`: **topic registry, the single source of truth** for structure. Each topic
  has `prereqs` (slugs), which form a DAG.
- `src/content/topics/<slug>.mdx`: topic bodies (no frontmatter; metadata lives in the registry).
- `src/content/glossary.ts`: terms, each optionally linked to a topic.
- `src/lib/graph.ts`: validates the DAG at build time (unknown slug, duplicate, cycle → build fails),
  computes depth, learning order, prev/next, unlocks, and the roadmap SVG layout.
- `src/app/topics/[slug]/page.tsx`: prerendered per slug; loads the MDX body with a dynamic import.
  `params` is read inside `<Suspense>` so client navigation stays instant (Next 16.3+ App Shell rule).
- `src/mdx-components.tsx`: global MDX components: `<Callout type="note|tip|warning">` and
  `<T slug="...">` for internal topic links.

- `src/content/topics-planned.ts`: ~100 **planned** topics (`status: "planned"`, no MDX yet). They get
  a page (summary, needs/unlocks) and are drawn dashed on the roadmap; prev/next skips them.
- The roadmap draws **one graph per track** (depth recomputed within the track); a topic page shows
  only its neighborhood (prereqs → topic → unlocks). Cross-track edges appear on topic pages.

## Writing a planned topic
1. Create `src/content/topics/<slug>.mdx`. Template: Intuition → math → code → common mistakes → further reading.
2. Move its entry from `topics-planned.ts` into `writtenTopics` in `topics.ts`, drop `status`, add `minutes`.
3. `npm run build`: the graph is checked and every page is prerendered.
A brand-new topic goes straight into `topics.ts` (or `topics-planned.ts` if not written yet).

## Practice
- In-page exercises: `<Exercise title="…" level="warm-up|core|stretch">question<Answer>…</Answer></Exercise>`
  under a `## Practice` heading at the end of each lesson.
- Colab notebooks are authored as `notebooks/src/<slug>.py` (percent format) and compiled to
  `notebooks/<slug>.ipynb` plus the manifest `src/content/notebooks.json`. **Commit all three**: Colab
  opens notebooks straight from GitHub (`src/lib/site.ts` builds the URL), and the site shows the
  "Open in Colab" card only for slugs in the manifest.
- Cell tags: `[markdown]`, `[solution]` (collapsed in Colab), `[check]` (uses `check(name, lambda: …)`
  from the auto-injected setup cell), `[api]` / `[colab]` (need a key or Colab; skipped in tests).
  Exercises are stub functions that `raise NotImplementedError`; the solution cell redefines them.
- `python scripts/notebooks.py test [slug…]` runs every notebook offline, then re-runs all checks in
  strict mode after the solutions are applied. Run it before `build`. Needs only numpy + pandas locally.
- `python scripts/notebooks.py build` regenerates the `.ipynb` files and the manifest.

## MDX gotchas
- A literal dollar sign in prose must be written `\$`, or remark-math treats it as inline math.
- `{` and `<` in prose are parsed as JSX. Use them only inside code, inline code or `$math$`
  (use `\lt` / `\gt` in math).
- Turbopack needs remark/rehype plugins as strings with serializable options (`next.config.ts`).

## Commands
- `npm run dev`, `npm run build`, `npm run lint`
