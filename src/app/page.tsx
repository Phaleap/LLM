import Link from "next/link";
import { tracks } from "@/content/tracks";
import { isPlanned, topics } from "@/content/topics";
import { topicsInTrack, writtenTopics } from "@/lib/graph";
import { TopicCard } from "@/components/topic-card";

const startHere = ["tokenization", "embeddings", "prompting", "rag"];

export default function Home() {
  return (
    <div className="mx-auto max-w-6xl px-5">
      <section className="py-20 sm:py-28">
        <p className="text-sm font-medium text-accent-2">Machine learning → LLMs → AI engineering</p>
        <h1 className="mt-4 max-w-3xl text-4xl font-semibold leading-[1.1] tracking-tight sm:text-6xl">
          A map of modern AI, from first principles to production.
        </h1>
        <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted">
          Every topic explains the intuition, the math, and working code, then links to what you
          need first and what it unlocks next. Follow the roadmap or jump straight in.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/roadmap" className="rounded-lg bg-fg px-4 py-2.5 text-sm font-semibold text-bg hover:bg-white">
            Open the roadmap
          </Link>
          <Link href="/topics/tokenization" className="rounded-lg border border-line px-4 py-2.5 text-sm font-semibold hover:bg-bg-elev">
            Start with tokenization
          </Link>
        </div>
        <p className="mt-6 text-sm text-faint">{topics.length} topics on the map · {writtenTopics.length} written so far · {tracks.length} tracks</p>
      </section>

      <section className="pb-16">
        <h2 className="text-xl font-semibold tracking-tight">Start here</h2>
        <p className="mt-1 text-sm text-muted">The four ideas behind almost every LLM product.</p>
        <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {startHere.map((slug) => (
            <TopicCard key={slug} topic={topics.find((t) => t.slug === slug)!} />
          ))}
        </div>
      </section>

      <section className="pb-24">
        <h2 className="text-xl font-semibold tracking-tight">Tracks</h2>
        <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {tracks.map((t) => {
            const all = topicsInTrack(t.id);
            const written = all.filter((x) => !isPlanned(x)).length;
            return (
              <Link
                key={t.id}
                href={`/tracks/${t.id}`}
                className="group relative overflow-hidden rounded-xl border border-line bg-bg-elev p-5 hover:bg-bg-soft"
              >
                <div className="absolute inset-x-0 top-0 h-0.5" style={{ background: t.color }} />
                <p className="text-xs text-faint">Track {t.order}</p>
                <h3 className="mt-1 text-lg font-semibold tracking-tight">{t.title}</h3>
                <p className="mt-1 text-sm leading-relaxed text-muted">{t.tagline}</p>
                <p className="mt-4 text-xs text-faint">{written}/{all.length} topics written</p>
              </Link>
            );
          })}
        </div>
      </section>
    </div>
  );
}
