import notebooks from "@/content/notebooks.json";

// Notebooks are served straight from the GitHub repo: Colab can open any
// public .ipynb by path, so there's no upload step. The manifest is written by
// `python scripts/notebooks.py build`, so the site only links notebooks that exist.

export const REPO = "Phaleap/LLM";
export const BRANCH = "main";

const notebookSet = new Set<string>(notebooks);

export const hasNotebook = (slug: string) => notebookSet.has(slug);
export const colabUrl = (slug: string) =>
  `https://colab.research.google.com/github/${REPO}/blob/${BRANCH}/notebooks/${slug}.ipynb`;
export const githubNotebookUrl = (slug: string) =>
  `https://github.com/${REPO}/blob/${BRANCH}/notebooks/${slug}.ipynb`;
