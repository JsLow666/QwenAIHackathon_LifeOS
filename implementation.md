# LifeOS MVP Implementation Plan

## Purpose

This document gives an AI engineer a clear step-by-step plan to build the LifeOS MVP.

The MVP should prove five things:

- Memories persist across sessions.
- Memories are stored with useful metadata.
- Chroma retrieves memories semantically using embeddings.
- The frontend dashboard shows stored, retrieved, reflected, and archived memories.
- The agent uses retrieved memories when generating responses.

Each step is intentionally small. Do not move to the next step until the verification method passes.

## Step 1: Create the Project Structure

Create the main project folders for the frontend, backend, and documentation.

Expected structure:

- frontend
- backend
- backend/app
- root documentation files

Verification:

Open the project folder and confirm that the frontend and backend folders exist. Confirm that introduction.md, tech_stack.md, and implementation.md are visible at the project root.

## Step 2: Initialize the Backend

Create a FastAPI backend inside the backend folder.

The backend should be able to start locally and expose a basic health check endpoint.

Verification:

Start the backend server. Open the health check endpoint in a browser. Confirm that the browser shows a successful response and the server terminal does not show errors.

## Step 3: Add Backend Configuration

Add environment configuration for the backend.

Required settings:

- Qwen API key
- Qwen base URL
- Qwen chat model
- Qwen embedding model
- SQLite database path
- Chroma storage path
- memory budget

Verification:

Start the backend with a local environment file. Confirm that the backend logs show the configuration loaded successfully without printing the secret API key.

## Step 4: Create the SQLite Database

Set up SQLite for structured project data.

Create tables for:

- messages
- memories
- reflections

Verification:

Start the backend once, then inspect the SQLite database using a database viewer or SQLite command-line tool. Confirm that the three tables exist.

## Step 5: Create the Chroma Vector Store

Set up Chroma as the local vector database for memory embeddings.

The vector store should persist data inside the configured Chroma folder.

Verification:

Start the backend and trigger vector store initialization. Confirm that the Chroma storage folder is created on disk.

## Step 6: Build the Qwen Client

Create a Qwen client module for all model calls.

The client should support:

- generating assistant responses
- extracting memories
- generating reflections
- creating embeddings

Verification:

Run a backend test action that sends a simple prompt to Qwen. Confirm that a real model response is returned. Then run an embedding test action and confirm that an embedding vector is returned.

## Step 7: Define Backend Request and Response Schemas

Create clear request and response schemas for the API.

Required schemas:

- chat request
- chat response
- memory object
- reflection object
- dashboard response

Verification:

Open the automatic FastAPI API documentation in the browser. Confirm that the expected request and response models appear for the API endpoints.

## Step 8: Implement Message Storage

Store every user and assistant message in SQLite.

Each message should include:

- session ID
- role
- content
- creation time

Verification:

Send one chat message through the backend. Inspect the SQLite database and confirm that both the user message and assistant response are stored.

## Step 9: Implement Memory Extraction

After each user message, ask Qwen to extract only important long-term memories.

Each extracted memory should include:

- content
- layer
- type
- importance
- confidence

Only store memories with importance of 5 or higher.

Verification:

Send a message containing a clear long-term fact, such as the user joining the Qwen AI Hackathon and choosing the MemoryAgent track. Confirm that at least one memory is created in the memories table.

## Step 10: Store Memory Metadata in SQLite

Save each accepted memory in SQLite.

Each memory should include:

- content
- layer
- type
- importance
- confidence
- created time
- last accessed time
- access count
- status
- Chroma ID

Verification:

Inspect the memories table after sending a memory-worthy message. Confirm that the saved memory has complete metadata and active status.

## Step 11: Store Memory Embeddings in Chroma

For every accepted memory, generate an embedding and store it in Chroma.

The Chroma record should use the same memory ID or a traceable Chroma ID linked to SQLite.

Verification:

After storing a memory, inspect the Chroma collection using a small manual query or a temporary debug endpoint. Confirm that the memory text can be found in Chroma.

## Step 11A: Add Write-Time Memory Deduplication

Before saving a new extracted memory, compare it against active memories in Chroma.

