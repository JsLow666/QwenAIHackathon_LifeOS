# LifeOS

## A Lifelong Memory Operating System for AI Agents

**Qwen Global AI Hackathon 2026**  
**Track 1: MemoryAgent**

LifeOS is a persistent memory layer for AI agents that helps them remember what matters, forget what no longer matters, and become more useful across multi-turn and cross-session interactions.

Instead of treating memory as a transcript archive, LifeOS treats memory as a living system. It extracts meaningful experiences, preferences, goals, behaviors, and reflections from user interactions, then ranks and retrieves them under a limited context budget.

The result is an agent that does not simply store conversations. It learns from experience.

## Problem

Modern AI assistants are powerful in the moment but weak across time.

Most agents forget everything after a session. Some systems add memory, but often by storing too much, too permanently, and too loosely. This creates several practical problems:

- Important user preferences are lost between sessions.
- Old or incorrect memories can continue influencing future answers.
- Large memory stores become expensive and slow to search.
- Limited context windows force the agent to choose what to recall.
- Personalization remains shallow because raw conversation history is not the same as understanding.

Human memory works differently. People remember important events, stable facts, repeated behaviors, and higher-level patterns. They also forget trivial or outdated details.

LifeOS brings this principle to AI agents.

## Core Idea

Most memory systems follow a simple pipeline:

```text
Conversation -> Store -> Retrieve
```

LifeOS uses a lifelong memory cycle:

```text
Observe -> Extract -> Classify -> Score -> Store -> Reflect -> Retrieve -> Decay -> Forget
```

This makes memory selective, explainable, and adaptive. The goal is not to maximize storage. The goal is to maximize useful recall.

## Memory Hierarchy

LifeOS organizes memories into four layers inspired by cognitive science.

### 1. Working Memory

Working memory contains short-term information needed during the current session.

Examples:

- Current conversation state
- Recent user requests
- Temporary reasoning context
- Active task details

Working memory is fast, small, and automatically cleared or compressed after the session.

### 2. Episodic Memory

Episodic memory stores important events and experiences.

Examples:

- User joined the Qwen Global AI Hackathon.
- User chose the MemoryAgent track.
- User built a prototype for a persistent memory agent.
- User completed a project, internship, course, or application.

Episodic memories are time-based and support timeline reasoning.

### 3. Semantic Memory

Semantic memory stores stable facts about the user.

Examples:

- User studies Computer Science.
- User is interested in AI agents.
- User prefers Python for prototypes.
- User is building projects for hackathons.

Semantic memories are durable, high-value, and frequently useful for personalization.

### 4. Procedural Memory

Procedural memory stores interaction patterns and behavioral preferences.

Examples:

- User prefers architecture explanations before implementation.
- User learns best through project-based examples.
- User likes step-by-step plans.
- User wants concise but practical technical writing.

Procedural memories help the agent adapt how it responds, not only what it remembers.

## Memory Object

Each memory is stored as a structured object rather than plain text.

```json
{
  "memory_id": "mem_001",
  "user_id": "user_123",
  "layer": "semantic",
  "type": "preference",
  "content": "User prefers Python for AI prototypes.",
  "source": "conversation",
  "importance": 8,
  "confidence": 0.92,
  "created_at": "2026-06-24T10:00:00Z",
  "last_accessed": "2026-06-24T10:30:00Z",
  "access_count": 3,
  "status": "active"
}
```

This structure enables explainable retrieval, ranking, decay, auditing, and controlled deletion.

## Importance Scoring

LifeOS assigns every candidate memory an importance score from 1 to 10.

Low-importance memory:

```text
User ate bread for breakfast.
Importance: 1/10
```

High-importance memory:

```text
User wants to become an AI engineer.
Importance: 10/10
```

Importance is estimated using factors such as:

- Long-term relevance
- User identity or goals
- Repeated mention
- Explicit user preference
- Future decision impact
- Emotional or milestone significance

This prevents the system from treating every sentence as equally valuable.

## Reflection Memory

Reflection is one of the key innovations in LifeOS.

The system periodically analyzes accumulated memories and generates higher-level insights.

Observed memories:

- User is learning AI.
- User is joining hackathons.
- User is building agent systems.
- User asks for architecture and project explanations.

Generated reflection:

```text
User is transitioning toward an AI engineering career path and benefits from project-based technical guidance.
```

Reflection memories reduce retrieval cost. Instead of injecting dozens of low-level memories into the context window, LifeOS can inject a small number of high-level insights.

## Memory Decay and Forgetting

LifeOS does not store everything forever.

Each memory receives a dynamic memory score:

```text
Memory Score = Importance x Recency x Access Frequency x Confidence
```

Memories gradually lose priority when they become old, rarely accessed, low-confidence, or contradicted by newer information.

