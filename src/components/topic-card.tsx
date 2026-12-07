import Link from "next/link";
import { isPlanned, type Topic } from "@/content/topics";
import { trackById } from "@/content/tracks";

export function TopicCard({ topic }: { topic: Topic }) {
  const track = trackById.get(topic.track)!;
  const planned = isPlanned(topic);
  return (
    <Link
      href={`/topics/${topic.slug}`}
      className={`group block rounded-xl border p-4 transition-colors hover:bg-bg-soft ${
        planned ? "border-dashed border-line bg-transparent" : "border-line bg-bg-elev hover:border-[#3a4152]"
      }`}
    >
      <div className="flex items-center gap-2 text-xs text-faint">
        <span className="h-2 w-2 rounded-full" style={{ background: track.color, opacity: planned ? 0.5 : 1 }} />
        {track.title}
        <span className="ml-auto">{planned ? "planned" : `${topic.minutes} min`} · {topic.level}</span>
      </div>
      <h3 className={`mt-2 font-semibold tracking-tight group-hover:text-white ${planned ? "text-muted" : ""}`}>{topic.title}</h3>
      <p className="mt-1 text-sm leading-relaxed text-muted">{topic.summary}</p>
    </Link>
  );
}
