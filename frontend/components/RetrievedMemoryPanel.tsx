import type { Memory } from "./types";

type RetrievedMemoryPanelProps = {
  memories: Memory[];
};

export function RetrievedMemoryPanel({ memories }: RetrievedMemoryPanelProps) {
  if (memories.length === 0) {
    return null;
  }

  return (
    <div className="space-y-2">
      <h3 className="text-xs font-semibold uppercase text-muted">Retrieved</h3>
      <div className="grid gap-2">
        {memories.map((memory) => (
          <div
            className="rounded-md border border-line bg-white px-3 py-2 text-xs text-ink"
            key={memory.id ?? memory.content}
          >
            <div className="mb-1 flex flex-wrap gap-2 text-[11px] font-medium text-muted">
              <span>{memory.layer}</span>
              <span>{memory.type}</span>
              <span>importance {memory.importance}</span>
            </div>
            <p className="leading-5">{memory.content}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
