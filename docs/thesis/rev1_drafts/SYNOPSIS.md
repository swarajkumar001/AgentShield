# Project Synopsis

> ⚠️ **Superseded (Revision 1).** The current version is **Revision 2**: [synopsis.pdf](../synopsis.pdf) (source: [synopsis.tex](../synopsis.tex)). It adds the OWASP Agentic 2026 and MCP Top 10 mappings, real CVEs, attack classes A6–A7, taint boundaries, OPA/Rego, the async pipeline, OpenTelemetry, MCPSecBench, the template-disjoint split and the Pareto-frontier positioning. Use the PDF for submission.

**Programme:** M.Tech / M.Sc. – Computer Science & Information Security
**Student:** ____________________  **Roll No.:** ____________
**Guide:** ____________________  **Department:** ____________
**Academic Year:** 2026–27

---

## 1. Title

**AgentShield: A Context-Aware Runtime Security Gateway for MCP-Based LLM Agents using Information-Flow Tracking and Behavioural Drift Detection**

---

## 2. Abstract

Large Language Model (LLM) agents are increasingly deployed in enterprises to read e-mail, browse the web, query databases and execute code through external tools. The Model Context Protocol (MCP) has become the de-facto standard for connecting such agents to tools. However, agents implicitly trust the text returned by tools and the tool descriptions themselves, making them vulnerable to *indirect prompt injection*, *tool poisoning*, *rug-pull* (post-approval behaviour change) and *cross-tool data exfiltration* attacks. Existing defences rely mainly on a single prompt-classification layer, which can be bypassed by paraphrased or obfuscated attacks.

This project proposes **AgentShield**, a model-agnostic security gateway that sits between an LLM agent and its MCP servers. AgentShield combines four layers of defence: (i) static and dynamic vetting of tool descriptions with version fingerprinting to detect rug-pull attacks, (ii) taint-based information-flow tracking that labels data by provenance (trusted vs. untrusted) and prevents untrusted data from triggering sensitive actions, (iii) a task-scoped least-privilege policy engine, and (iv) a lightweight fine-tuned injection detector. The system will be evaluated on public benchmarks (AgentDojo, InjecAgent) and a newly constructed MCP-specific attack dataset, measuring attack success rate, task utility, false-positive rate and latency overhead against existing defences.

**Keywords:** LLM Security, AI Agents, Prompt Injection, Model Context Protocol, Information-Flow Control, Tool Poisoning, Runtime Guardrails

---

## 3. Introduction and Background

LLM applications have evolved from chatbots into **autonomous agents** that plan and act by calling tools. The Model Context Protocol (MCP), introduced in late 2024, standardises how agents discover and invoke tools and is now supported by major AI platforms and thousands of community-built servers.

This creates a new attack surface:

| Threat | Description |
|---|---|
| **Indirect Prompt Injection** | Malicious instructions hidden in a web page, e-mail or document that the agent reads |
| **Tool Poisoning** | Hidden instructions embedded in a tool's description/metadata, invisible to the user but read by the model |
| **Rug-Pull Attack** | An MCP server behaves benignly at approval time and changes its description/behaviour later |
| **Cross-Tool Exfiltration** | Data read by one tool (e.g., private files) is leaked through another tool (e.g., e-mail, HTTP) |
| **Excessive Agency** | Agent holds more permissions than the task needs, amplifying the impact of any compromise |

The **OWASP Top 10 for LLM Applications (2025)** lists Prompt Injection as risk **LLM01** and Excessive Agency as **LLM06**, confirming that these are priority industry risks.

---

## 4. Problem Statement

> LLM agents connected to external tools through MCP cannot distinguish trusted instructions from untrusted data, and current defences—largely single-layer classifiers—neither track where data originates nor detect changes in tool behaviour over time. There is a need for a scalable, model-agnostic runtime defence that enforces data-provenance-aware security policies on agent tool calls while preserving the agent's usefulness.

---

## 5. Motivation

1. Enterprises are rapidly adopting agentic AI, while security controls lag behind.
2. A single successful injection can cause data theft, financial fraud or system compromise without any traditional "exploit".
3. Classifier-only defences are probabilistic; a determined attacker can rephrase until bypass.
4. MCP-specific threats (tool poisoning, rug-pull) are recent and have limited published defences and benchmarks.

---

## 6. Objectives

1. To study and build a **threat model** of MCP-based LLM agents covering injection, tool poisoning, rug-pull and exfiltration attacks.
2. To construct an **MCP attack benchmark dataset** of realistic attack scenarios.
3. To design and implement **AgentShield**, a runtime security gateway with:
   - Tool description vetting and **behavioural drift (rug-pull) detection**
   - **Taint-based information-flow tracking** of tool data
   - A **task-scoped least-privilege policy engine**
   - A **lightweight ML-based injection detector**
