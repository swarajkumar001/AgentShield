# AgentShield

A zero-trust runtime security gateway ("security guard") for MCP-based LLM agents. It combines cryptographic tool-schema pinning, information-flow (taint) tracking, OPA policies with per-call capability tokens, and a selective prompt-injection detector.

## Documents (`docs/thesis/`)
- [handbook.pdf](docs/thesis/handbook.pdf): beginner guide + progress log (start here)
- [synopsis.pdf](docs/thesis/synopsis.pdf): formal project proposal (Revision 3)
- [roadmap.pdf](docs/thesis/roadmap.pdf): phased plan + decision log (Revision 3)
- [DECISIONS.md](docs/thesis/DECISIONS.md): decision log
- [docs/architecture.md](docs/architecture.md): flow diagrams
- [docs/log.md](docs/log.md): lab notebook

## Status
- Phase 0 (setup): done except loading the local model (needs free RAM)
- Build Step 1: four sandboxed testbed MCP servers + 14 tests ([testbed/mcp_servers](testbed/mcp_servers))
- Revision 3 (26 Dec 2026): zero-trust framing, per-call capability tokens, Progent-style baseline
- Next: Build Step 2, the malicious shadow server

## Quick start (Windows, Python 3.11)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install "mcp>=2.3,<3" pytest pytest-asyncio
python -m testbed.seed_data
python -m pytest -v
```
