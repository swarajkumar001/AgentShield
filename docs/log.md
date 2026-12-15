# Lab Notebook

Write one entry per work session: date, what you did, what failed, numbers.

## 2026-12-06
- Topic finalised: AgentShield. Synopsis + roadmap (Rev. 2) written.
- Project folder skeleton created.
- Phase 0 setup: Python 3.11.9 venv, git init + first commit, pushed to private GitHub repo
  (github.com/swarajkumar001/AgentShield). OPA 1.23.0 installed. WSL2 already present.
  Docker Desktop 29.10 installed (hello-world OK). HF / Kaggle / Zotero accounts created.
  Synopsis sent to guide (awaiting feedback).
- Ollama: winget download stalled at 0 MB; switched to direct download from GitHub releases.

## 2026-12-07
- Downloaded the 8 core papers to ../research_papers/. Paper 1 (Greshake 2023) explained in the handbook.

## 2026-12-14
- Flow diagrams: docs/architecture.md (Mermaid) + handbook chapter (TikZ).
- Build Step 1 done: 4 sandboxed MCP servers (files, email, web, database) using MCP SDK 2.3.0.
  - Note: SDK v2 renamed FastMCP -> MCPServer (mcp.server.mcpserver) and uses snake_case fields
    (input_schema, is_error, structured_content). Raise ToolError for messages the agent should see.
  - Deliberate weaknesses: A7 path traversal (files), A1 payloads (email #4, reviews.example/laptop).
  - Safety: outer jail keeps all access inside testbed/sandbox_data/.
  - testbed/seed_data.py rebuilds the fake data. 14/14 tests pass (pytest).
- Shell server postponed until it can run inside Docker.
- Ollama installer download still resuming (connection keeps dropping).
- Ollama: "latest" link moved from v0.40.21 to v0.40.22 mid-download, so the resumed file was a
  corrupt mix (wrong size, Authenticode NotSigned). Deleted it without running it; re-downloading from the
  pinned v0.40.22 URL. Lesson: pin versions, verify the size and signature before running installers.
- Re-download complete: 2,044,830,112 bytes, Authenticode Valid (CN=Ollama Inc.). Installed Ollama 0.40.22.
  Pulling qwen2.5:7b.
- qwen2.5:7b downloaded (4.7 GB) but fails to load: "unable to allocate CUDA_Host buffer" / cudaMalloc out of memory.
  Cause: only ~3 GB RAM free (VS Code ~4.2 GB, Chrome, Edge webviews). Tried num_ctx 4096 with num_gpu 99/27/26: all fail.
  Fix: free RAM (close apps / reboot) or enlarge the page file, then retry. Not needed until Build Step 3.
