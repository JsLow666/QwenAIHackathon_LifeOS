# LifeOS MVP Tech Stack

## Project Structure and Technical Architecture

This document describes the MVP version of LifeOS for the Qwen Global AI Hackathon 2026 MemoryAgent track.

The goal of the MVP is not to build a full production memory platform. The goal is to prove the core idea clearly:

- The agent remembers useful information across sessions.
- The agent retrieves relevant memories when answering.
- The agent creates simple reflections from repeated memories.
- The agent can reduce or archive outdated memories.
- The user can inspect what the agent remembered and why.

## MVP Architecture

```text
Web UI
-> FastAPI Backend
-> Qwen Cloud API
-> SQLite Metadata Database
-> Chroma Vector Database
```

Keep the system small. One backend service is enough for the MVP.

## MVP Tech Stack

### Frontend

**Framework:** Next.js  
**Language:** TypeScript  
**Styling:** Tailwind CSS

The frontend needs two main screens:

- Chat view
- Memory dashboard

The dashboard should stay focused. It exists to prove that memories are actually being stored, retrieved, reflected, and archived.

Dashboard sections:

- Active memories
- Memories retrieved for the latest response
- Generated reflections
- Archived memories
- Memory count by layer

### Backend

**Framework:** FastAPI  
**Language:** Python  
**Validation:** Pydantic

The backend handles:

- Chat requests
- Qwen Cloud API calls
- Memory extraction
- Memory retrieval
- Memory scoring
- Reflection generation
- Simple memory decay

### AI Model

**Provider:** Qwen Cloud API

Use Qwen for:

- Final assistant response
- Extracting memories from user messages
- Generating short reflection memories

For the MVP, avoid using the model for every small step. Simple Python rules are enough for classification, scoring, and decay.

### Database

**Metadata Database:** SQLite  
**Vector Database:** Chroma

Use SQLite and Chroma together:

- SQLite stores messages, memory metadata, scores, status, and timestamps.
- Chroma stores memory embeddings for semantic search.

This is still MVP-friendly because both can run locally without managing PostgreSQL, Redis, or a cloud database.

### Embeddings

**Embedding Provider:** Qwen embedding model if available through Qwen Cloud  
**Fallback:** sentence-transformers local embedding model

Embeddings are created whenever a memory is stored. The memory content and metadata are saved in SQLite, while the embedding is saved in Chroma using the same memory ID.

### Retrieval

Use Chroma for semantic retrieval, then rerank with simple metadata scores:

- Vector similarity from Chroma
- Importance score from SQLite
- Recency score from SQLite
- Access count from SQLite
- Status filter, such as active or archived

This gives the MVP real memory search while keeping the logic easy to explain.

### Memory Deduplication

Before storing a new extracted memory, LifeOS checks whether a highly similar active memory already exists.

MVP rule:

```text
If nearest active memory similarity >= 0.88:
  do not create a duplicate memory
  strengthen the existing memory
else:
  store a new memory and embedding
```

Strengthening means:

- keep the highest importance score
- keep the highest confidence score
- increase access count
- update last accessed time

This prevents repeated memories from wasting retrieval slots and context budget.

## Recommended Repository Structure

```text
lifeos/
  frontend/
    app/
      page.tsx
    components/
      ChatBox.tsx
      MemoryDashboard.tsx
      RetrievedMemoryPanel.tsx
      ReflectionPanel.tsx
    package.json

  backend/
    app/
      main.py
      database.py
      vector_store.py
      qwen_client.py
      memory_service.py
      schemas.py
    requirements.txt

  introduction.md
  tech_stack.md
  README.md
  .env.example
```

This structure keeps the project easy to understand during judging.

## Backend Files

### main.py

FastAPI entry point.

Main endpoints:

```text
POST /chat
GET /memories
POST /memories/decay
POST /reflections/generate
```

### qwen_client.py

Small wrapper around Qwen Cloud API.

Functions:

```text
generate_response()
extract_memories()
generate_reflection()
generate_embedding()
```

If Qwen embedding access is not available, `generate_embedding()` can call a local sentence-transformers model instead.

### vector_store.py

Small wrapper around Chroma.

Functions:

```text
add_memory_embedding()
query_similar_memories()
delete_memory_embedding()
```

### memory_service.py

Core LifeOS MVP logic.

Functions:

```text
save_message()
extract_and_store_memories()
retrieve_memories()
rank_memories()
build_context()
generate_reflection()
apply_decay()
deduplicate_memory()
```

### database.py

SQLite setup and helper functions.

For the MVP, direct SQL is acceptable. An ORM is optional but not required. Keep the schema small and readable.

### schemas.py

Pydantic request and response models.

## Minimal Database Schema

### messages

```text
id
session_id
role
content
created_at
```

### memories

```text
id
content
layer
type
importance
confidence
created_at
last_accessed
access_count
status
chroma_id
```

### reflections

```text
id
content
importance
created_at
status
```

This is enough to show persistent memory, retrieval, reflection, and forgetting.

## Memory Layers in MVP

Keep the four memory layers, but implement them simply:

```text
working: current conversation only, not stored permanently
episodic: events and milestones
semantic: stable facts and interests
procedural: user preferences and interaction style
```

The database only stores episodic, semantic, and procedural memories. Working memory can be the last few chat messages.

