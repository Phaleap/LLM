// Tracks are the top-level sections of the curriculum, in learning order.
// A track with no topics yet still shows up on the site as "coming soon".

export type TrackId =
  | "foundations"
  | "classical-ml"
  | "deep-learning"
  | "llms"
  | "ai-engineering"
  | "mlops";

export type Track = {
  id: TrackId;
  order: number;
  title: string;
  tagline: string;
  /** Tailwind-free raw color so the SVG roadmap can use it too. */
  color: string;
};

export const tracks: Track[] = [
  {
    id: "foundations",
    order: 0,
    title: "Foundations",
    tagline: "The math and intuition everything else stands on.",
    color: "#94a3b8",
  },
  {
    id: "classical-ml",
    order: 1,
    title: "Classical ML",
    tagline: "Regression, trees, clustering, and how to evaluate a model honestly.",
    color: "#f59e0b",
  },
  {
    id: "deep-learning",
    order: 2,
    title: "Deep Learning",
    tagline: "Backprop, optimizers, CNNs, RNNs, and training neural nets in PyTorch.",
    color: "#f472b6",
  },
  {
    id: "llms",
    order: 3,
    title: "Large Language Models",
    tagline: "How LLMs work inside: tokens, attention, training, alignment, inference.",
    color: "#a78bfa",
  },
  {
    id: "ai-engineering",
    order: 4,
    title: "AI Engineering",
    tagline: "Building reliable products on top of LLMs: prompts, RAG, agents, evals.",
    color: "#34d399",
  },
  {
    id: "mlops",
    order: 5,
    title: "MLOps & Production",
    tagline: "Serving, monitoring, vector databases, GPUs, and CI for models.",
    color: "#38bdf8",
  },
];

export const trackById = new Map(tracks.map((t) => [t.id, t]));
