# AgentShield – Decision Log (Revision 3)

> Record every important design choice here. Format: **Context → Options → Decision → Reason → Status**.
> Status: `Proposed` → `Accepted` → (`Revised`, with the reason in the change history).
> Mirrors Appendix A of [roadmap.pdf](roadmap.pdf).

| ID | Phase | Decision | Options considered | Recommended choice | Reason | Status |
|---|---|---|---|---|---|---|
| D-01 | 0 | Primary LLM | Llama 3.1 8B, Qwen 2.5 7B, GPT/Claude API | Qwen 2.5 7B / Llama 3.1 8B via Ollama | Free, local, tool calling, reproducible | Proposed |
| D-02 | 0 | Agent framework | LangGraph, plain loop, OpenAI Agents SDK | LangGraph (or plain loop) | Popular in industry; MCP adapters | Proposed |
| D-03 | 1 | Novelty claim | — | Zero-trust MCP gateway: tool-metadata integrity (M1) + value-level taint (M2) + OPA policies with per-call capability tokens (M3) + selective M4; security–utility–latency Pareto frontier; A1–A7 benchmark | Literature review: no existing defence checks the tools themselves; Progent (v3) already does argument policies on MCP | Revised |
| D-04 | 2 | LLMs to evaluate | 1–4 models | 2–3 (small open, larger open, optional API) | Supports model-agnostic claim | Proposed |
| D-05 | 3 | Dataset split | Random 60/40; template-disjoint; family-held-out | Template-disjoint + leave-one-family-out test | Random split leaks paraphrases into test and inflates M4 | Revised |
| D-06 | 4 | Taint granularity & matching | Session- vs value-level; exact, n-gram, embeddings | Value-level; exact + n-gram after decoding; session-level only as ablation; embeddings stretch | Avoids over-tainting; explainable | Revised |
| D-07 | 4 | Detector model | DistilBERT, DeBERTa-v3-small, Prompt Guard | DeBERTa-v3-small (ONNX) | Accurate, fast on CPU | Proposed |
| D-08 | 4 | Medium-risk action | block, ask_user | ask_user | Keeps utility; human-in-the-loop | Proposed |
| D-09 | 5 | Dashboard | Streamlit, React | Streamlit | Fast to build | Proposed |
| D-10 | 5 | State store | SQLite, Redis, PostgreSQL | SQLite (dev) → Redis (scaled) | Enables stateless replicas | Proposed |
| D-11 | 6 | Baselines & benchmarks | None, Spotlighting, Prompt Guard, LlamaFirewall, Progent-style policy layer, CaMeL; AgentDojo, InjecAgent, MCPSecBench | None, Spotlighting, Prompt Guard/LlamaFirewall, classifier-only, **Progent-style policy-only (argument rules without M1/M2)**, M1–M3-only; all three benchmarks + own; CaMeL discussed qualitatively | Progent is the closest competitor: the thesis must show what M1 and M2 add beyond argument policies | Revised |
| D-12 | 4 | Policy engine (M3) | Custom YAML, OPA/Rego, Cedar | OPA/Rego as sidecar | Industry standard (CNCF), testable, hot-reload | Proposed |
| D-13 | 4 | Pipeline design | Sequential all-modules; async short-circuit | Async; M1–M3 first, M4 only if uncertain; M5 off hot path | Minimises p95 latency | Proposed |
| D-14 | 4–5 | Observability (M5) | JSON logs only; JSON + OpenTelemetry | JSON + OTel → Collector → Jaeger | End-to-end traceability; per-module timings | Proposed |
| D-15 | 4 | Drift tests (M1) | Hash only; z-score; Jaccard; KL; CUSUM | SHA-256 + z-score + Jaccard + new-domain; KL/CUSUM stretch | Catches silent logic changes; cheap | Proposed |
| D-16 | 1 | Standards mapping | LLM Top 10 only; Agentic Top 10; MCP Top 10 | Agentic 2026 (ASI01–04) + MCP Top 10; LLM Top 10 supplementary | Matches 2026 industry practice | Proposed |
| D-17 | 4 | Per-call authorisation | Policy decision only; signed per-call capability tokens; full macaroon-style delegation | **Per-call capability token** minted by M3 after allow/approve: binds task id, `server.tool`, M1 schema fingerprint, SHA-256 of canonical arguments, taint ceiling, nonce, expiry (≤30 s), single use; HMAC-SHA256 signed; verified by the forwarder immediately before dispatch; logged by M5. Server-side verification and attenuation = stretch | Binds the decision to the exact call that is executed (no time-of-check/time-of-use gap, no replay, no argument swap); gives cryptographic audit evidence; lets the decision point and the enforcement point be separated when scaled | Proposed |
| D-18 | 0–6 | Security framing & server sandboxing | Gateway only; zero-trust framing; sandbox every server | **Zero-trust framing** (never trust tools, servers or data; verify every call). Sandboxing untrusted MCP servers in Docker (no network, read-only mounts) = **stretch goal**; the testbed shell server is always sandboxed | Matches industry vocabulary and describes the design accurately; full server sandboxing is mostly operations work, not research | Proposed |

---

## Change history

| Date | ID | Change | Reason |
|---|---|---|---|
| 2026-12-06 | D-05 | 60/40 random split → template-disjoint + family-held-out | Prevent paraphrase leakage into M4 test set |
| 2026-12-06 | D-06 | Granularity fixed to value-level; session-level kept as ablation | Avoid utility collapse; make boundary explicit |
| 2026-12-06 | D-03, D-11 | Pareto-frontier positioning; MCPSecBench added | Stronger thesis claim; MCP-specific evaluation |
| 2026-12-06 | D-12–D-16 | Added OPA/Rego, async pipeline, OTel, drift tests, OWASP Agentic mapping | Revision 2 upgrade |
| 2026-12-26 | D-17, D-18 | **Revision 3**: per-call capability tokens in M3; zero-trust framing; server sandboxing as stretch | Aligns with the zero-trust proxy design; closes the check-then-execute gap; clear technical difference from Progent |
| 2026-12-26 | D-03, D-11 | Novelty restated around M1 + M2 + tokens; Progent-style policy-only baseline added | Literature review (Progent v3 supports MCP) |
| | | | |