## Memory Extraction

After each user message, ask Qwen to return a small JSON list of memory candidates.

Example prompt goal:

```text
Extract only important long-term memories from this user message.
Ignore temporary or trivial details.
Return JSON with content, layer, type, importance, and confidence.
```

Example output:

```json
[
  {
    "content": "User is participating in the Qwen AI Hackathon.",
    "layer": "episodic",
    "type": "event",
    "importance": 8,
    "confidence": 0.95
  }
]
```

Only store memories with importance 5 or higher.

## Memory Retrieval

For each user query:

1. Convert the query into an embedding.
2. Ask Chroma for similar active memories.
3. Load memory metadata from SQLite.
4. Rerank using similarity, importance, recency, and access count.
5. Return the top 5 memories.

Simple MVP formula:

```text
score =
0.60 x vector_similarity +
0.25 x importance +
0.10 x recency_bonus +
0.05 x access_bonus
```

This lets LifeOS retrieve memories even when the user does not repeat the exact same words.

Before a memory reaches retrieval, the write path already reduces near-duplicates. This keeps Chroma cleaner and makes the top 5 memory budget more useful.

## Context Building

The backend builds a compact context block before calling Qwen.

Example:

```text
Relevant memories:
- User is participating in the Qwen AI Hackathon.
- User chose the MemoryAgent track.
- User prefers MVP-first implementation.

User message:
Help me design the demo flow.
```

Keep the memory budget small:

```text
MEMORY_BUDGET=5
```

This directly demonstrates limited-context memory selection.

## Reflection MVP

Reflection does not need to run automatically.

For the MVP, add a button or endpoint:

```text
POST /reflections/generate
```

When triggered, Qwen looks at the top active memories and generates 1 to 3 high-level reflections.

Example:

```text
User is building an AI agent project focused on persistent memory and prefers practical MVP guidance.
```

Store reflections in the same database and include them during retrieval.

## Forgetting MVP

Do not build complex forgetting.

Use a manual endpoint:

```text
POST /memories/decay
```

Simple rule:

```text
If importance <= 4 and access_count == 0, mark as archived.
If confidence < 0.5, mark as archived.
```

For the demo, show that low-value memories disappear from active retrieval but remain visible as archived memories.

This proves timely forgetting without adding unnecessary complexity.

## API Endpoints

### POST /chat

Receives a user message and returns:

```text
assistant response
retrieved memories
new memories extracted
```

### GET /memories

Returns all active and archived memories.

### GET /dashboard

Returns dashboard data:

```text
active memories
archived memories
reflections
latest retrieved memories
memory counts by layer
```

### POST /reflections/generate

Generates reflection memories from active memories.

### POST /memories/decay

Archives low-value or low-confidence memories.

These five endpoints are enough for the MVP.

## Environment Variables

```text
QWEN_API_KEY=
QWEN_BASE_URL=
QWEN_MODEL=
QWEN_EMBEDDING_MODEL=
DATABASE_PATH=./lifeos.db
CHROMA_PATH=./chroma_db
MEMORY_BUDGET=5
```

## MVP Demo Flow

### Session 1: Teach the Agent

User tells the agent:

```text
I am joining the Qwen AI Hackathon. I picked the MemoryAgent track. I want to build LifeOS, a persistent memory system for agents.
```

LifeOS extracts and stores memories.

The dashboard shows the stored memories under episodic, semantic, and procedural layers.

### Session 2: Recall Without Repeating

User asks:

```text
Can you help me improve my project pitch?
```

LifeOS retrieves hackathon and LifeOS memories, then Qwen answers with personalized context.

The dashboard shows which memories were retrieved for this answer.

### Session 3: Reflection

User clicks generate reflection.

LifeOS creates a higher-level memory such as:

```text
User is building an AI engineering portfolio through practical agent projects.
```

The dashboard shows the generated reflection.

### Session 4: Forgetting

User triggers decay.

LifeOS archives low-value memories and keeps important ones active.

The dashboard shows archived memories separately from active memories.

## MVP Build Order

1. Build FastAPI backend with `/chat`.
2. Add SQLite tables for messages, memories, and reflections.
3. Connect Qwen Cloud API for response generation.
4. Add Qwen-based memory extraction.
5. Add Chroma vector database.
6. Add embedding generation for stored memories and user queries.
7. Add semantic retrieval with Chroma.
8. Add simple reranking with importance, recency, and access count.
9. Add context builder with top 5 memories.
10. Build Next.js chat UI.
11. Add memory dashboard.
12. Add manual reflection endpoint.
13. Add manual decay endpoint.
14. Deploy the app on Alibaba Cloud ECS.

## Out of Scope for MVP

Do not build these in the first version:

- Multi-user authentication
- Redis
- Celery
- PostgreSQL
- pgvector
- Complex contradiction detection
- Automatic scheduled jobs
- Full admin dashboard with permissions
- Memory graph visualization
- Fine-grained permissions

These can be future improvements after the MVP works.

## Why This MVP Works

This MVP is small enough to finish, but still proves the main LifeOS idea.

It demonstrates persistent memory, semantic retrieval, memory ranking, reflection, and forgetting. The dashboard makes the memory system visible, so judges can see that LifeOS is actually storing and recalling memories instead of behaving like a normal chatbot.
