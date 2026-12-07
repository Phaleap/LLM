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

/**
 * A practice question. Put an <Answer> inside; it renders collapsed so the
 * reader commits to an answer before seeing it.
 */
function Exercise({
  title,
  level = "core",
  children,
}: {
  title: string;
  level?: "warm-up" | "core" | "stretch";
  children: ReactNode;
}) {
  const badge = {
    "warm-up": "text-sky-300 border-sky-400/30",
    core: "text-emerald-300 border-emerald-400/30",
    stretch: "text-violet-300 border-violet-400/30",
  }[level];
  return (
    <section className="exercise rounded-xl border border-line bg-bg-elev px-5 py-4">
      <div className="flex items-center gap-2">
        <span className={`rounded-md border px-1.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider ${badge}`}>{level}</span>
        <h4 className="font-semibold">{title}</h4>
      </div>
      <div className="mt-2 text-[0.975rem] leading-relaxed [&>*+*]:mt-2">{children}</div>
    </section>
  );
}

function Answer({ children }: { children: ReactNode }) {
  return (
    <details className="answer mt-3 rounded-lg border border-line bg-bg px-4 py-2">
      <summary className="cursor-pointer select-none text-sm font-medium text-accent">Show answer</summary>
      <div className="mt-2 pb-1 text-[0.95rem] leading-relaxed text-muted [&>*+*]:mt-2">{children}</div>
    </details>
  );
}

const components: MDXComponents = {
  Callout,
  T,
  Exercise,
  Answer,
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
