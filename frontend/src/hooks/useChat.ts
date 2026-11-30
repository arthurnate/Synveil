"use client";

import {
  useState,
  useRef,
  useEffect,
  useCallback,
} from "react";

import { api } from "@/lib/api";

import type {
  ChatMessage,
  ChatDisplayMessage,
} from "@/types/api";

export function useChat(repositoryId: string) {
  const [messages, setMessages] = useState<
    ChatDisplayMessage[]
  >([]);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const controllerRef = useRef<AbortController | null>(null);
  const runningRef = useRef(false);
  const generationRef = useRef(0);

  const resetChat = useCallback(() => {
    generationRef.current += 1;

    controllerRef.current?.abort();
    controllerRef.current = null;

    runningRef.current = false;

    setMessages([]);
    setBusy(false);
    setError(null);
  }, []);

  useEffect(() => {
    resetChat();

    return () => {
      generationRef.current += 1;
      controllerRef.current?.abort();
      runningRef.current = false;
    };
  }, [repositoryId, resetChat]);

  async function sendMessage(question: string) {
    const content = question.trim();

    if (!content || runningRef.current) return;

    if (content.length > 2000) {
      setError("Questions must be under 2,000 characters.");
      return;
    }

    runningRef.current = true;

    const generation = ++generationRef.current;

    const controller = new AbortController();
    controllerRef.current = controller;

    const history: ChatMessage[] = messages
      .slice(-6)
      .map((message) => ({
        role: message.role,
        content: message.content.slice(0, 4000),
      }));

    const userMessage: ChatDisplayMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
    };

    setMessages((previous) => [
      ...previous,
      userMessage,
    ]);

    setBusy(true);
    setError(null);

    try {
      const response = await api.chat(
        {
          repository_id: repositoryId,
          question: content,
          history,
        },
        controller.signal
      );

      if (generation !== generationRef.current) return;

      const assistantMessage: ChatDisplayMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        execution_time: response.execution_time,
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);
    } catch (err) {
      if (generation !== generationRef.current) return;

      if (controller.signal.aborted) return;

      setError(
        err instanceof Error
          ? err.message
          : "Unable to generate a response."
      );

      setMessages((previous) =>
        previous.filter(
          (message) => message.id !== userMessage.id
        )
      );
    } finally {
      if (generation === generationRef.current) {
        runningRef.current = false;
        controllerRef.current = null;
        setBusy(false);
      }
    }
  }

  return {
    messages,
    busy,
    error,
    sendMessage,
    resetChat,
  };
}