"use client";

import { useState } from "react";
import { ArrowUp, Loader2 } from "lucide-react";

interface Props {
  busy: boolean;
  onSend: (question: string) => void;
}

export default function ChatInput({ busy, onSend }: Props) {
  const [question, setQuestion] = useState("");

  function submit() {
    const value = question.trim();

    if (!value || busy) return;

    onSend(value);
    setQuestion("");
  }

  return (
    <div className="border border-[#303030] bg-[#191919] transition-colors focus-within:border-[#d9fa53]/50">
      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        onKeyDown={(event) => {
          if (
            event.key === "Enter" &&
            !event.shiftKey &&
            !event.nativeEvent.isComposing
          ) {
            event.preventDefault();
            submit();
          }
        }}
        placeholder="Ask anything about this repository..."
        aria-label="Repository question"
        maxLength={2000}
        rows={3}
        className="w-full resize-none bg-transparent p-4 text-sm text-[#f5f5f0] outline-none placeholder:text-[#666]"
      />

      <div className="flex items-center justify-between px-4 pb-3">
        <div className="font-mono text-[10px] text-[#666]">
          {question.length}/2000 · SHIFT + ENTER FOR NEW LINE
        </div>

        <button
          type="button"
          onClick={submit}
          disabled={busy || !question.trim()}
          aria-label="Send message"
          className="flex h-10 w-10 items-center justify-center bg-[#d9fa53] text-[#101010] transition-colors hover:bg-white disabled:cursor-not-allowed disabled:opacity-30 rounded"
        >
          {busy ? (
            <Loader2 size={18} className="animate-spin" />
          ) : (
            <ArrowUp size={20} />
          )}
        </button>
      </div>
    </div>
  );
}