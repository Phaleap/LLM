import { colabUrl, githubNotebookUrl } from "@/lib/site";

export function ColabCard({ slug }: { slug: string }) {
  return (
    <div className="mt-10 flex flex-col gap-4 rounded-2xl border border-amber-400/30 bg-gradient-to-br from-amber-400/10 to-transparent p-6 sm:flex-row sm:items-center">
      <div className="flex-1">
        <p className="text-xs font-semibold uppercase tracking-wider text-amber-300/80">Hands-on practice</p>
        <p className="mt-1 text-lg font-semibold">Code it yourself in Google Colab</p>
        <p className="mt-1 text-sm leading-relaxed text-muted">
          Exercises with automatic ✅/❌ checks and hidden solutions. Runs free in your browser;
          use <strong className="text-fg">File → Save a copy in Drive</strong> to keep your work.
        </p>
      </div>
      <div className="flex shrink-0 gap-2">
        <a
          href={colabUrl(slug)}
          target="_blank"
          rel="noreferrer"
          className="rounded-lg bg-amber-300 px-4 py-2.5 text-sm font-semibold text-bg hover:bg-amber-200"
        >
          Open in Colab ↗
        </a>
        <a
          href={githubNotebookUrl(slug)}
          target="_blank"
          rel="noreferrer"
          className="rounded-lg border border-line px-4 py-2.5 text-sm font-semibold hover:bg-bg-elev"
        >
          GitHub
        </a>
      </div>
    </div>
  );
}