Depending on the score and memory type, LifeOS can:

- Keep the memory active
- Reduce retrieval priority
- Compress several memories into a summary
- Archive the memory
- Delete low-value memories

This directly addresses one of the hardest parts of persistent memory: timely forgetting.

## Context Budget Optimizer

Agents cannot place every memory into the prompt. LifeOS includes a context budget optimizer that selects only the most useful memories for the current query.

For each query, candidate memories are ranked with:

```text
Final Score =
0.50 x Relevance +
0.30 x Importance +
0.20 x Recency
```

The context builder then chooses the best memory mix:

- Critical semantic facts
- Relevant episodic events
- Useful procedural preferences
- High-level reflections
- Recent working memory

This helps the agent answer with better personalization while using fewer tokens.

## System Architecture

Memory write path:

```text
User Interaction
-> Qwen-powered Agent
-> Memory Extractor
-> Memory Classifier
-> Importance Scorer
-> Conflict Detector
-> Memory Store
-> Reflection Engine
```

Memory read path:

```text
User Query
-> Query Analyzer
-> Memory Retriever
-> Memory Ranker
-> Reflection Retriever
-> Context Budget Optimizer
-> Qwen Model
-> Personalized Response
```

Maintenance path:

```text
Scheduled Memory Review
-> Decay Calculator
-> Contradiction Check
-> Compression
-> Archive or Forget
```

## Example Use Case

Session 1:

```text
User: I am joining the Qwen AI Hackathon. I picked the MemoryAgent track.
LifeOS stores:
- Episodic: User joined the Qwen AI Hackathon.
- Semantic: User is interested in memory agents.
- Procedural: User wants help refining project ideas.
```

Session 2:

```text
User: Help me improve my pitch.
Agent recalls:
- User is building LifeOS for the Qwen MemoryAgent track.
- User wants a persistent memory system with reflection and forgetting.
- User prefers practical, structured project explanations.
```

Response:

```text
The agent gives feedback tailored to the hackathon track, the user's project direction, and the user's preferred explanation style.
```

## What Makes LifeOS Different

LifeOS is different from basic memory systems in five ways:

1. It stores structured memories, not raw transcripts.
2. It separates working, episodic, semantic, and procedural memory.
3. It generates reflection memories to compress experience into insight.
4. It uses decay and forgetting to prevent outdated memory from polluting future decisions.
5. It optimizes recall for limited context windows.

This makes LifeOS practical for real agents that need to improve over time without becoming slower, noisier, or less reliable.

## Hackathon Alignment

LifeOS directly addresses the MemoryAgent track requirements:

- Persistent memory across sessions
- Autonomous accumulation of experience
- User preference learning
- Improved decision-making over time
- Efficient memory storage and retrieval
- Timely forgetting of outdated information
- Critical recall under limited context windows

It also aligns with the hackathon judging criteria:

- **Innovation and AI creativity:** cognitive memory hierarchy, reflection memory, decay-based forgetting, and context budget optimization.
- **Technical depth and engineering:** modular memory pipeline, structured schema, ranking formulas, conflict handling, and scheduled memory maintenance.
- **Problem value and impact:** applicable to personal assistants, coding agents, education agents, productivity agents, and enterprise copilots.
- **Presentation and documentation:** the system can be demonstrated visually through memory timelines, ranked retrieval explanations, and before/after cross-session responses.

## MVP Scope

The hackathon MVP should focus on a working demo with measurable memory behavior.

Core features:

- Chat interface powered by Qwen Cloud API
- Persistent memory database
- Memory extraction from conversations
- Four-layer memory classification
- Importance and confidence scoring
- Query-based retrieval and ranking
- Reflection generation
- Memory decay and archive logic
- Context builder with a configurable memory budget
- Memory dashboard showing what was stored, recalled, reflected, and forgotten

## Suggested Demo

A strong demo can show three sessions:

1. **First session:** the user shares goals, preferences, and project context.
2. **Second session:** the agent recalls relevant memories and adapts its answer without being reminded.
3. **Third session:** the user updates or contradicts an old preference, and LifeOS lowers confidence in the outdated memory while prioritizing the new one.

The demo should make memory behavior visible:

- Which memories were extracted
- Why each memory received its importance score
- Which memories were retrieved for the answer
- Which memories were compressed, archived, or forgotten

## Vision

LifeOS aims to become a reusable memory operating system for AI agents.

Any agent should be able to plug into LifeOS and gain lifelong memory: the ability to learn user preferences, understand long-term goals, remember meaningful events, adapt behavior, and forget outdated context.

The future of AI agents is not just bigger models. It is agents that accumulate experience responsibly.

LifeOS is a step toward that future.