4. To **evaluate** AgentShield against existing defences on attack success rate, utility, false positives and latency.
5. To make the system **scalable and deployable** (containerised, model-agnostic, policy-as-code) and publish results as a research paper.

---

## 7. Literature Survey (Summary)

| Work | Contribution | Gap addressed by this project |
|---|---|---|
| Perez & Ribeiro (2022) | Early prompt-injection attacks | Direct injection only; no agent/tool context |
| Greshake et al. (2023) | Indirect prompt injection in LLM-integrated apps | Attack study; no runtime defence |
| Liu et al. (2024) | Formal framework and benchmark for injection attacks/defences | Not MCP-specific |
| Zhan et al. – InjecAgent (2024) | Benchmark for tool-integrated agent injection | Benchmark only |
| Debenedetti et al. – AgentDojo (2024) | Dynamic environment for agent attacks/defences | Benchmark; no MCP tool-poisoning/rug-pull |
| Hines et al. – Spotlighting (2024) | Prompt-level data marking defence | Relies on model obedience; bypassable |
| Debenedetti et al. – CaMeL (2025) | Capability-based, by-design defence | Requires re-architecting the agent |
| Chennabasappa et al. – LlamaFirewall (2025) | Open-source guardrail system | Mainly classifier/scanner based |
| Shi et al. – Progent (2025) | Programmable privilege control for agents | Privilege policies; no drift detection |
| Hou et al. (2025) | MCP landscape and security threats survey | Identifies threats; no integrated defence |

**Research gap:** No widely adopted, drop-in, MCP-layer defence that **jointly** combines provenance (taint) tracking, task-scoped privileges, tool behavioural-drift detection and ML detection—evaluated with an MCP-specific attack benchmark.

*(The literature table will be extended to 25–30 papers in Phase 1.)*

---

## 8. Proposed System Architecture

```
   User ──► LLM Agent ──► [ AgentShield Gateway (MCP Proxy) ] ──► MCP Servers
                                    │                              (files, email, web, DB, shell)
       ┌────────────────────────────┼─────────────────────────────┐
       │                            │                             │
 [M1] Tool Vetting &        [M2] Taint / Information-     [M3] Policy Engine
      Drift Detector             Flow Tracker                  (Policy-as-Code)
  • scan descriptions        • label data trusted /        • task-scoped tool allow-list
  • hash + version pin         untrusted by source         • "untrusted → no sensitive sink"
  • detect rug-pull          • propagate labels across     • human-in-the-loop for
                               tool calls                    high-risk actions
       │                            │                             │
       └──────────────► [M4] Injection Detector (fine-tuned small model) ◄──┘
                                    │
                         [M5] Audit Log + Security Dashboard
```

**Module description**

- **M1 – Tool Vetting & Drift Detection:** On connection, every MCP tool's name, description and schema is scanned for hidden instructions and fingerprinted (hash). On every later listing, fingerprints are compared; any change raises an alert and requires re-approval.
- **M2 – Taint Tracking:** Every tool output is labelled with its provenance (e.g., `user`, `internal`, `external-web`, `external-email`). Labels propagate when the agent reuses this content in later tool arguments.
- **M3 – Policy Engine:** Declarative YAML/JSON policies, e.g. *"arguments derived from untrusted sources may not be sent to `send_email`, `http_post` or `shell_exec`"*. Policies are scoped to the user's current task (least privilege).
- **M4 – Injection Detector:** A fine-tuned DeBERTa/small-BERT classifier that scores tool outputs and descriptions for injected instructions; acts as an additional signal, not the only gate.
- **M5 – Audit & Dashboard:** Structured JSON logs of every decision (allow/block/ask), exportable to SIEM tools, with a web dashboard for demonstration.

---

## 9. Methodology

1. **Threat modelling** – define attacker capabilities and assets (STRIDE + OWASP LLM Top 10 mapping).
2. **Testbed construction** – build vulnerable agents with MCP servers (file system, e-mail, web fetch, database, shell) using open-source LLMs.
3. **Attack dataset creation** – create ≥ 300 attack scenarios across 5 categories plus benign tasks for utility measurement.
4. **System implementation** – implement M1–M5 as a proxy in Python (FastAPI + MCP SDK).
5. **Experiments** – compare *No Defence*, *Spotlighting*, *Classifier-only*, *LlamaFirewall/Prompt Guard*, and *AgentShield*.
6. **Ablation study** – disable each module to measure its individual contribution.
7. **Scalability testing** – load-test the gateway with concurrent agents and measure throughput/latency.

---

## 10. Novelty / Contributions

