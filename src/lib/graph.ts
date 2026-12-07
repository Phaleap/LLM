import { isPlanned, topics, type Topic } from "@/content/topics";
import { tracks, type TrackId } from "@/content/tracks";

// Builds and validates the prerequisite graph once, at module load.
// Because every page imports this module during `next build`, a broken edge
// (typo in a slug, or a cycle) fails the build instead of shipping a dead link.

const bySlug = new Map<string, Topic>();
for (const t of topics) {
  if (bySlug.has(t.slug)) throw new Error(`Duplicate topic slug: ${t.slug}`);
  bySlug.set(t.slug, t);
}

for (const t of topics) {
  for (const p of t.prereqs) {
    if (!bySlug.has(p)) throw new Error(`Topic "${t.slug}" has unknown prereq "${p}"`);
  }
}

// Depth = length of the longest prereq chain leading to a topic.
// Memoized DFS; the `visiting` set detects cycles.
const depthMemo = new Map<string, number>();
function depthOf(slug: string, visiting = new Set<string>()): number {
  const cached = depthMemo.get(slug);
  if (cached !== undefined) return cached;
  if (visiting.has(slug)) throw new Error(`Prereq cycle through "${slug}"`);
  visiting.add(slug);
  const t = bySlug.get(slug)!;
  const d = t.prereqs.length === 0 ? 0 : 1 + Math.max(...t.prereqs.map((p) => depthOf(p, visiting)));
  visiting.delete(slug);
  depthMemo.set(slug, d);
  return d;
}
for (const t of topics) depthOf(t.slug);

// Reverse edges: what a topic unlocks.
const dependents = new Map<string, string[]>();
for (const t of topics) {
  for (const p of t.prereqs) {
    dependents.set(p, [...(dependents.get(p) ?? []), t.slug]);
  }
}

const trackOrder = new Map(tracks.map((t) => [t.id, t.order]));

/** Topologically valid learning order: by depth, then track, then registry order. */
export const orderedTopics: Topic[] = [...topics].sort(
  (a, b) =>
    depthOf(a.slug) - depthOf(b.slug) ||
    trackOrder.get(a.track)! - trackOrder.get(b.track)! ||
    topics.indexOf(a) - topics.indexOf(b),
);

export function getTopic(slug: string): Topic | undefined {
  return bySlug.get(slug);
}

export function getDepth(slug: string): number {
  return depthOf(slug);
}

export function getPrereqs(slug: string): Topic[] {
  return (bySlug.get(slug)?.prereqs ?? []).map((p) => bySlug.get(p)!);
}

export function getUnlocks(slug: string): Topic[] {
  return (dependents.get(slug) ?? []).map((s) => bySlug.get(s)!);
}

export function topicsInTrack(track: TrackId): Topic[] {
  return orderedTopics.filter((t) => t.track === track);
}

export const writtenTopics = orderedTopics.filter((t) => !isPlanned(t));

/** Previous/next among *written* topics in learning order, for page-bottom navigation. */
export function getNeighbors(slug: string): { prev?: Topic; next?: Topic } {
  const i = writtenTopics.findIndex((t) => t.slug === slug);
  if (i === -1) return {};
  return { prev: writtenTopics[i - 1], next: writtenTopics[i + 1] };
}

export type LayoutNode = Topic & { x: number; y: number; depth: number };

const defaultLayout = { colW: 250, rowH: 74, nodeW: 210, nodeH: 50, pad: 24 };

/**
 * Layered DAG layout for any subset of topics (one track, or a topic's
 * neighborhood). Depth is recomputed *within the subset*: edges to topics
 * outside it are ignored, so each track graph starts at column 0.
 * Rows within a column follow the global learning order.
 */
export function layoutGraph(subset: Topic[], opts = defaultLayout) {
  const inSet = new Set(subset.map((t) => t.slug));
  const local = new Map<string, number>();
  const localDepth = (slug: string): number => {
    const hit = local.get(slug);
    if (hit !== undefined) return hit;
    const ps = bySlug.get(slug)!.prereqs.filter((p) => inSet.has(p));
    const d = ps.length ? 1 + Math.max(...ps.map(localDepth)) : 0; // acyclic: checked at load
    local.set(slug, d);
    return d;
  };

  const columns = new Map<number, Topic[]>();
  for (const t of orderedTopics) {
    if (!inSet.has(t.slug)) continue;
    const d = localDepth(t.slug);
    columns.set(d, [...(columns.get(d) ?? []), t]);
  }
  const nodes: LayoutNode[] = [];
  let maxRows = 0;
  for (const [depth, col] of columns) {
    maxRows = Math.max(maxRows, col.length);
    col.forEach((t, row) =>
      nodes.push({ ...t, depth, x: opts.pad + depth * opts.colW, y: opts.pad + row * opts.rowH }),
    );
  }
  const pos = new Map(nodes.map((n) => [n.slug, n]));
  const edges = subset.flatMap((t) =>
    t.prereqs.filter((p) => inSet.has(p)).map((p) => ({ from: pos.get(p)!, to: pos.get(t.slug)! })),
  );
  return {
    nodes,
    edges,
    width: opts.pad * 2 + (columns.size - 1) * opts.colW + opts.nodeW,
    height: opts.pad * 2 + (maxRows - 1) * opts.rowH + opts.nodeH,
    ...opts,
  };
}

/** A topic plus its direct prerequisites and the topics it unlocks. */
export function neighborhood(slug: string): Topic[] {
  return [...getPrereqs(slug), bySlug.get(slug)!, ...getUnlocks(slug)];
}