If the nearest active memory is highly similar, strengthen the existing memory instead of creating a duplicate.

The MVP similarity threshold is 0.88.

Verification:

Send two very similar messages about the same user fact or project. Confirm that the second message does not create a new duplicate memory. Confirm that the existing memory has stronger metadata, such as increased access count or updated last accessed time.

## Step 12: Implement Semantic Memory Retrieval

When the user sends a new message, generate an embedding for the query and retrieve similar memories from Chroma.

Only active memories should be retrieved for normal chat responses.

Verification:

First, store a memory saying the user is building LifeOS for the Qwen MemoryAgent track. Then ask a related question using different wording, such as asking for help improving the project pitch. Confirm that the LifeOS memory is retrieved even though the exact words are different.

## Step 13: Implement Memory Reranking

Rerank retrieved memories using:

- vector similarity
- importance
- recency
- access count

Return only the top memories according to the configured memory budget.

Verification:

Create several memories with different importance values. Ask a related question. Confirm that the response includes only the highest-ranked memories and does not exceed the configured memory budget.

## Step 14: Track Memory Access

When a memory is used in a response, update its access count and last accessed time.

Verification:

Ask a question that retrieves a known memory. Inspect the memories table before and after the request. Confirm that the access count increases and the last accessed time changes.

## Step 15: Build the Context Builder

Create a compact context block from the top retrieved memories.

The context should include:

- relevant memories
- generated reflections if available
- the current user message

Verification:

Use backend logs or a debug response field to inspect the context sent to Qwen. Confirm that only the selected memories are included and that unrelated memories are excluded.

## Step 16: Connect Retrieved Memories to Qwen Responses

Use the context builder output when generating the final assistant response.

The assistant should answer as if it remembers the relevant user history.

Verification:

In a new session, ask a question that depends on previously stored memories. Confirm that the assistant refers to the correct project context without the user repeating it.

## Step 17: Add the Chat Endpoint

Expose the main chat endpoint.

The endpoint should return:

- assistant response
- retrieved memories
- newly extracted memories

Verification:

Send a chat request from the API documentation page. Confirm that the response includes all three expected parts.

## Step 18: Add the Memories Endpoint

Expose an endpoint that returns active and archived memories.

Verification:

Open the memories endpoint in the browser or API documentation page. Confirm that stored memories are returned and grouped or labeled by status.

## Step 19: Add the Dashboard Endpoint

Expose an endpoint that returns dashboard data.

The response should include:

- active memories
- archived memories
- reflections
- latest retrieved memories
- memory count by layer

Verification:

Open the dashboard endpoint. Confirm that all dashboard sections are present, even if some sections are empty.

## Step 20: Implement Reflection Generation

Add a manual reflection generation endpoint.

When triggered, the backend should ask Qwen to summarize patterns from active memories into one to three high-level reflections.

Verification:

Create at least three related memories. Trigger reflection generation. Confirm that at least one reflection appears in the reflections table and dashboard endpoint.

## Step 21: Include Reflections During Retrieval

Make active reflections available to the context builder.

Reflections should help the agent answer with higher-level understanding.

Verification:

Generate a reflection about the user's project direction. Ask for project advice. Confirm that the assistant response uses the reflection meaningfully.

## Step 22: Implement Memory Decay

Add a manual decay endpoint.

The endpoint should archive low-value or low-confidence memories.

Verification:

Create or edit a memory with low importance or low confidence. Trigger memory decay. Confirm that the memory status changes from active to archived.

## Step 23: Exclude Archived Memories from Normal Retrieval

Archived memories should remain visible in the dashboard but should not be used in normal chat retrieval.

Verification:

Archive a memory, then ask a question related to that memory. Confirm that the memory appears in the archived dashboard section but is not included in the retrieved memories for the chat response.

## Step 24: Initialize the Frontend

Create the Next.js frontend with TypeScript and Tailwind CSS.

Verification:

Start the frontend development server. Open the local frontend URL in a browser. Confirm that the page loads without errors.

## Step 25: Build the Chat View

Create a simple chat interface.

The chat view should allow the user to:

