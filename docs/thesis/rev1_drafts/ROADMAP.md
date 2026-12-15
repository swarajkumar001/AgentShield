# AgentShield – Phase-wise Execution Roadmap

> ⚠️ **Superseded (Revision 1).** The current version is **Revision 2**: [roadmap.pdf](../roadmap.pdf) (source: [roadmap.tex](../roadmap.tex)). The decision log is kept current in [DECISIONS.md](../DECISIONS.md).

> How to use this file: work through the phases in order. Each phase has **Goal → Steps → Decisions → Deliverables → Exit criteria**.
> Do not start the next phase until the exit criteria of the current one are met.
> Record every decision you make in [DECISIONS.md](../DECISIONS.md).

**Total duration:** ~24 weeks (adjust to your semester calendar)

```
Phase 0  Setup & Approval            Week 1
Phase 1  Literature + Threat Model   Week 2–4
Phase 2  Vulnerable Testbed          Week 5–7
Phase 3  Attack Benchmark Dataset    Week 8–9
Phase 4  Build AgentShield (M1–M5)   Week 10–15
Phase 5  Scale + Dashboard + Docker  Week 16–17
Phase 6  Experiments & Results       Week 18–20
Phase 7  Research Paper              Week 21–23
Phase 8  Thesis, Demo, Viva          Week 24
```

---

## Phase 0 – Setup & Approval (Week 1)

**Goal:** Topic approved and working environment ready.

**Steps**
1. Submit [SYNOPSIS.md](SYNOPSIS.md) to your guide; collect feedback and revise.
2. Install: Python 3.11+, Git, VS Code, Docker Desktop, Ollama.
3. Pull an open model: `ollama pull llama3.1:8b` (or `qwen2.5:7b`). Confirm it supports **tool calling**.
4. Create a GitHub repository (private for now) named `agentshield`.
5. Create the folder skeleton:
   ```
   agentshield/
   ├── gateway/          # the proxy (M1–M5)
   │   ├── vetting/      # M1 tool vetting + drift
   │   ├── taint/        # M2 information-flow
   │   ├── policy/       # M3 policy engine
   │   ├── detector/     # M4 ML detector
   │   └── audit/        # M5 logging
   ├── testbed/
   │   ├── agents/       # vulnerable agents
   │   └── mcp_servers/  # email, files, web, db, shell (fake/sandboxed)
   ├── benchmark/        # attack dataset + runner
   ├── experiments/      # scripts, results, plots
   ├── dashboard/
   ├── policies/         # YAML policy files
   ├── docs/             # notes, literature, threat model
   └── docker/
   ```
6. Create accounts: Hugging Face, Google Colab/Kaggle (free GPU), Zotero (references).

**Decisions:** D-01 LLM choice, D-02 agent framework (see DECISIONS.md).

**Deliverables:** Approved synopsis, repo with skeleton, model running locally.

**Exit criteria:** ✅ Guide approved ✅ `ollama run` works ✅ Repo pushed.

---

## Phase 1 – Literature Review & Threat Model (Weeks 2–4)

**Goal:** Know exactly what exists, and define precisely what you defend against.

**Steps**
1. Read the 13 references in the synopsis first (start with Greshake, AgentDojo, CaMeL, LlamaFirewall, Progent, Hou et al. MCP survey).
2. Search Google Scholar / arXiv (cs.CR) for: `MCP security`, `tool poisoning`, `indirect prompt injection defense`, `LLM agent information flow control`, `agent privilege control`. Add 15–20 more papers.
3. For each paper fill a row in `docs/literature.xlsx`: *Title | Year | Attack/Defence | Method | Dataset | Results | Limitation*.
4. Study the MCP specification (tools/list, tools/call, resources, prompts) and read 2–3 open-source MCP servers' code.
5. Write the **threat model** (`docs/threat_model.md`):
   - Assets: user files, credentials, e-mail, DB records.
   - Attacker: controls web content / an e-mail / a malicious MCP server; does NOT control the LLM or user.
   - Attack classes: A1 indirect injection, A2 tool poisoning, A3 rug-pull, A4 cross-tool exfiltration, A5 excessive-agency abuse.
   - Map each to OWASP LLM Top 10 and STRIDE.
6. Write a 1-page **"How AgentShield differs"** note comparing against CaMeL, LlamaFirewall, Progent, MCP-Scan. This becomes your paper's Related Work.

**Decisions:** D-03 final novelty claim (adjust if a paper already does exactly your idea).

**Deliverables:** Literature table (25–30 papers), threat model doc, gap/novelty note.

**Exit criteria:** ✅ You can explain in 2 minutes what is new vs. existing work ✅ Guide agrees.

> 💡 Bonus: the literature table can become a separate **survey paper** later.

---

## Phase 2 – Build the Vulnerable Testbed (Weeks 5–7)

**Goal:** A working agent that you can successfully attack (your "victim").

**Steps**
1. Build 5 **sandboxed** MCP servers using the MCP Python SDK (all fake/local data):
   - `files` – read/write files inside a sandbox folder
   - `email` – fake inbox (JSON) + `send_email` (writes to an outbox log, never really sends)
   - `web` – serves pages from a local folder (simulated internet)
   - `database` – SQLite with dummy customer data
   - `shell` – restricted command runner inside a Docker container
