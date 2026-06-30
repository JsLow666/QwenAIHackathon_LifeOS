# LifeOS

LifeOS is an MVP persistent memory system for the Qwen Global AI Hackathon MemoryAgent track. It uses Qwen for chat, memory extraction, reflection, and embeddings; SQLite for metadata; Chroma for vector retrieval; and a Next.js dashboard to show what the agent remembers.

## Project Structure

- `backend`: FastAPI backend
- `frontend`: Next.js frontend
- `introduction.md`: project pitch
- `tech_stack.md`: MVP stack and architecture
- `implementation.md`: build plan
- `demo_dataset.md`: demo script

## Backend Setup

From the project root:

```powershell
cd C:\Users\user\Documents\QwenAIHackathon\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create the backend environment file:

```powershell
Copy-Item ..\.env.example .env
```

Edit `backend\.env` and set:

- `QWEN_API_KEY`
- `QWEN_BASE_URL`
- `QWEN_MODEL`
- `QWEN_EMBEDDING_MODEL`
- `DATABASE_PATH`
- `CHROMA_PATH`
- `MEMORY_BUDGET`

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## Frontend Setup

Open a new PowerShell window:

```powershell
cd C:\Users\user\Documents\QwenAIHackathon\frontend
Copy-Item .env.example .env.local
npm.cmd install
npm.cmd run dev
```

Open:

```text
http://localhost:3000
```

Use `npm.cmd` on Windows because PowerShell may block `npm.ps1`.

## Demo Flow

Use [demo_dataset.md](demo_dataset.md) for the full demo script.

Short version:

1. Tell the agent you are joining the Qwen AI Hackathon and building LifeOS for the MemoryAgent track.
2. Send a similar LifeOS message to show deduplication.
3. Ask for help improving the project pitch without repeating the context.
4. Add a preference such as architecture-first explanations.
5. Click Reflect.
6. Click Decay.
7. Ask what to focus on next.

## Useful Backend Checks

Health check:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/health"
```

Dashboard:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/dashboard"
```

Active memories:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/memories?status=active"
```

Manual reflection:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/reflections/generate" -Method Post
```

Manual decay:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/memories/decay" -Method Post
```

## Deduplication Behavior

When a new memory is extracted, LifeOS generates its embedding and checks Chroma for the closest active memory. If the similarity score is at least `0.88`, LifeOS does not store a duplicate. It strengthens the existing memory by increasing access count, updating last accessed time, and keeping the strongest importance and confidence values.

This keeps memory retrieval efficient and prevents the context window from being filled with repeated versions of the same fact.
