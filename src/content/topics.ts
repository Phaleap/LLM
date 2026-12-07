import type { TrackId } from "./tracks";
import { plannedTopics } from "./topics-planned";

// The topic registry is the single source of truth for site structure.
// Each entry's body lives in src/content/topics/<slug>.mdx.
// `prereqs` are edges in a DAG: the roadmap, "before this / after this" links,
// and learning order are all derived from them (see src/lib/graph.ts).

export type Level = "beginner" | "intermediate" | "advanced";

export type Topic = {
  slug: string;
  title: string;
  track: TrackId;
  level: Level;
  summary: string;
  prereqs: string[];
  tags: string[];
  /** Reading time; only for written topics. */
  minutes?: number;
  /** "planned" = on the roadmap but no MDX body yet. Absent = written. */
  status?: "planned";
};

export const isPlanned = (t: Topic) => t.status === "planned";

/** Compact constructor for written topics: same argument order as planned ones, plus minutes. */
function w(
  track: TrackId,
  slug: string,
  title: string,
  level: Level,
  summary: string,
  prereqs: string[],
  tags: string[],
  minutes: number,
): Topic {
  return { slug, title, track, level, summary, prereqs, tags, minutes };
}

const writtenTopics: Topic[] = [
  // ── Foundations ────────────────────────────────────────────────
  {
    slug: "vectors-and-dot-products",
    title: "Vectors & Dot Products",
    track: "foundations",
    level: "beginner",
    summary: "Vectors as lists of numbers with meaning, and the dot product as a similarity score.",
    prereqs: [],
    tags: ["linear algebra", "math"],
    minutes: 10,
  },
  {
    slug: "softmax-and-probability",
    title: "Softmax & Probability",
    track: "foundations",
    level: "beginner",
    summary: "Turning raw scores into a probability distribution, and why temperature works.",
    prereqs: ["probability-basics"],
    tags: ["probability", "math"],
    minutes: 10,
  },

  w("foundations", "python-for-ml", "Python, NumPy & pandas", "beginner", "The Python data stack: arrays, vectorized math, and dataframes.", [], ["python", "numpy", "pandas"], 12),
  w("foundations", "matrices", "Matrices & Matrix Multiplication", "beginner", "Matrices as transformations, and why every neural network layer is a matrix multiply.", ["vectors-and-dot-products"], ["linear algebra"], 10),
  w("foundations", "eigen-and-svd", "Eigenvectors & SVD", "intermediate", "Decomposing a matrix into directions and strengths: the math behind PCA and LoRA.", ["matrices"], ["linear algebra", "svd"], 12),
  w("foundations", "derivatives-and-gradients", "Derivatives & Gradients", "beginner", "Rates of change, partial derivatives, and the gradient as the direction of steepest ascent.", [], ["calculus"], 10),
  w("foundations", "chain-rule", "The Chain Rule", "beginner", "Differentiating nested functions: the single idea that makes backpropagation work.", ["derivatives-and-gradients"], ["calculus"], 10),
  w("foundations", "gradient-descent", "Gradient Descent", "beginner", "Minimizing a loss by repeatedly stepping downhill, and how the learning rate changes everything.", ["derivatives-and-gradients"], ["optimization", "learning rate"], 12),
  w("foundations", "probability-basics", "Probability Basics", "beginner", "Random variables, distributions, conditional probability and Bayes' rule.", [], ["probability", "bayes"], 12),
  w("foundations", "statistics-basics", "Statistics: Mean, Variance, Sampling", "beginner", "Describing data, sampling error, confidence intervals and hypothesis tests.", ["probability-basics"], ["statistics"], 12),
  w("foundations", "information-theory", "Entropy, Cross-Entropy & KL", "intermediate", "Measuring surprise and the distance between distributions: where ML loss functions come from.", ["probability-basics"], ["entropy", "kl divergence"], 12),

  // ── LLMs ───────────────────────────────────────────────────────
  {
    slug: "tokenization",
    title: "Tokenization",
    track: "llms",
    level: "beginner",
    summary: "How text becomes integer IDs with BPE, and why tokens explain cost, limits and odd bugs.",
    prereqs: [],
    tags: ["bpe", "tokens", "context window"],
    minutes: 12,
  },
  {
    slug: "embeddings",
    title: "Embeddings",
    track: "llms",
    level: "beginner",
    summary: "Dense vectors that place similar meanings near each other: the basis of search and RAG.",
    prereqs: ["tokenization", "vectors-and-dot-products"],
    tags: ["vectors", "similarity", "semantic search"],
    minutes: 12,
  },
  {
    slug: "attention",
    title: "Attention",
    track: "llms",
    level: "intermediate",
    summary: "Queries, keys and values: how each token decides which other tokens matter.",
    prereqs: ["embeddings", "softmax-and-probability"],
    tags: ["self-attention", "qkv", "multi-head"],
    minutes: 15,
  },
  {
    slug: "transformer",
    title: "The Transformer",
    track: "llms",
    level: "intermediate",
    summary: "Stacking attention, MLPs, residuals and layer norm into a decoder-only language model.",
    prereqs: ["attention"],
    tags: ["architecture", "decoder-only", "residual stream"],
    minutes: 15,
  },
  {
    slug: "pretraining",
    title: "Pretraining & Scaling",
    track: "llms",
    level: "intermediate",
    summary: "Next-token prediction on trillions of tokens, and what scaling laws say about compute.",
    prereqs: ["transformer"],
    tags: ["next-token prediction", "scaling laws", "cross-entropy"],
    minutes: 12,
  },
  {
    slug: "fine-tuning",
    title: "Fine-tuning & LoRA",
    track: "llms",
    level: "advanced",
    summary: "Adapting a base model with supervised fine-tuning, and doing it cheaply with LoRA.",
    prereqs: ["pretraining"],
    tags: ["sft", "lora", "peft"],
    minutes: 12,
  },
  {
    slug: "alignment",
    title: "Alignment: RLHF & DPO",
    track: "llms",
    level: "advanced",
    summary: "Turning a text predictor into a helpful assistant with human preference data.",
    prereqs: ["fine-tuning"],
    tags: ["rlhf", "dpo", "preference data"],
    minutes: 12,
  },
  {
    slug: "inference",
    title: "Inference: Sampling, KV Cache, Quantization",
    track: "llms",
    level: "advanced",
    summary: "What happens at generation time, and the tricks that make it fast and cheap.",
    prereqs: ["transformer", "softmax-and-probability"],
    tags: ["kv cache", "quantization", "temperature", "latency"],
    minutes: 14,
  },

  // ── AI Engineering ────────────────────────────────────────────
  {
    slug: "prompting",
    title: "Prompt Engineering",
    track: "ai-engineering",
    level: "beginner",
    summary: "System prompts, examples and structure: writing prompts like specifications.",
    prereqs: ["tokenization"],
    tags: ["system prompt", "few-shot", "context"],
    minutes: 12,
  },
  {
    slug: "structured-output",
    title: "Structured Output",
    track: "ai-engineering",
    level: "beginner",
    summary: "Getting reliable JSON from an LLM with schemas, validation and retries.",
    prereqs: ["prompting"],
    tags: ["json schema", "zod", "validation"],
    minutes: 12,
  },
  {
    slug: "rag",
    title: "Retrieval-Augmented Generation (RAG)",
    track: "ai-engineering",
    level: "intermediate",
    summary: "Chunk, embed, retrieve, then generate: grounding answers in your own data.",
    prereqs: ["embeddings", "prompting"],
    tags: ["retrieval", "chunking", "vector db", "pgvector"],
    minutes: 16,
  },
  {
    slug: "tool-calling-and-agents",
    title: "Tool Calling & Agents",
    track: "ai-engineering",
    level: "intermediate",
    summary: "Letting the model call your functions, and the loop that turns that into an agent.",
    prereqs: ["structured-output"],
    tags: ["function calling", "agent loop", "mcp"],
    minutes: 15,
  },
  {
    slug: "evals",
    title: "Evals",
    track: "ai-engineering",
    level: "intermediate",
    summary: "Measuring whether your AI feature works: datasets, graders, and regression tests.",
    prereqs: ["prompting"],
    tags: ["evaluation", "llm-as-judge", "testing"],
    minutes: 14,
  },
];

export const topics: Topic[] = [...writtenTopics, ...plannedTopics];
