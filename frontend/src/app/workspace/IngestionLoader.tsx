"use client";

import { useEffect, useState } from "react";
import { Asterisk, ArrowUpRight } from "lucide-react";

export default function IngestionLoader({
  url,
}: {
  url: string;
}) {
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsed((previous) => previous + 1);
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  const minutes = String(Math.floor(elapsed / 60)).padStart(2, "0");
  const seconds = String(elapsed % 60).padStart(2, "0");

  return (
    <section className="flex min-h-[75vh] items-center justify-center py-12">
      <div className="w-full max-w-2xl">

        <div className="mb-8 flex items-center justify-between font-mono text-xs tracking-widest text-muted">
          <span className="flex items-center gap-2">
            <span className="h-2 w-2 animate-pulse bg-accent" />
            SYSTEM INITIALIZING
          </span>

          <span>{minutes}:{seconds}</span>
        </div>

        <div className="relative overflow-hidden border border-white/15 bg-surface p-8 md:p-12">

          <div className="absolute inset-0 grid-background opacity-50" />
          <div className="ingestion-scan absolute inset-x-0 h-px bg-accent shadow-[0_0_30px_4px_#d9fa5340]" />

          <div className="relative">
            <Asterisk
              size={64}
              strokeWidth={1}
              className="mb-10 animate-[spin_8s_linear_infinite] text-accent motion-reduce:animate-none"
            />

            <h1 className="text-5xl font-bold leading-none tracking-tighter md:text-7xl">
              Reading
              <br />
              <span className="scanline-text">the code.</span>
            </h1>

            <p className="mt-6 break-all font-mono text-xs text-muted">
              {url}
            </p>

            <div className="mt-10 border-t border-white/10 pt-6">
              <p className="text-sm text-muted">
                Preparing your repository for analysis.
                Initial indexing may take a few minutes.
              </p>
            </div>
          </div>
        </div>

        <div className="mt-6 space-y-3 font-mono text-xs text-muted">
          {[
            "Repository cloning",
            "Source code parsing",
            "Semantic embedding generation",
            "Hybrid search indexing",
          ].map((task, index) => (
            <div
              key={task}
              className="flex items-center gap-3"
            >
              <span className="text-accent">
                0{index + 1}
              </span>

              <span>{task}</span>

              <ArrowUpRight
                size={12}
                className="ml-auto opacity-40"
              />
            </div>
          ))}
        </div>

        <p className="mt-6 font-mono text-[10px] uppercase tracking-widest text-muted">
          Pipeline overview / Awaiting backend response
        </p>

      </div>
    </section>
  );
}