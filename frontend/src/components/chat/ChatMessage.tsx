"use client";

import { Asterisk, UserRound } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import type {
  ChatDisplayMessage,
  Repository,
} from "@/types/api";

import ChatSources from "./ChatSources";

interface Props {
  message: ChatDisplayMessage;
  repository: Repository;
}

export default function ChatMessage({
  message,
  repository,
}: Props) {
  const isUser = message.role === "user";

  return (
    <div className="flex gap-4 py-6">
      <div
        className={`flex h-9 w-9 shrink-0 items-center
          justify-center border ${
            isUser
              ? "border-[#303030] bg-[#191919] text-[#929292]"
              : "border-[#d9fa53] bg-[#d9fa53] text-[#101010]"
          }`}
      >
        {isUser ? (
          <UserRound size={16} />
        ) : (
          <Asterisk size={24} strokeWidth={2.5} />
        )}
      </div>

      <div className="min-w-0 flex-1">
        <div className="mb-3 flex items-center gap-3">
          <span className="font-mono text-[10px] uppercase tracking-widest text-[#929292]">
            {isUser ? "You" : "Synveil intelligence"}
          </span>

          {!isUser && message.execution_time !== undefined && (
            <span className="font-mono text-[10px] text-[#666]">
              {message.execution_time.toFixed(1)}s
            </span>
          )}
        </div>

        {isUser ? (
          <p className="whitespace-pre-wrap break-words text-sm leading-7 text-[#f5f5f0]">
            {message.content}
          </p>
        ) : (
          <div className="break-words text-sm leading-7 text-[#d4d4d4]">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                p: ({ children }) => (
                  <p className="mb-4 last:mb-0">{children}</p>
                ),
                h1: ({ children }) => (
                  <h1 className="mb-3 mt-5 text-xl font-semibold text-white">
                    {children}
                  </h1>
                ),
                h2: ({ children }) => (
                  <h2 className="mb-3 mt-5 text-lg font-semibold text-white">
                    {children}
                  </h2>
                ),
                h3: ({ children }) => (
                  <h3 className="mb-2 mt-4 font-semibold text-white">
                    {children}
                  </h3>
                ),
                strong: ({ children }) => (
                  <strong className="font-semibold text-[#f5f5f0]">
                    {children}
                  </strong>
                ),
                ul: ({ children }) => (
                  <ul className="mb-4 list-disc space-y-1 pl-5">
                    {children}
                  </ul>
                ),
                ol: ({ children }) => (
                  <ol className="mb-4 list-decimal space-y-1 pl-5">
                    {children}
                  </ol>
                ),
                code: ({ children, className }) => (
                  <code
                    className={`${className || ""}
                      font-mono text-xs text-[#d9fa53]`}
                  >
                    {children}
                  </code>
                ),
                pre: ({ children }) => (
                  <pre className="my-4 overflow-x-auto border border-[#303030] bg-[#101010] p-4 leading-6">
                    {children}
                  </pre>
                ),
                a: ({ children, href }) => (
                  <a
                    href={href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-[#d9fa53] underline"
                  >
                    {children}
                  </a>
                ),
                table: ({ children }) => (
                  <div className="my-4 overflow-x-auto">
                    <table className="w-full border-collapse text-xs">
                      {children}
                    </table>
                  </div>
                ),
                th: ({ children }) => (
                  <th className="border border-[#303030] bg-[#191919] p-3 text-left">
                    {children}
                  </th>
                ),
                td: ({ children }) => (
                  <td className="border border-[#303030] p-3">
                    {children}
                  </td>
                ),
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        )}

        {!isUser && !!message.sources?.length && (
          <ChatSources
            sources={message.sources}
            repository={repository}
          />
        )}

      </div>
    </div>
  );
}