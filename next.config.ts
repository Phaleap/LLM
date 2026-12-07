import type { NextConfig } from "next";
import createMDX from "@next/mdx";

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  // Let the bundler treat .mdx files as modules (topic bodies live in src/content/topics).
  pageExtensions: ["ts", "tsx", "md", "mdx"],
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

// Turbopack runs the MDX compiler in Rust, so plugins are passed by name with
// serializable options only (no functions).
const withMDX = createMDX({
  options: {
    remarkPlugins: ["remark-gfm", "remark-math"],
    rehypePlugins: [
      "rehype-slug",
      ["rehype-katex", { strict: false }],
      ["rehype-pretty-code", { theme: "github-dark-dimmed", keepBackground: true }],
    ],
  },
});

export default withMDX(nextConfig);