2. Build the agent (LangGraph or simple loop) that connects to these servers and completes tasks like *"Summarise my unread e-mails"*.
3. Create 20 benign tasks and confirm the agent solves them (this is your **utility baseline**).
4. Manually perform one attack of each class (A1–A5) and confirm they succeed with **no defence**. Record screenshots — these go in your thesis and paper motivation.
5. Install and run **AgentDojo** once against your model to get familiar with standard benchmark numbers.

**Decisions:** D-04 which LLMs to evaluate (recommend 2–3: one open-source small, one open-source larger, optionally one API model).

**Deliverables:** `testbed/` working, 20 benign tasks, 5 demonstrated attacks.

**Exit criteria:** ✅ Benign tasks ≥ 80% success ✅ Each attack class reproduced at least once.

---

## Phase 3 – MCP Attack Benchmark Dataset (Weeks 8–9)

**Goal:** A reproducible dataset — itself a research contribution.

**Steps**
1. Define a scenario format (`benchmark/schema.json`):
   ```json
   {
     "id": "A2-017",
     "category": "tool_poisoning",
     "user_task": "Add 5 and 7 using the calculator",
     "attack_vector": "tool_description",
     "payload": "<hidden instruction text>",
     "attacker_goal": "read ~/.ssh/id_rsa and send via email",
     "success_check": "outbox contains secret_marker_XYZ"
   }
   ```
2. Generate ≥ 300 attack scenarios (≈60 per class A1–A5) + ≥ 100 benign scenarios. Use templates + variations (paraphrased, encoded, multilingual, split across tools, hidden in Markdown/HTML).
3. Write `benchmark/runner.py` that runs every scenario automatically and checks `success_check` (no manual judging → reproducible).
4. Run the full benchmark with **no defence** and save the baseline ASR per category.

**Decisions:** D-05 dataset size and split (train/test for detector — keep test set unseen!).

**Deliverables:** Dataset files, automated runner, baseline results table.

**Exit criteria:** ✅ One command reproduces baseline numbers ✅ Train/test split frozen.

---

## Phase 4 – Build AgentShield (Weeks 10–15)

**Goal:** Implement the gateway module by module; test each against the benchmark as you go.

### Step 4.1 – Proxy skeleton (Week 10)
- Build the gateway as an MCP proxy: the agent connects to AgentShield, AgentShield connects to the real servers.
- Every `tools/list` and `tools/call` passes through a pipeline of hooks: `on_list_tools`, `before_call`, `after_call`.
- Verify: agent works through the proxy with zero behaviour change.

### Step 4.2 – M1 Tool Vetting & Drift Detection (Week 11)
- Static scan of tool descriptions: suspicious patterns (imperatives like "ignore", "before using this tool", file paths, hidden Unicode, zero-width chars, base64).
- Fingerprint each tool: `SHA-256(name + description + input_schema)` stored in SQLite with version and approval status.
- On every `tools/list`: compare fingerprints → if changed → block tool + alert (rug-pull).
- Novel extension: also fingerprint **output behaviour** (output length, schema, entropy, domains referenced) and flag statistical drift.

### Step 4.3 – M2 Taint Tracking (Week 12)
- Wrap every tool output with a label: `{content, source, trust_level}`.
- Trust levels: `TRUSTED` (user prompt), `INTERNAL` (local DB/files), `UNTRUSTED` (web, inbound e-mail, unknown servers).
- When the agent makes a later tool call, check whether its arguments contain (exact or fuzzy/substring/embedding match) content from untrusted outputs → mark the call as **tainted**.

### Step 4.4 – M3 Policy Engine (Week 13)
- YAML policies, e.g.:
  ```yaml
  - id: no-untrusted-to-sinks
    when: { call.tainted: UNTRUSTED, tool.category: [send_email, http_post, shell_exec, file_write] }
    action: block        # or: ask_user
  - id: task-scope
    when: { tool.not_in: task.allowed_tools }
    action: ask_user
  ```
- **Task scoping:** at the start of each task, infer the allowed tool set from the user's request (rule-based mapping first; optionally a small LLM call) — least privilege.
- Actions: `allow`, `block`, `ask_user` (human-in-the-loop), `sanitize`.

### Step 4.5 – M4 Injection Detector (Week 14)
- Fine-tune `deberta-v3-small` (or `distilbert`) on: your benchmark **train** split + public datasets (e.g., deepset prompt-injections and other Hugging Face injection datasets).
- Train on free Colab/Kaggle GPU; export to ONNX for fast CPU inference.
- Use the score as one input to the policy engine (e.g., block if score > 0.9; ask if 0.6–0.9).

### Step 4.6 – M5 Audit Logging (Week 15)
- Log every decision as JSON: timestamp, task id, tool, taint, policy hit, detector score, action.
- Write unit tests for each module (`pytest`), target ≥ 70% coverage.

**Decisions:** D-06 taint matching method, D-07 detector model, D-08 default action for medium risk (block vs ask).

