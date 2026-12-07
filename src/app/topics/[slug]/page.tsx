import { Suspense } from "react";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { isPlanned, topics } from "@/content/topics";
import { trackById } from "@/content/tracks";
import { getNeighbors, getPrereqs, getTopic, getUnlocks, neighborhood } from "@/lib/graph";
import { RoadmapGraph } from "@/components/roadmap-graph";
import { ColabCard } from "@/components/colab-card";
import { hasNotebook } from "@/lib/site";

// Every topic is prerendered at build time. The MDX body is loaded with a
// dynamic import keyed by slug; the bundler sees the template and includes
// every file in src/content/topics/ as a possible chunk.

export function generateStaticParams() {
  return topics.map((t) => ({ slug: t.slug }));
}

export async function generateMetadata({ params }: PageProps<"/topics/[slug]">): Promise<Metadata> {
  const { slug } = await params;
  const t = getTopic(slug);
  return t ? { title: t.title, description: t.summary } : {};
}

// The page itself is a shared App Shell (no URL data), so one prefetch serves
// every link to this route. The slug-specific part reads `params` inside Suspense.
export default function TopicPage({ params }: PageProps<"/topics/[slug]">) {
  return (
    <Suspense fallback={<div className="mx-auto max-w-6xl px-5 py-12"><div className="h-10 w-2/3 animate-pulse rounded-lg bg-bg-elev" /><div className="mt-4 h-5 w-1/2 animate-pulse rounded bg-bg-elev" /></div>}>
      <TopicContent params={params} />
    </Suspense>
  );
}

async function TopicContent({ params }: { params: PageProps<"/topics/[slug]">["params"] }) {
  const { slug } = await params;
  const topic = getTopic(slug);
  if (!topic) notFound();

  // Planned topics have no MDX file, so only written ones are imported.
  const planned = isPlanned(topic);
  const Body = planned ? null : (await import(`@/content/topics/${slug}.mdx`)).default;
  const track = trackById.get(topic.track)!;
  const prereqs = getPrereqs(slug);
  const unlocks = getUnlocks(slug);
  const { prev, next } = getNeighbors(slug);

  return (
    <div className="mx-auto grid max-w-6xl gap-12 px-5 py-12 lg:grid-cols-[minmax(0,1fr)_260px]">
      <article className="min-w-0">
        <nav className="flex items-center gap-2 text-sm text-faint">
          <Link href={`/tracks/${track.id}`} className="flex items-center gap-2 hover:text-muted">
            <span className="h-2 w-2 rounded-full" style={{ background: track.color }} />
            {track.title}
          </Link>
          <span>/</span>
          <span className="capitalize">{topic.level}</span>
          <span>·</span>
          <span>{planned ? "Planned" : `${topic.minutes} min read`}</span>
        </nav>
        <h1 className="mt-4 text-4xl font-semibold leading-tight tracking-tight">{topic.title}</h1>
        <p className="mt-3 text-lg leading-relaxed text-muted">{topic.summary}</p>

        {prereqs.length > 0 && (
          <div className="mt-6 rounded-xl border border-line bg-bg-elev px-4 py-3 text-sm">
            <span className="text-faint">Before this: </span>
            {prereqs.map((p, i) => (
              <span key={p.slug}>
                {i > 0 && ", "}
                <Link href={`/topics/${p.slug}`} className="text-accent hover:underline">{p.title}</Link>
              </span>
            ))}
          </div>
        )}

        {Body ? (
          <div className="prose-ai mt-10">
            <Body />
          </div>
        ) : null}
        {hasNotebook(slug) && <ColabCard slug={slug} />}
        {Body ? null : (
          <div className="mt-10 rounded-xl border border-dashed border-line p-6">
            <p className="font-semibold">This topic is on the roadmap but not written yet.</p>
            <p className="mt-2 text-sm leading-relaxed text-muted">
              It will follow the usual format: intuition, math, code, common mistakes and further
              reading. Until then, the prerequisites above and the topics it unlocks show where it
              fits.
            </p>
          </div>
        )}

        <div className="mt-16 grid gap-4 border-t border-line pt-8 sm:grid-cols-2">
          {prev ? (
            <Link href={`/topics/${prev.slug}`} className="rounded-xl border border-line p-4 hover:bg-bg-elev">
              <p className="text-xs text-faint">← Previous</p>
              <p className="mt-1 font-medium">{prev.title}</p>
            </Link>
          ) : <span />}
          {next && (
            <Link href={`/topics/${next.slug}`} className="rounded-xl border border-line p-4 text-right hover:bg-bg-elev">
              <p className="text-xs text-faint">Next →</p>
              <p className="mt-1 font-medium">{next.title}</p>
            </Link>
          )}
        </div>
      </article>

      <aside className="space-y-8 lg:sticky lg:top-20 lg:self-start">
        <section>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-faint">Needs</h2>
          <ul className="mt-2 space-y-1 text-sm">
            {prereqs.length ? prereqs.map((p) => (
              <li key={p.slug}><Link href={`/topics/${p.slug}`} className="text-muted hover:text-fg">{p.title}</Link></li>
            )) : <li className="text-faint">Nothing: good starting point.</li>}
          </ul>
        </section>
        <section>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-faint">Unlocks</h2>
          <ul className="mt-2 space-y-1 text-sm">
            {unlocks.length ? unlocks.map((p) => (
              <li key={p.slug}><Link href={`/topics/${p.slug}`} className="text-muted hover:text-fg">{p.title}</Link></li>
            )) : <li className="text-faint">More coming soon.</li>}
          </ul>
        </section>
        <section>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-faint">Tags</h2>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {topic.tags.map((tag) => (
              <span key={tag} className="rounded-md border border-line px-2 py-0.5 text-xs text-muted">{tag}</span>
            ))}
          </div>
        </section>
      </aside>

      <section className="lg:col-span-2">
        <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-faint">Where this sits on the map</h2>
        <RoadmapGraph topics={neighborhood(slug)} highlight={slug} />
      </section>
    </div>
  );
}
