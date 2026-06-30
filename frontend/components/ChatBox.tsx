"use client";

import { FormEvent, useState } from "react";
import { Send } from "lucide-react";
import { RetrievedMemoryPanel } from "./RetrievedMemoryPanel";
import type { ChatExchange } from "./types";

type ChatBoxProps = {
  exchanges: ChatExchange[];
  isSending: boolean;
  onSendMessage: (message: string) => Promise<void>;
};

export function ChatBox({ exchanges, isSending, onSendMessage }: ChatBoxProps) {
  const [message, setMessage] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = message.trim();
    if (!trimmed || isSending) {
      return;
    }
    setMessage("");
    await onSendMessage(trimmed);
  }

  return (
    <section className="min-h-[calc(100vh-9rem)]">
      <div className="flex h-full flex-col rounded-md border border-line bg-white">
        <div className="border-b border-line px-4 py-3">
          <h2 className="text-base font-semibold text-ink">Chat</h2>
        </div>

        <div className="flex-1 space-y-4 overflow-y-auto p-4">
          {exchanges.length === 0 ? (
            <div className="rounded-md border border-dashed border-line p-4 text-sm text-muted">
              Start with your hackathon context, then ask a follow-up question.
            </div>
          ) : null}

          {exchanges.map((exchange, index) => (
            <article className="space-y-3" key={`${exchange.userMessage}-${index}`}>
              <div className="ml-auto max-w-[85%] rounded-md bg-ink px-4 py-3 text-sm leading-6 text-white">
                {exchange.userMessage}
              </div>
              <div className="max-w-[92%] rounded-md border border-line bg-slate-50 px-4 py-3 text-sm leading-6 text-ink">
                {exchange.assistantResponse}
              </div>
              <RetrievedMemoryPanel memories={exchange.retrievedMemories} />
            </article>
          ))}

          {isSending ? (
            <div className="max-w-[92%] rounded-md border border-line bg-slate-50 px-4 py-3 text-sm text-muted">
              Thinking with memory...
            </div>
          ) : null}
        </div>

        <form className="border-t border-line p-3" onSubmit={handleSubmit}>
          <div className="flex gap-2">
            <textarea
              className="min-h-12 flex-1 resize-none rounded-md border border-line bg-white px-3 py-2 text-sm leading-5 outline-none focus:border-brand"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Ask LifeOS..."
            />
            <button
              className="inline-flex h-12 w-12 shrink-0 items-center justify-center rounded-md bg-brand text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300"
              disabled={isSending}
              type="submit"
              title="Send"
            >
              <Send size={18} aria-hidden="true" />
            </button>
          </div>
        </form>
      </div>
    </section>
  );
}
