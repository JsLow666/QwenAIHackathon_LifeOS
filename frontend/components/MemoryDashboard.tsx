import type { DashboardData, Memory, Reflection } from "./types";

type MemoryDashboardProps = {
  dashboard: DashboardData | null;
  isRefreshing: boolean;
};

export function MemoryDashboard({ dashboard, isRefreshing }: MemoryDashboardProps) {
  const counts = dashboard?.memory_count_by_layer ?? {};

  return (
    <aside className="space-y-4">
      <section className="rounded-md border border-line bg-white">
        <div className="border-b border-line px-4 py-3">
          <h2 className="text-base font-semibold text-ink">Memory Dashboard</h2>
        </div>
        <div className="grid grid-cols-3 border-b border-line text-center">
          <Metric label="Episodic" value={counts.episodic ?? 0} />
          <Metric label="Semantic" value={counts.semantic ?? 0} />
          <Metric label="Procedural" value={counts.procedural ?? 0} />
        </div>
        {isRefreshing ? (
          <div className="px-4 py-3 text-sm text-muted">Refreshing...</div>
        ) : null}
      </section>

      <MemorySection title="Active" memories={dashboard?.active_memories ?? []} />
      <MemorySection
        title="Latest Retrieved"
        memories={dashboard?.latest_retrieved_memories ?? []}
      />
      <ReflectionSection reflections={dashboard?.reflections ?? []} />
      <MemorySection title="Archived" memories={dashboard?.archived_memories ?? []} />
    </aside>
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <div className="px-3 py-3">
      <div className="text-xl font-semibold text-ink">{value}</div>
      <div className="text-xs text-muted">{label}</div>
    </div>
  );
}

function MemorySection({ title, memories }: { title: string; memories: Memory[] }) {
  return (
    <section className="rounded-md border border-line bg-white">
      <div className="flex items-center justify-between border-b border-line px-4 py-3">
        <h3 className="text-sm font-semibold text-ink">{title}</h3>
        <span className="text-xs text-muted">{memories.length}</span>
      </div>
      <div className="max-h-72 space-y-2 overflow-y-auto p-3">
        {memories.length === 0 ? (
          <p className="text-sm text-muted">No records.</p>
        ) : null}
        {memories.map((memory) => (
          <div
            className="rounded-md border border-line bg-slate-50 px-3 py-2"
            key={memory.id ?? memory.content}
          >
            <div className="mb-1 flex flex-wrap gap-2 text-[11px] font-medium text-muted">
              <span>{memory.layer}</span>
              <span>{memory.type}</span>
              <span>importance {memory.importance}</span>
              <span>access {memory.access_count}</span>
            </div>
            <p className="text-sm leading-5 text-ink">{memory.content}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function ReflectionSection({ reflections }: { reflections: Reflection[] }) {
  return (
    <section className="rounded-md border border-line bg-white">
      <div className="flex items-center justify-between border-b border-line px-4 py-3">
        <h3 className="text-sm font-semibold text-ink">Reflections</h3>
        <span className="text-xs text-muted">{reflections.length}</span>
      </div>
      <div className="max-h-56 space-y-2 overflow-y-auto p-3">
        {reflections.length === 0 ? (
          <p className="text-sm text-muted">No records.</p>
        ) : null}
        {reflections.map((reflection) => (
          <div
            className="rounded-md border border-line bg-slate-50 px-3 py-2"
            key={reflection.id ?? reflection.content}
          >
            <div className="mb-1 text-[11px] font-medium text-muted">
              importance {reflection.importance}
            </div>
            <p className="text-sm leading-5 text-ink">{reflection.content}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
