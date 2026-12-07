import type { Metadata } from "next";
import Link from "next/link";
import { tracks } from "@/content/tracks";
import { topicsInTrack } from "@/lib/graph";
import { isPlanned } from "@/content/topics";

export const metadata: Metadata = { title: "Tracks" };

export default function TracksPage() {
  return (
    <div className="mx-auto max-w-4xl px-5 py-14">
      <h1 className="text-3xl font-semibold tracking-tight">Tracks</h1>
      <p className="mt-2 text-muted">Six tracks, from the math underneath to running models in production. Dashed topics are planned.</p>
      <div className="mt-8 space-y-4">
        {tracks.map((t) => {
          const list = topicsInTrack(t.id);
          return (
            <section key={t.id} className="rounded-xl border border-line bg-bg-elev p-5" style={{ borderLeft: `3px solid ${t.color}` }}>
              <Link href={`/tracks/${t.id}`} className="text-lg font-semibold tracking-tight hover:text-white">
                {t.order}. {t.title}
              </Link>
              <p className="mt-1 text-sm text-muted">{t.tagline}</p>
              {list.length ? (
                <ul className="mt-3 flex flex-wrap gap-2">
                  {list.map((x) => (
                    <li key={x.slug}>
                      <Link href={`/topics/${x.slug}`} className={`inline-block rounded-md border px-2.5 py-1 text-sm hover:text-fg ${isPlanned(x) ? "border-dashed border-line text-faint" : "border-line text-muted"}`}>
                        {x.title}
                      </Link>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-3 text-sm text-faint">Coming soon.</p>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
}
