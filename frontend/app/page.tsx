"use client";

import { useEffect, useState } from "react";
import { Brain, RefreshCw, Sparkles } from "lucide-react";
import { ChatBox } from "../components/ChatBox";
import { MemoryDashboard } from "../components/MemoryDashboard";
import type { ChatExchange, DashboardData } from "../components/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export default function Home() {
  const [exchanges, setExchanges] = useState<ChatExchange[]>([]);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [isSending, setIsSending] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [isReflecting, setIsReflecting] = useState(false);
  const [isDecaying, setIsDecaying] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refreshDashboard() {
    setIsRefreshing(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE_URL}/dashboard`);
      if (!response.ok) {
        throw new Error("Dashboard request failed.");
      }
      setDashboard(await response.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Dashboard unavailable.");
    } finally {
      setIsRefreshing(false);
    }
  }

  async function sendMessage(message: string) {
    setIsSending(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          session_id: "frontend-demo",
          message
        })
      });
      if (!response.ok) {
        throw new Error("Chat request failed.");
      }
      const data = await response.json();
      setExchanges((current) => [
        ...current,
        {
          userMessage: message,
          assistantResponse: data.response,
          retrievedMemories: data.retrieved_memories,
          newMemories: data.new_memories
        }
      ]);
      await refreshDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chat unavailable.");
    } finally {
      setIsSending(false);
    }
  }

  async function generateReflections() {
    setIsReflecting(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE_URL}/reflections/generate`, {
        method: "POST"
      });
      if (!response.ok) {
        throw new Error("Reflection generation failed.");
      }
      await refreshDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reflection unavailable.");
    } finally {
      setIsReflecting(false);
    }
  }

  async function runDecay() {
    setIsDecaying(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE_URL}/memories/decay`, {
        method: "POST"
      });
      if (!response.ok) {
        throw new Error("Memory decay failed.");
      }
      await refreshDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Memory decay unavailable.");
    } finally {
      setIsDecaying(false);
    }
  }

  useEffect(() => {
    void refreshDashboard();
  }, []);

  return (
    <main className="min-h-screen">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-5 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold text-brand">
              <Brain size={18} aria-hidden="true" />
              LifeOS
            </div>
            <h1 className="mt-1 text-2xl font-semibold tracking-normal text-ink">
              MemoryAgent MVP
            </h1>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              className="inline-flex h-10 items-center gap-2 rounded-md border border-line bg-white px-3 text-sm font-medium text-ink hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
              onClick={refreshDashboard}
              disabled={isRefreshing}
            >
              <RefreshCw size={16} aria-hidden="true" />
              {isRefreshing ? "Refreshing" : "Refresh"}
            </button>
            <button
              className="inline-flex h-10 items-center gap-2 rounded-md bg-brand px-3 text-sm font-medium text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300"
              onClick={generateReflections}
              disabled={isReflecting}
            >
              <Sparkles size={16} aria-hidden="true" />
              {isReflecting ? "Reflecting" : "Reflect"}
            </button>
            <button
              className="inline-flex h-10 items-center gap-2 rounded-md bg-accent px-3 text-sm font-medium text-white hover:bg-amber-800 disabled:cursor-not-allowed disabled:bg-slate-300"
              onClick={runDecay}
              disabled={isDecaying}
            >
              <RefreshCw size={16} aria-hidden="true" />
              {isDecaying ? "Decaying" : "Decay"}
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-5 px-5 py-5 lg:grid-cols-[minmax(0,1.1fr)_minmax(360px,0.9fr)]">
        <ChatBox
          exchanges={exchanges}
          isSending={isSending}
          onSendMessage={sendMessage}
        />
        <MemoryDashboard dashboard={dashboard} isRefreshing={isRefreshing} />
      </div>

      {error ? (
        <div className="fixed bottom-4 left-1/2 w-[calc(100%-2rem)] max-w-xl -translate-x-1/2 rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700 shadow-sm">
          {error}
        </div>
      ) : null}
    </main>
  );
}
