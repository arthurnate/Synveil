import {
  ArrowUpRight,
  Files,
  Code2,
  Layers3,
  GitCommitHorizontal,
} from "lucide-react";

import type { Repository } from "@/types/api";

export default function RepositoryOverview({
  repository,
}: {
  repository: Repository;
}) {
  const metrics = [
    {
      label: "Source files",
      value: repository.total_files,
      icon: Files,
    },
    {
      label: "Lines of code",
      value: repository.total_lines,
      icon: Code2,
    },
    {
      label: "Code chunks",
      value: repository.total_chunks,
      icon: Layers3,
    },
  ];

  return (
    <section className="py-10">

      <div className="mb-6 flex items-center gap-3 font-mono text-[11px] uppercase tracking-widest text-muted">
        <span className="bg-accent px-2 py-1 text-black">
          002
        </span>
        Repository workspace
      </div>

      <div className="flex flex-wrap items-end justify-between gap-6">
        <div>
          <p className="mb-2 font-mono text-sm text-muted">
            {repository.owner} /
          </p>

          <h1 className="break-all text-5xl font-bold tracking-tighter md:text-7xl">
            {repository.name}
            <span className="text-accent">.</span>
          </h1>
        </div>

        <a
          href={repository.url}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 border border-white/15 px-4 py-3 text-sm hover:border-accent hover:text-accent"
        >
          View source
          <ArrowUpRight size={16} />
        </a>
      </div>

      <div className="mt-6 flex flex-wrap items-center gap-5 font-mono text-xs text-muted">
        <span className="flex items-center gap-2 text-accent">
          <span className="h-2 w-2 rounded-full bg-accent" />
          INDEXED
        </span>

        <span className="flex items-center gap-2">
          <GitCommitHorizontal size={16} />
          {repository.commit_hash.slice(0, 8)}
        </span>

        <span>
          Indexed in {repository.indexing_time}s
        </span>
      </div>

      <div className="mt-10 grid gap-px border border-white/10 bg-white/10 sm:grid-cols-3">
        {metrics.map((metric, index) => (
          <article
            key={metric.label}
            className={`p-6 md:p-8 ${
              index === 0
                ? "bg-accent text-black"
                : "bg-surface"
            }`}
          >
            <div className="flex items-center justify-between">
              <metric.icon size={24} strokeWidth={1.5} />
              <span className="font-mono text-xs opacity-50">
                /0{index + 1}
              </span>
            </div>

            <p className="mt-8 text-5xl font-bold tracking-tighter">
              {metric.value.toLocaleString("en-US")}
            </p>

            <p className="mt-2 font-mono text-xs uppercase tracking-wider opacity-60">
              {metric.label}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}