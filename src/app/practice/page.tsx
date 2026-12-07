import type { Metadata } from "next";
import Link from "next/link";
import { tracks } from "@/content/tracks";
import { topicsInTrack } from "@/lib/graph";
import { colabUrl, hasNotebook } from "@/lib/site";

export const metadata: Metadata = { title: "Practice" };

export default function PracticePage() {
  return (
    <div className="mx-auto max-w-4xl px-5 py-14">
      <h1 className="text-3xl font-semibold tracking-tight">Practice</h1>
      <p className="mt-2 max-w-2xl text-muted">
        Every written lesson ends with exercises on the page and a Google Colab notebook. Each
        notebook has coding tasks that check themselves (✅/❌), with solutions hidden until you
        ask for them.
      </p>

      <ol className="mt-8 grid gap-3 rounded-2xl border border-line bg-bg-elev p-5 text-sm text-muted sm:grid-cols-3">
        <li><span className="font-semibold text-fg">1. Read the lesson.</span> Answer the exercises at the bottom before revealing the answers.</li>
        <li><span className="font-semibold text-fg">2. Open in Colab.</span> Then use File → Save a copy in Drive, so your work is kept.</li>
        <li><span className="font-semibold text-fg">3. Code until ✅.</span> Predict each result first. Peek at the solution only after a real try.</li>
      </ol>

      <p className="mt-6 text-sm text-faint">
        Notebooks for API topics (prompting, RAG, agents…) need a free Gemini API key: add it in
        Colab under 🔑 Secrets as <code className="rounded bg-bg-soft px-1">GEMINI_API_KEY</code>.
        The offline exercises in those notebooks work without one.
      </p>

      {tracks.map((t) => {
        const list = topicsInTrack(t.id).filter((x) => hasNotebook(x.slug));
        if (!list.length) return null;
        return (
          <section key={t.id} className="mt-10">
            <h2 className="flex items-center gap-2 text-lg font-semibold tracking-tight">
              <span className="h-2.5 w-2.5 rounded-full" style={{ background: t.color }} />
              {t.title}
              <span className="text-sm font-normal text-faint">{list.length} notebooks</span>
            </h2>
            <ul className="mt-3 divide-y divide-line rounded-xl border border-line">
              {list.map((x) => (
                <li key={x.slug} className="flex items-center gap-4 px-4 py-3">
                  <div className="min-w-0 flex-1">
                    <Link href={`/topics/${x.slug}`} className="font-medium hover:text-white">{x.title}</Link>
                    <p className="truncate text-sm text-muted">{x.summary}</p>
                  </div>
                  <span className="hidden text-xs capitalize text-faint sm:block">{x.level}</span>
                  <a
                    href={colabUrl(x.slug)}
                    target="_blank"
                    rel="noreferrer"
                    className="shrink-0 rounded-lg border border-amber-400/40 px-3 py-1.5 text-sm font-medium text-amber-200 hover:bg-amber-400/10"
                  >
                    Colab ↗
                  </a>
                </li>
              ))}
            </ul>
          </section>
        );
      })}
    </div>
  );
}