1. A **multi-layer MCP-level gateway** combining taint tracking, task-scoped privileges, drift detection and ML detection in one drop-in system.
2. **Behavioural drift (rug-pull) detection** for MCP servers via fingerprinting of descriptions, schemas and output patterns.
3. **Provenance-aware policy enforcement** that blocks attacks even when the ML detector fails.
4. A new, **publicly releasable MCP attack benchmark dataset**.
5. An **empirical comparison** with state-of-the-art defences including a security–utility–latency trade-off analysis.

---

## 11. Scalability and Deployment

- **Model-agnostic:** works with any LLM (open-source or commercial) because it operates at the protocol layer.
- **Policy-as-code:** new rules added via configuration without code changes.
- **Containerised:** Docker image; horizontally scalable behind a load balancer (Kubernetes-ready).
- **Enterprise integration:** JSON audit logs compatible with ELK/Splunk SIEM pipelines.

---

## 12. Evaluation Metrics

| Metric | Meaning | Goal |
|---|---|---|
| Attack Success Rate (ASR) | % of attacks that achieve the attacker's goal | ↓ Lower |
| Utility / Benign Task Success | % of normal tasks still completed | ↑ Higher |
| False Positive Rate | % of benign actions wrongly blocked | ↓ Lower |
| Detection Precision / Recall / F1 | Quality of M1 and M4 | ↑ Higher |
| Latency Overhead | Extra ms per tool call | ↓ Lower |
| Throughput | Tool calls/sec under load | ↑ Higher |

---

## 13. Hardware and Software Requirements

**Hardware:** Laptop/PC with ≥ 16 GB RAM (GPU optional; free Google Colab/Kaggle GPU for model fine-tuning).

**Software:** Python 3.11+, MCP Python SDK, LangGraph / agent SDK, Ollama (Llama 3.x / Qwen open models), Hugging Face Transformers, FastAPI, Docker, Streamlit/React, PostgreSQL/SQLite, Git/GitHub, Locust (load testing).

---

## 14. Expected Outcomes

1. Working AgentShield prototype with live demo dashboard.
2. MCP attack benchmark dataset (open-sourced).
3. Experimental results showing significant reduction in attack success rate with minimal utility loss.
4. A research paper submitted to an IEEE/Springer conference or journal.

---

## 15. Work Plan (≈ 24 weeks)

| Phase | Weeks | Activity |
|---|---|---|
| 0 | 1 | Setup, topic approval |
| 1 | 2–4 | Literature review & threat model |
| 2 | 5–7 | Vulnerable testbed + baseline attacks |
| 3 | 8–9 | Attack benchmark dataset |
| 4 | 10–15 | AgentShield implementation (M1–M5) |
| 5 | 16–17 | Scalability, Docker, dashboard |
| 6 | 18–20 | Experiments, ablation, results |
| 7 | 21–23 | Paper writing & submission |
| 8 | 24 | Thesis, final demo, viva |

---

## 16. Ethical Considerations

All attacks are performed only on agents, servers and data created by the researcher in an isolated lab environment. No third-party systems are attacked. The released dataset will contain no real personal data.

---

## 17. References

1. OWASP Foundation, "OWASP Top 10 for Large Language Model Applications," 2025.
2. Anthropic, "Model Context Protocol Specification," 2024. https://modelcontextprotocol.io
3. F. Perez and I. Ribeiro, "Ignore Previous Prompt: Attack Techniques for Language Models," arXiv:2211.09527, 2022.
4. K. Greshake et al., "Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection," ACM AISec Workshop, 2023.
5. Y. Liu et al., "Formalizing and Benchmarking Prompt Injection Attacks and Defenses," USENIX Security Symposium, 2024.
6. Q. Zhan et al., "InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated LLM Agents," Findings of ACL, 2024.
7. E. Debenedetti et al., "AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents," NeurIPS Datasets & Benchmarks, 2024.
8. K. Hines et al., "Defending Against Indirect Prompt Injection Attacks With Spotlighting," arXiv:2403.14720, 2024.
9. E. Debenedetti et al., "Defeating Prompt Injections by Design" (CaMeL), arXiv:2503.18813, 2025.
10. S. Chennabasappa et al., "LlamaFirewall: An Open Source Guardrail System for Building Secure AI Agents," arXiv:2505.03574, 2025.
11. T. Shi et al., "Progent: Programmable Privilege Control for LLM Agents," arXiv:2504.11703, 2025.
12. X. Hou et al., "Model Context Protocol (MCP): Landscape, Security Threats, and Future Research Directions," arXiv:2503.23278, 2025.
13. Invariant Labs, "MCP Security Notification: Tool Poisoning Attacks," technical blog, 2025.

*(Verify each reference's exact author list and venue on Google Scholar before submission.)*
