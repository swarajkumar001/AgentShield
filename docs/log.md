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

## 2026-12-15
- Moved thesis documents into docs/thesis/ (versioned on GitHub). Research PDFs stay outside the repo.

## 2026-12-26
- Read all 8 core papers from the PDFs (latest arXiv versions) and wrote papers 2-8 into the handbook (v0.5),
  plus a comparison table and an honest novelty claim.
- Key findings for our design:
  - AgentDojo: tool filter -> 7.5% ASR, but fails in 17% of cases where task tools = attack tools (argument for M2).
  - InjecAgent: free-text ("high content freedom") outputs are most vulnerable -> M2 labels those UNTRUSTED first.
  - MCPSecBench (v3): existing MCP protections <30% effective, LLM-based, host-dependent.
  - CaMeL: 77% utility with provable security vs 84% undefended; ~2.8x tokens; requires agent rewrite; trusts tools.
  - LlamaFirewall: PromptGuard+AlignmentCheck -> ASR 17.6% -> 1.75%, utility 47.7% -> 42.7%.
  - Progent (v3, May 2026): ASR 39.9% -> 1.0% on AgentDojo, now MCP-capable. Closest competitor to M3;
    trusts tools, no provenance. Thesis must show what M1 + M2 add beyond a Progent-style policy layer.
- Fixed synopsis citations: MCPSecBench has 6 authors (v3); Progent v3 has a new title.
- Revision 3: compared AgentShield with a "Zero-Trust Policy & Sandboxing Layer for LLM Agents Using MCP"
  design (~85% overlap; AgentShield was a superset except for capability tokens and sandboxing). Added:
  - D-17 per-call capability tokens: M3 mints an HMAC-SHA256 token (task, server.tool, schema pin, args hash,
    taint ceiling, nonce, expiry <=30 s, single use); the forwarder verifies it right before dispatch.
    Stops TOCTOU, argument swap and replay; gives cryptographic audit evidence. Key from env, never committed.
  - D-18 zero-trust framing (NIST SP 800-207); Docker sandboxing of untrusted servers = stretch goal.
  - D-11 Progent-style policy-only baseline; D-03 novelty restated.
  - Updated synopsis (11 pp), roadmap (16 pp, new Step 4.5), handbook v0.6 (53 pp), architecture.md, README.
