export type Memory = {
  id: number | null;
  content: string;
  layer: "episodic" | "semantic" | "procedural";
  type: string;
  importance: number;
  confidence: number;
  created_at: string | null;
  last_accessed: string | null;
  access_count: number;
  status: "active" | "archived";
  chroma_id: string | null;
};

export type Reflection = {
  id: number | null;
  content: string;
  importance: number;
  created_at: string | null;
  status: "active" | "archived";
};

export type DashboardData = {
  active_memories: Memory[];
  archived_memories: Memory[];
  reflections: Reflection[];
  latest_retrieved_memories: Memory[];
  memory_count_by_layer: Partial<Record<Memory["layer"], number>>;
};

export type ChatExchange = {
  userMessage: string;
  assistantResponse: string;
  retrievedMemories: Memory[];
  newMemories: Memory[];
};