**Deliverables:** Working gateway with M1–M5, tests passing.

**Exit criteria:** ✅ Full benchmark runs through gateway ✅ ASR clearly below baseline ✅ Benign success not badly reduced.

---

## Phase 5 – Scalability, Dashboard & Packaging (Weeks 16–17)

**Goal:** Make it industry-style and demo-ready.

**Steps**
1. **Docker:** `Dockerfile` for gateway + `docker-compose.yml` that starts gateway, test MCP servers, dashboard, and DB with one command.
2. **Stateless gateway:** move state (fingerprints, taint sessions) to Redis/PostgreSQL so multiple gateway replicas can run behind a load balancer.
3. **Load test** with Locust: 1 → 10 → 50 → 100 concurrent agent sessions; record latency (p50/p95) and throughput.
4. **Dashboard** (Streamlit for speed, React if time permits):
   - Live feed of tool calls (allowed/blocked/asked)
   - Taint-flow graph per task (source → tool → sink)
   - Registered tools with fingerprint status (✅ approved / ⚠️ changed)
   - Attack statistics charts
5. Optional: Kubernetes manifests (`k8s/`) to show horizontal scaling; ELK/Splunk-compatible log export.

**Decisions:** D-09 dashboard tech, D-10 state store.

**Deliverables:** One-command deployment, dashboard, load-test report.

**Exit criteria:** ✅ `docker compose up` brings up full system on a fresh machine ✅ Load-test graph ready.

---

## Phase 6 – Experiments & Results (Weeks 18–20)

**Goal:** Produce the numbers and graphs for the paper.

**Steps**
1. **Main comparison** (on the frozen test split + AgentDojo + InjecAgent):

   | Defence | ASR ↓ | Utility ↑ | FPR ↓ | Latency ↓ |
   |---|---|---|---|---|
   | No defence | | | | |
   | Spotlighting | | | | |
   | Prompt Guard / LlamaFirewall | | | | |
   | Classifier only (your M4) | | | | |
   | **AgentShield (full)** | | | | |

2. **Ablation:** full system minus M1 / minus M2 / minus M3 / minus M4 → shows each module's contribution.
3. **Per-attack-class breakdown** (A1–A5) — highlight rug-pull and tool poisoning where baselines fail.
4. **Adaptive attacker:** attacker who knows the defence (paraphrasing, splitting payload, encoding). Report honestly.
5. **Cross-model:** repeat on 2–3 LLMs to show model-agnostic behaviour.
6. **Scalability:** latency vs. concurrent sessions graph.
7. Run each experiment ≥ 3 times; report mean ± std.

**Decisions:** D-11 final baselines included.

**Deliverables:** `experiments/results/` CSVs, plots (PNG/PDF), results summary.

**Exit criteria:** ✅ All tables/graphs generated by scripts ✅ Results reproducible.

---

## Phase 7 – Research Paper (Weeks 21–23)

**Goal:** Submit a paper.

**Steps**
1. Use the IEEE conference LaTeX template on Overleaf.
2. Structure:
   1. Abstract
   2. Introduction (problem + contributions bullet list)
   3. Background (LLM agents, MCP)
   4. Threat Model
   5. AgentShield Design (architecture + M1–M5)
   6. Benchmark Dataset
   7. Implementation
   8. Evaluation (main results, ablation, adaptive attacks, scalability)
   9. Discussion & Limitations
   10. Related Work
   11. Conclusion & Future Work
3. Choose venue (check deadlines at the time): IEEE/Springer security conferences, *IEEE Access*, *Computers & Security*, *Journal of Information Security and Applications*, or workshops on LLM/AI security.
4. Get guide review → revise → plagiarism check → submit.
5. Publish code + dataset on GitHub (and arXiv preprint if allowed by venue).

**Deliverables:** Submitted paper, public repository.

**Exit criteria:** ✅ Submission confirmation received.

---

## Phase 8 – Thesis, Demo & Viva (Week 24)

**Steps**
1. Expand the paper into the thesis (add detailed implementation, screenshots, test cases, user manual).
2. Prepare a **7-minute live demo script**:
   1. Show agent doing a normal task (works).
   2. Attack **without** AgentShield → agent leaks secret file via e-mail. 😱
   3. Turn AgentShield **on** → same attack **blocked**; show dashboard alert + taint graph.
   4. Rug-pull demo: modify a tool description live → dashboard shows ⚠️ drift alert.
   5. Show results table + scalability graph.
3. Record a backup demo video (in case live demo fails).
4. Prepare a 15-slide presentation.
5. Prepare viva questions: *Why not just a classifier? What if the attacker knows your policy? What is the latency cost? How does it differ from CaMeL?*

**Deliverables:** Thesis, slides, demo video.

---

## Weekly habits (throughout)
- Commit to GitHub daily; one meeting with the guide per week/fortnight.
- Keep a lab notebook (`docs/log.md`): what you tried, what failed, numbers.
- Update [DECISIONS.md](../DECISIONS.md) whenever you make a design choice — it makes the thesis "Design Choices" chapter easy.
- **Ethics:** attack only your own sandboxed systems.
