// Glossary terms. `topic` links a term to the page that explains it in depth.
// The glossary page throws on an unknown topic slug, so a typo fails the build.

export type Term = { term: string; definition: string; topic?: string };

export const glossary: Term[] = [
  { term: "Agent", definition: "A loop where an LLM repeatedly chooses a tool to call, observes the result, and decides the next step until the task is done.", topic: "tool-calling-and-agents" },
  { term: "Attention", definition: "A mechanism where each token computes a weighted mix of other tokens' values, with weights from query–key similarity.", topic: "attention" },
  { term: "BPE (Byte-Pair Encoding)", definition: "A tokenization algorithm that starts from bytes and repeatedly merges the most frequent adjacent pair into a new token.", topic: "tokenization" },
  { term: "Chunking", definition: "Splitting documents into smaller passages before embedding them, so retrieval returns focused, relevant text.", topic: "rag" },
  { term: "Context window", definition: "The maximum number of tokens (prompt plus output) a model can process in one request.", topic: "tokenization" },
  { term: "Cosine similarity", definition: "The dot product of two vectors divided by their lengths; 1 means same direction, 0 means unrelated.", topic: "vectors-and-dot-products" },
  { term: "Cross-entropy loss", definition: "The training objective for next-token prediction: the negative log-probability the model gave the correct token.", topic: "pretraining" },
  { term: "DPO (Direct Preference Optimization)", definition: "An alignment method that trains directly on chosen/rejected answer pairs, without a separate reward model or RL loop.", topic: "alignment" },
  { term: "Embedding", definition: "A dense vector representing a token, sentence or document, where distance reflects difference in meaning.", topic: "embeddings" },
  { term: "Eval", definition: "A repeatable test that scores an AI system's outputs on a dataset, used to catch regressions and compare changes.", topic: "evals" },
  { term: "Few-shot prompting", definition: "Including a handful of worked input/output examples in the prompt so the model copies the pattern.", topic: "prompting" },
  { term: "Hallucination", definition: "A fluent, confident output that is not supported by the input or by facts. Grounding (RAG) and evals reduce it.", topic: "rag" },
  { term: "KV cache", definition: "Stored keys and values from earlier tokens, so each new generated token doesn't recompute attention for the whole prefix.", topic: "inference" },
  { term: "LLM-as-judge", definition: "Using a model with a rubric to grade another model's outputs where exact-match checks don't work.", topic: "evals" },
  { term: "Logits", definition: "The raw, unnormalized scores a model outputs for each vocabulary token before softmax.", topic: "softmax-and-probability" },
  { term: "LoRA", definition: "Low-Rank Adaptation: fine-tuning by training two small matrices per layer instead of all the model's weights.", topic: "fine-tuning" },
  { term: "MCP (Model Context Protocol)", definition: "An open protocol for exposing tools and data sources to LLM applications in a standard way.", topic: "tool-calling-and-agents" },
  { term: "Quantization", definition: "Storing model weights in fewer bits (e.g. 8 or 4) to cut memory and speed up inference, at a small quality cost.", topic: "inference" },
  { term: "RAG", definition: "Retrieval-Augmented Generation: fetching relevant documents and putting them in the prompt so answers are grounded.", topic: "rag" },
  { term: "Residual stream", definition: "The running vector per token that each transformer layer reads from and adds to.", topic: "transformer" },
  { term: "RLHF", definition: "Reinforcement Learning from Human Feedback: training a reward model on human preferences, then optimizing the LLM against it.", topic: "alignment" },
  { term: "Scaling laws", definition: "Empirical power laws relating loss to model size, data and compute, used to plan training runs.", topic: "pretraining" },
  { term: "SFT (Supervised Fine-Tuning)", definition: "Continuing training on curated prompt/response pairs so the model learns a format or behavior.", topic: "fine-tuning" },
  { term: "Softmax", definition: "A function that exponentiates scores and normalizes them so they are positive and sum to 1.", topic: "softmax-and-probability" },
  { term: "Structured output", definition: "Constraining or validating model output to match a schema (usually JSON) so code can consume it safely.", topic: "structured-output" },
  { term: "System prompt", definition: "Instructions set by the developer that frame the model's role, rules and output format for a conversation.", topic: "prompting" },
  { term: "Temperature", definition: "A sampling knob that divides logits before softmax: low is focused and repeatable, high is varied.", topic: "inference" },
  { term: "Token", definition: "The unit an LLM reads and writes: a word, part of a word, or punctuation, mapped to an integer ID.", topic: "tokenization" },
  { term: "Tool calling", definition: "The model emitting a structured request to call a function you defined; your code runs it and returns the result.", topic: "tool-calling-and-agents" },
  { term: "Vector database", definition: "A store optimized for nearest-neighbor search over embeddings (e.g. pgvector, Qdrant, Pinecone).", topic: "rag" },
];
