import { Suspense } from "react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { trackById, tracks, type TrackId } from "@/content/tracks";
import { topicsInTrack } from "@/lib/graph";
import { isPlanned } from "@/content/topics";
import { RoadmapGraph } from "@/components/roadmap-graph";
import { TopicCard } from "@/components/topic-card";

export function generateStaticParams() {
  return tracks.map((t) => ({ track: t.id }));
}

export async function generateMetadata({ params }: PageProps<"/tracks/[track]">): Promise<Metadata> {
  const { track } = await params;
  return { title: trackById.get(track as TrackId)?.title ?? "Track" };
}

// The page itself is a shared App Shell (no URL data), so one prefetch serves
// every link to this route. The slug-specific part reads `params` inside Suspense.
export default function TrackPage({ params }: PageProps<"/tracks/[track]">) {
  return (
    <Suspense fallback={<div className="mx-auto max-w-6xl px-5 py-12"><div className="h-10 w-2/3 animate-pulse rounded-lg bg-bg-elev" /><div className="mt-4 h-5 w-1/2 animate-pulse rounded bg-bg-elev" /></div>}>
      <TrackContent params={params} />
    </Suspense>
  );
}

async function TrackContent({ params }: { params: PageProps<"/tracks/[track]">["params"] }) {
  const { track: id } = await params;
  const track = trackById.get(id as TrackId);
  if (!track) notFound();
  const list = topicsInTrack(track.id);
  const written = list.filter((t) => !isPlanned(t));
  const planned = list.filter(isPlanned);

  return (
    <div className="mx-auto max-w-5xl px-5 py-14">
      <Link href="/tracks" className="text-sm text-faint hover:text-muted">← All tracks</Link>
      <div className="mt-4 h-1 w-12 rounded" style={{ background: track.color }} />
      <h1 className="mt-4 text-3xl font-semibold tracking-tight">{track.title}</h1>
      <p className="mt-2 max-w-2xl text-muted">{track.tagline}</p>
      <p className="mt-1 text-sm text-faint">{written.length}/{list.length} topics written</p>
      <div className="mt-8">
        <RoadmapGraph topics={list} />
      </div>
      {written.length > 0 && (
        <>
          <h2 className="mt-12 text-lg font-semibold tracking-tight">Written</h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {written.map((t) => <TopicCard key={t.slug} topic={t} />)}
          </div>
        </>
      )}
      {planned.length > 0 && (
        <>
          <h2 className="mt-12 text-lg font-semibold tracking-tight">Planned</h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {planned.map((t) => <TopicCard key={t.slug} topic={t} />)}
          </div>
        </>
      )}
    </div>
  );
}
