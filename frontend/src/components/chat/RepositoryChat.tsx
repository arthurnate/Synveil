"use client";

import { useEffect, useRef } from "react";

import {
  Asterisk,
  ArrowUpRight,
  RotateCcw,
  Layers3,
  ShieldCheck,
  Code2,
  Workflow,
  AlertCircle,
} from "lucide-react";

import { useChat } from "@/hooks/useChat";
import type { Repository } from "@/types/api";

import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";

interface Props {
  repository: Repository;
}

const suggestions = [
  {
    icon: Layers3,
    title: "Architecture",
    question: "Explain the overall architecture of this repository.",
  },
  {
    icon: Workflow,
    title: "Execution flow",
    question: "How does the main execution flow work?",
  },
  {
    icon: ShieldCheck,
    title: "Security",
    question: "How does this repository handle security and input validation?",
  },
  {
    icon: Code2,
    title: "Implementation",
    question: "What are the most important classes and functions in this codebase?",
  },
];

export default function RepositoryChat({ repository }: Props) {
  const {
    messages,
    busy,
    error,
    sendMessage,
    resetChat,
  } = useChat(repository.repository_id);

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "nearest",
    });
  }, [messages, busy]);

  return (
    <section className="space-y-8">
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="mb-5 flex items-center gap-3">
            <span className="bg-[#d9fa53] px-2 py-1 font-mono text-xs text-[#101010]">
              006
            </span>
            <span className="font-mono text-xs uppercase tracking-widest text-[#929292]">
              Repository intelligence
            </span>
          </div>

          <h2 className="text-4xl font-semibold tracking-tight text-[#f5f5f0] md:text-5xl">
            Ask the codebase
            <span className="text-[#d9fa53]">.</span>
          </h2>

          <p className="mt-3 text-sm text-[#929292]">
            Explore implementation, architecture and security
            through conversation.
          </p>
        </div>

        <button
          onClick={resetChat}
          disabled={!messages.length && !busy}
          className="flex items-center gap-2 border border-[#303030] px-4 py-3 font-mono text-[10px] uppercase tracking-wider text-[#929292] transition-colors hover:border-[#d9fa53] hover:text-[#d9fa53] disabled:opacity-30"
        >
          <RotateCcw size={14} />
          New conversation
        </button>
      </div>

      {/* Chat panel */}
      <div className="border border-[#303030] bg-[#151515]">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#303030] px-5 py-4">
          <div className="flex items-center gap-3">
            <span className="h-2 w-2 bg-[#d9fa53]" />
            <span className="font-mono text-xs text-[#f5f5f0]">
              {repository.owner}/{repository.name}
            </span>
          </div>

          <span className="font-mono text-[10px] uppercase tracking-widest text-[#929292]">
            {repository.total_chunks.toLocaleString()} indexed chunks
          </span>
        </div>

        {/* Conversation */}
        <div className="h-[520px] overflow-y-auto px-5 md:px-8">
          {messages.length === 0 ? (
            <div className="flex min-h-full flex-col items-center justify-center py-10">
              <Asterisk
                size={48}
                strokeWidth={1.5}
                className="mb-5 text-[#d9fa53]"
              />

              <h3 className="text-center text-2xl font-semibold text-[#f5f5f0]">
                Curiosity meets code.
              </h3>

              <p className="mt-3 max-w-md text-center text-sm leading-6 text-[#929292]">
                Ask questions about this repository and explore
                answers grounded in its source code.
              </p>

              <div className="mt-8 grid w-full max-w-2xl grid-cols-1 gap-3 sm:grid-cols-2">
                {suggestions.map((item) => (
                  <button
                    key={item.title}
                    onClick={() => sendMessage(item.question)}
                    disabled={busy}
                    className="group border border-[#303030] bg-[#191919] p-4 text-left transition-colors hover:border-[#d9fa53]/60 disabled:opacity-50"
                  >
                    <div className="mb-3 flex items-center justify-between">
                      <item.icon
                        size={18}
                        className="text-[#d9fa53]"
                      />
                      <ArrowUpRight
                        size={15}
                        className="text-[#666] group-hover:text-[#d9fa53]"
                      />
                    </div>

                    <div className="mb-1 text-sm font-medium text-[#f5f5f0]">
                      {item.title}
                    </div>

                    <p className="text-xs leading-5 text-[#929292]">
                      {item.question}
                    </p>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="divide-y divide-[#252525]">
              {messages.map((message) => (
                <ChatMessage
                key={message.id}
                message={message}
                repository={repository}
                />
              ))}
            </div>
          )}

          {busy && (
            <div className="flex items-center gap-4 py-6">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center bg-[#d9fa53]">
                <Asterisk
                  size={24}
                  className="animate-spin text-[#101010]"
                />
              </div>

              <div className="flex items-center gap-3">
                <span className="font-mono text-xs text-[#929292]">
                  Analyzing repository context
                </span>

                <div className="flex gap-1">
                  {[0, 1, 2].map((index) => (
                    <span
                      key={index}
                      style={{
                        animationDelay: `${index * 150}ms`,
                      }}
                      className="h-1.5 w-1.5 animate-pulse bg-[#d9fa53]"
                    />
                  ))}
                </div>
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Error and input */}
        <div className="border-t border-[#303030] p-4">
          {error && (
            <div
              role="alert"
              className="mb-4 flex items-start gap-3 border border-red-500/30 bg-red-500/5 p-3 text-xs text-red-400"
            >
              <AlertCircle size={16} className="shrink-0" />
              {error}
            </div>
          )}

          <ChatInput
            busy={busy}
            onSend={sendMessage}
          />

          <p className="mt-3 text-center font-mono text-[10px] text-[#666]">
            GROUNDED IN REPOSITORY CONTEXT · AI RESPONSES MAY CONTAIN ERRORS
          </p>
        </div>
      </div>
    </section>
  );
}