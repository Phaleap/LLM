import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import { Search } from "@/components/search";
import { orderedTopics } from "@/lib/graph";
import { trackById } from "@/content/tracks";
import { isPlanned } from "@/content/topics";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: { default: "AI Atlas: ML, LLMs & AI Engineering", template: "%s · AI Atlas" },
  description:
    "A structured map of machine learning, large language models and AI engineering, from foundations to production.",
};

// The search index is tiny (titles, summaries, tags), so it is built here on the
// server and handed to the client component as props: no API route, no fetch.
const searchIndex = orderedTopics.map((t) => ({
  slug: t.slug,
  title: t.title,
  summary: t.summary,
  tags: t.tags,
  track: trackById.get(t.track)!.title,
  color: trackById.get(t.track)!.color,
  planned: isPlanned(t),
}));

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col">
        <header className="sticky top-0 z-30 border-b border-line bg-bg/80 backdrop-blur">
          <div className="mx-auto flex h-14 max-w-6xl items-center gap-6 px-5">
            <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight">
              <span className="grid h-6 w-6 place-items-center rounded-md bg-gradient-to-br from-violet-400 to-emerald-400 text-[11px] font-bold text-bg">
                AI
              </span>
              AI Atlas
            </Link>
            <nav className="hidden items-center gap-5 text-sm text-muted sm:flex">
              <Link href="/roadmap" className="hover:text-fg">Roadmap</Link>
              <Link href="/tracks" className="hover:text-fg">Tracks</Link>
              <Link href="/practice" className="hover:text-fg">Practice</Link>
              <Link href="/glossary" className="hover:text-fg">Glossary</Link>
            </nav>
            <div className="ml-auto">
              <Search index={searchIndex} />
            </div>
          </div>
        </header>
        <main className="flex-1">{children}</main>
        <footer className="border-t border-line py-8 text-center text-sm text-faint">
          AI Atlas: a map of ML, LLMs and AI engineering. Content lives in MDX; the roadmap is
          generated from each topic&apos;s prerequisites.
        </footer>
      </body>
    </html>
  );
}
