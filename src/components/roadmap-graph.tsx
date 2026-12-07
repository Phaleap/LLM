import Link from "next/link";
import { layoutGraph } from "@/lib/graph";
import { isPlanned, type Topic } from "@/content/topics";
import { trackById } from "@/content/tracks";

// Server component: the DAG for a set of topics is laid out at build time and
// emitted as static SVG. Edges are cubic Béziers from a node's right edge to
// its dependent's left edge. Written topics are solid; planned ones are dashed.

export function RoadmapGraph({ topics, highlight }: { topics: Topic[]; highlight?: string }) {
  const g = layoutGraph(topics);

  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-bg-elev">
      <svg
        width={g.width}
        height={g.height}
        viewBox={`0 0 ${g.width} ${g.height}`}
        className="block"
        role="img"
        aria-label="Prerequisite graph"
      >
        {g.edges.map(({ from, to }) => {
          const x1 = from.x + g.nodeW;
          const y1 = from.y + g.nodeH / 2;
          const x2 = to.x;
          const y2 = to.y + g.nodeH / 2;
          const mx = (x1 + x2) / 2;
          const active = from.slug === highlight || to.slug === highlight;
          return (
            <path
              key={`${from.slug}->${to.slug}`}
              d={`M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`}
              fill="none"
              stroke={active ? "#9aa3b5" : "#3a4152"}
              strokeWidth={active ? 1.5 : 1.2}
            />
          );
        })}
        {g.nodes.map((n) => {
          const color = trackById.get(n.track)!.color;
          const planned = isPlanned(n);
          const isSelf = n.slug === highlight;
          return (
            <Link key={n.slug} href={`/topics/${n.slug}`}>
              <g className="transition-opacity hover:opacity-80">
                <rect
                  x={n.x}
                  y={n.y}
                  width={g.nodeW}
                  height={g.nodeH}
                  rx={10}
                  fill={isSelf ? "#1f2430" : planned ? "#0f1218" : "#161a22"}
                  stroke={isSelf ? color : planned ? "#2f3545" : "#2a3040"}
                  strokeWidth={isSelf ? 1.8 : 1}
                  strokeDasharray={planned && !isSelf ? "4 3" : undefined}
                />
                <rect
                  x={n.x}
                  y={n.y + 10}
                  width={3}
                  height={g.nodeH - 20}
                  rx={1.5}
                  fill={color}
                  opacity={planned ? 0.4 : 1}
                />
                <text x={n.x + 14} y={n.y + 21} fill={planned ? "#8b93a5" : "#e6e8ee"} fontSize={13} fontWeight={550}>
                  {n.title.length > 27 ? n.title.slice(0, 26) + "…" : n.title}
                </text>
                <text x={n.x + 14} y={n.y + 38} fill="#6b7385" fontSize={11}>
                  {planned ? "planned" : `${n.minutes} min`} · {n.level}
                </text>
              </g>
            </Link>
          );
        })}
      </svg>
    </div>
  );
}

export function GraphLegend() {
  return (
    <div className="flex flex-wrap items-center gap-5 text-sm text-muted">
      <span className="flex items-center gap-2">
        <span className="h-3.5 w-6 rounded border border-[#2a3040] bg-[#161a22]" /> Written
      </span>
      <span className="flex items-center gap-2">
        <span className="h-3.5 w-6 rounded border border-dashed border-[#3a4152]" /> Planned
      </span>
      <span className="flex items-center gap-2">
        <span className="h-px w-6 bg-[#3a4152]" /> Learn the left one first
      </span>
    </div>
  );
}
