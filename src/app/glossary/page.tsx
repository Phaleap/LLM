import type { Metadata } from "next";
import Link from "next/link";
import { glossary } from "@/content/glossary";
import { getTopic } from "@/lib/graph";

export const metadata: Metadata = { title: "Glossary" };

for (const g of glossary) {
  if (g.topic && !getTopic(g.topic)) throw new Error(`Glossary term "${g.term}" links to unknown topic "${g.topic}"`);
}

const sorted = [...glossary].sort((a, b) => a.term.localeCompare(b.term));
const letters = [...new Set(sorted.map((g) => g.term[0].toUpperCase()))];

export default function GlossaryPage() {
  return (
    <div className="mx-auto max-w-3xl px-5 py-14">
      <h1 className="text-3xl font-semibold tracking-tight">Glossary</h1>
      <p className="mt-2 text-muted">Short definitions, each linked to the page that explains it properly.</p>
      <div className="mt-6 flex flex-wrap gap-1.5">
        {letters.map((l) => (
          <a key={l} href={`#${l}`} className="grid h-8 w-8 place-items-center rounded-md border border-line text-sm text-muted hover:text-fg">{l}</a>
        ))}
      </div>
      <dl className="mt-10">
        {letters.map((l) => (
          <div key={l} id={l} className="scroll-mt-20">
            <p className="mb-2 mt-8 text-sm font-semibold text-accent">{l}</p>
            {sorted.filter((g) => g.term[0].toUpperCase() === l).map((g) => (
              <div key={g.term} className="border-b border-line py-4">
                <dt className="font-semibold">{g.term}</dt>
                <dd className="mt-1 text-[0.95rem] leading-relaxed text-muted">
                  {g.definition}{" "}
                  {g.topic && (
                    <Link href={`/topics/${g.topic}`} className="whitespace-nowrap text-accent hover:underline">
                      Learn more →
                    </Link>
                  )}
                </dd>
              </div>
            ))}
          </div>
        ))}
      </dl>
    </div>
  );
}
