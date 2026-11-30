"use client";

import { useState } from "react";

import {
  FileCode2,
  ChevronDown,
  ArrowUpRight,
  BookOpen,
} from "lucide-react";

import type { ChatSource, Repository } from "@/types/api";

interface Props {
  sources: ChatSource[];
  repository: Repository;
}

export default function ChatSources({
  sources,
  repository,
}: Props) {
  const [expanded, setExpanded] = useState<number[]>([]);

  function toggleSource(index: number) {
    setExpanded((previous) =>
      previous.includes(index)
        ? previous.filter((item) => item !== index)
        : [...previous, index]
    );
  }

  function getSourceUrl(source: ChatSource) {
    const baseUrl = repository.url
      .replace(/\/+$/, "")
      .replace(/\.git$/, "");

    const path = source.file_path
      .split("/")
      .map(encodeURIComponent)
      .join("/");

    return `${baseUrl}/blob/${repository.commit_hash}/${path}#L${source.start_line}-L${source.end_line}`;
  }

  if (!sources.length) return null;

  return (
    <div className="mt-6 border-t border-[#303030] pt-5">
      <div className="mb-4 flex items-center gap-2">
        <BookOpen size={14} className="text-[#d9fa53]" />

        <span className="font-mono text-[10px] uppercase tracking-widest text-[#929292]">
          Retrieved sources / {sources.length}
        </span>
      </div>

      <div className="space-y-2">
        {sources.map((source, index) => {
          const isExpanded = expanded.includes(index);

          return (
            <div
              key={index}
              className="border border-[#303030] bg-[#191919]"
            >
              <div className="flex items-center">
                <button
                  type="button"
                  onClick={() => toggleSource(index)}
                  aria-expanded={isExpanded}
                  className="flex min-w-0 flex-1 items-center gap-3 p-3 text-left transition-colors hover:bg-[#222]"
                >
                  <span className="shrink-0 font-mono text-xs text-[#d9fa53]">
                    [{index + 1}]
                  </span>

                  <FileCode2
                    size={16}
                    className="shrink-0 text-[#929292]"
                  />

                  <div className="min-w-0 flex-1">
                    <div className="truncate font-mono text-xs text-[#f5f5f0]">
                      {source.file_path}
                    </div>

                    <div className="mt-1 flex flex-wrap items-center gap-2 font-mono text-[10px] text-[#929292]">
                      <span>
                        L{source.start_line}–{source.end_line}
                      </span>

                      {source.symbol_name && (
                        <>
                          <span>·</span>
                          <span className="break-all">
                            {source.symbol_name}
                          </span>
                        </>
                      )}
                    </div>
                  </div>

                  <ChevronDown
                    size={15}
                    className={`shrink-0 text-[#929292] transition-transform ${
                      isExpanded ? "rotate-180" : ""
                    }`}
                  />
                </button>

                <a
                  href={getSourceUrl(source)}
                  target="_blank"
                  rel="noopener noreferrer"
                  title="View source on GitHub"
                  aria-label={`View source ${index + 1} on GitHub`}
                  className="mr-3 shrink-0 border border-[#303030] p-2 text-[#929292] transition-colors hover:border-[#d9fa53] hover:text-[#d9fa53]"
                >
                  <ArrowUpRight size={14} />
                </a>
              </div>

              {isExpanded && (
                <div className="border-t border-[#303030]">
                  <div className="flex items-center justify-between px-4 py-2">
                    <span className="font-mono text-[10px] uppercase tracking-widest text-[#666]">
                      Indexed source excerpt
                    </span>
                  </div>

                  <pre className="max-h-[320px] overflow-auto bg-[#101010] p-4 font-mono text-xs leading-6 text-[#d4d4d4]">
                    <code>{source.content}</code>
                  </pre>
                </div>
              )}
            </div>
          );
        })}
      </div>

      <p className="mt-3 text-[10px] leading-5 text-[#777]">
        Sources retrieved from the indexed repository.
        Not every source necessarily supports every claim.
      </p>
    </div>
  );
}