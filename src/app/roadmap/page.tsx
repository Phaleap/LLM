import type { Metadata } from "next";
import Link from "next/link";
import { GraphLegend, RoadmapGraph } from "@/components/roadmap-graph";
import { topicsInTrack, writtenTopics } from "@/lib/graph";
import { isPlanned, topics } from "@/content/topics";
import { tracks } from "@/content/tracks";

export const metadata: Metadata = { title: "Roadmap" };

// One graph per track keeps each map readable at 100+ topics. Prerequisites
// that cross tracks are shown on each topic's own page.
export default function RoadmapPage() {
  const planned = topics.filter(isPlanned).length;
  return (
    <div className="mx-auto max-w-6xl px-5 py-14">
      <h1 className="text-3xl font-semibold tracking-tight">Roadmap</h1>
      <p className="mt-2 max-w-2xl text-muted">
        {topics.length} topics across {tracks.length} tracks: {writtenTopics.length} written,{" "}
        {planned} planned. Each line means &ldquo;learn the left one first&rdquo;. Click any box
        to open it.
      </p>

      <nav className="mt-6 flex flex-wrap gap-2">
        {tracks.map((t) => (
          <a key={t.id} href={`#${t.id}`} className="flex items-center gap-2 rounded-lg border border-line px-3 py-1.5 text-sm text-muted hover:text-fg">
            <span className="h-2 w-2 rounded-full" style={{ background: t.color }} />
            {t.title}
          </a>
        ))}
      </nav>
      <div className="mt-5">
        <GraphLegend />
      </div>

      {tracks.map((t) => {
        const list = topicsInTrack(t.id);
        const written = list.filter((x) => !isPlanned(x)).length;
        return (
          <section key={t.id} id={t.id} className="mt-14 scroll-mt-20">
            <div className="flex flex-wrap items-baseline gap-x-3">
              <h2 className="flex items-center gap-2 text-xl font-semibold tracking-tight">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: t.color }} />
                {t.order}. {t.title}
              </h2>
              <span className="text-sm text-faint">{written}/{list.length} written</span>
              <Link href={`/tracks/${t.id}`} className="ml-auto text-sm text-muted hover:text-fg">Track page →</Link>
            </div>
            <p className="mt-1 text-sm text-muted">{t.tagline}</p>
            <div className="mt-4">
              <RoadmapGraph topics={list} />
            </div>
          </section>
        );
      })}
    </div>
  );
}
