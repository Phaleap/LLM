import type { MDXComponents } from "mdx/types";
import Link from "next/link";
import type { ReactNode } from "react";

// Components available in every .mdx file without importing them.

function Callout({
  type = "note",
  title,
  children,
}: {
  type?: "note" | "tip" | "warning";
  title?: string;
  children: ReactNode;
}) {
  const styles = {
    note: "border-sky-400/40 bg-sky-400/5",
    tip: "border-emerald-400/40 bg-emerald-400/5",
    warning: "border-amber-400/40 bg-amber-400/5",
  }[type];
  const label = title ?? { note: "Note", tip: "Key idea", warning: "Watch out" }[type];
  return (
    <aside className={`not-prose rounded-xl border px-5 py-4 ${styles}`}>
      <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-muted">{label}</p>
      <div className="text-[0.975rem] leading-relaxed [&>*+*]:mt-2">{children}</div>
    </aside>
  );
}

/** Internal link to another topic page: <T slug="rag">RAG</T> */
function T({ slug, children }: { slug: string; children: ReactNode }) {
  return <Link href={`/topics/${slug}`}>{children}</Link>;
}

const components: MDXComponents = {
  Callout,
  T,
  a: ({ href = "", children }) =>
    href.startsWith("/") ? (
      <Link href={href}>{children}</Link>
    ) : (
      <a href={href} target="_blank" rel="noreferrer">
        {children}
      </a>
    ),
};

export function useMDXComponents(): MDXComponents {
  return components;
}