- type a message
- send the message to the backend
- see the assistant response

Verification:

Send a message from the frontend. Confirm that the assistant response appears in the chat view.

## Step 26: Show Retrieved Memories in the Chat View

After each assistant response, show the memories that were retrieved for that response.

Verification:

Ask a question that should trigger memory recall. Confirm that the chat view displays the retrieved memories near the assistant response.

## Step 27: Build the Memory Dashboard

Create a dashboard screen that shows:

- active memories
- latest retrieved memories
- reflections
- archived memories
- memory count by layer

Verification:

Open the dashboard after using the chat. Confirm that the stored memories and retrieved memories are visible.

## Step 28: Add Reflection and Decay Buttons

Add frontend buttons for:

- generating reflections
- running memory decay

Verification:

Click the reflection button and confirm that a new reflection appears. Click the decay button and confirm that low-value memories move to the archived section.

## Step 29: Add Basic Loading and Error States

Add simple loading and error states for chat, dashboard loading, reflection generation, and memory decay.

Verification:

Temporarily disconnect the backend or use an invalid API key. Confirm that the frontend shows a readable error instead of silently failing or crashing.

## Step 30: Prepare the Demo Dataset

Prepare a short sequence of messages that demonstrate the system.

The demo should cover:

- storing hackathon context
- recalling context in a later question
- generating a reflection
- archiving a low-value memory

Verification:

Run through the demo sequence from a clean database. Confirm that every step produces the expected visible result in the dashboard.

## Step 31: Test Cross-Session Memory

Confirm that memories persist after refreshing the browser and restarting the backend.

Verification:

Store a memory, stop the backend, restart it, refresh the frontend, and ask a related question. Confirm that the memory is still retrieved.

## Step 32: Test Memory Budget

Confirm that the system respects the configured memory budget.

Verification:

Create more memories than the memory budget allows. Ask a broad question. Confirm that only the configured number of memories is included in the retrieved memory list.

## Step 33: Test Chroma and SQLite Consistency

Confirm that SQLite memory records and Chroma vector records stay linked.

Verification:

Store several memories. For each active memory shown in SQLite, confirm that a matching record exists in Chroma through the memory ID or Chroma ID.

## Step 34: Add README Run Instructions

Update the README with setup and run instructions for the MVP.

Include:

- backend setup
- frontend setup
- environment variables
- how to start both apps
- how to run the demo

Verification:

Ask another person or a fresh AI agent to follow the README from scratch. Confirm that they can start the project without asking for missing steps.

## Step 35: Final Local Demo Check

Run the complete app locally.

Verification:

Complete the full demo flow:

- send a first-session message
- confirm memories are stored
- ask a second-session question
- confirm relevant memories are retrieved
- generate a reflection
- run memory decay
- confirm archived memories are visible but not retrieved

## Step 36: Deploy the MVP

Deploy the frontend and backend to Alibaba Cloud ECS or another hackathon-approved deployment environment.

The deployed app should keep SQLite and Chroma data in persistent storage.

Verification:

Open the deployed URL. Run the same demo flow used locally. Confirm that the deployed version stores, retrieves, reflects, and archives memories correctly.

## Step 37: Prepare the Judging Explanation

Prepare a short technical explanation of how LifeOS works.

The explanation should cover:

- Qwen for chat, extraction, reflection, and embeddings
- SQLite for metadata
- Chroma for vector retrieval
- reranking by importance, recency, and access count
- dashboard proof of persistent memory
- manual reflection and forgetting for the MVP

Verification:

Give the explanation while showing the dashboard. Confirm that a viewer can understand what was remembered, what was retrieved, and why the answer was personalized.

## Completion Criteria

The MVP is complete when:

- The user can chat with the agent.
- Important memories are extracted and stored.
- Stored memories survive refresh and backend restart.
- Chroma retrieves semantically related memories.
- The agent uses retrieved memories in responses.
- The dashboard shows active memories, retrieved memories, reflections, archived memories, and memory counts.
- Reflection generation works manually.
- Memory decay works manually.
- Archived memories are visible but excluded from normal retrieval.
- The project can be run from README instructions.
