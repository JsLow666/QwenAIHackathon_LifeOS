# LifeOS MVP Demo Dataset

## Goal

Use this sequence to demonstrate persistent memory, semantic retrieval, deduplication, reflection, and forgetting.

## Demo Prerequisites

Start the backend and frontend before running the demo.

Recommended clean start:

- Delete the local SQLite database if you want an empty memory state.
- Delete the local Chroma folder if you want an empty vector store.
- Restart the backend.
- Refresh the frontend.

## Demo Message 1: Store Hackathon Context

Send this in the chat:

I am joining the Qwen AI Hackathon. I picked the MemoryAgent track. I want to build LifeOS, a persistent memory system for AI agents.

Expected result:

- The assistant responds normally.
- The dashboard shows a new active memory about Qwen, MemoryAgent, or LifeOS.
- The memory has high importance.

## Demo Message 2: Test Deduplication

Send this similar message:

I am working on LifeOS for the Qwen MemoryAgent hackathon track, focused on persistent memory for AI agents.

Expected result:

- LifeOS should not create a separate near-duplicate memory when the similarity threshold is met.
- The existing similar memory should be strengthened instead.
- The memory access count should increase or the metadata should show it was reinforced.

## Demo Message 3: Recall Without Repeating

Send this in a new chat turn:

Can you help me improve my project pitch?

Expected result:

- The assistant recalls the LifeOS/Qwen/MemoryAgent context without you repeating it.
- Retrieved memories appear under the assistant response.
- The dashboard shows recently retrieved memories.

## Demo Message 4: Add User Preference

Send this:

I prefer architecture explanations before code, and I like practical MVP-first guidance.

Expected result:

- A procedural memory is stored.
- Future responses should lean toward architecture-first, MVP-focused explanations.

## Demo Action 5: Generate Reflection

Click Reflect.

Expected result:

- A reflection appears in the dashboard.
- The reflection should summarize the user's broader direction, such as building an AI engineering project around persistent memory agents.

## Demo Action 6: Run Decay

Click Decay.

Expected result:

- Low-value or low-confidence memories are archived if any exist.
- Archived memories appear separately in the dashboard.
- Archived memories should not appear in normal retrieval.

## Demo Message 7: Confirm Reflection Context

Send this:

What should I focus on next for this project?

Expected result:

- The assistant uses active memories and reflections to give project-specific advice.
- The answer should be personalized to LifeOS, Qwen, MemoryAgent, persistent memory, and MVP delivery.
