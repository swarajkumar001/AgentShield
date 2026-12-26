# AgentShield: Flow Diagrams

GitHub renders these Mermaid diagrams as pictures. The same diagrams, explained, are in [`docs/thesis/handbook.pdf`](thesis/handbook.pdf) (chapter "Project Flow Diagrams").

## Diagram 1: The big picture (system architecture)

Every tool call from the agent passes through AgentShield before it reaches a tool server.
The agent and the tool servers never talk directly.

AgentShield follows **zero trust** (NIST SP 800-207): no tool, server or tool output is trusted by default, and every call is verified. Every allowed call carries a signed, single-use **capability token** (Revision 3, D-17).

```mermaid
flowchart LR
    U([User]) -->|task| A[AI Agent<br/>LLM via Ollama]
    A -->|tool call| G

    subgraph G[AgentShield Gateway]
        direction TB
        S1[Stage 1: fast, rule-based, under 5 ms<br/>M1 Schema pinning -> M2 Taint -> M3 Policy]
        S2[Stage 2: only if unsure<br/>M4 ML Detector]
        TOK[M3 mints capability token<br/>Forwarder verifies it]
        S1 -->|uncertain| S2
        S1 -->|allow| TOK
        S2 -->|allow| TOK
    end

    G -->|allowed call| T1[files server]
    G -->|allowed call| T2[email server]
    G -->|allowed call| T3[web server]
    G -->|allowed call| T4[database server]
    G -->|allowed call| T5[shell server]
    X[malicious shadow server] -.->|fake tools| G

    T1 & T2 & T3 & T4 & T5 -->|result| G
    G -->|result + taint labels| A

    G -.->|every decision| L[(M5 Logs + Traces<br/>JSON + OpenTelemetry -> Jaeger)]
    P[(OPA rulebook<br/>Rego policies)] <-->|ask: allow / deny / ask?| S1
```

## Diagram 2: The journey of ONE tool call (decision flow)

This is the gateway's main loop and the order in which we will code it.

```mermaid
flowchart TD
    START([Agent wants to call a tool]) --> M1

    M1{M1 Vetting<br/>Is this tool known and unchanged?<br/>fingerprint, look-alike, drift}
    M1 -->|changed or fake| BLOCK
    M1 -->|new tool| ASK
    M1 -->|ok| M2

    M2{M2 Taint<br/>Do the arguments contain<br/>UNTRUSTED data?}
    M2 -->|untrusted data going to a dangerous sink| BLOCK
    M2 -->|clean or harmless sink| M3

    M3{M3 Policy - OPA<br/>Is this action allowed for this task?<br/>path, shell, domain guards}
    M3 -->|deny| BLOCK
    M3 -->|ask| ASK
    M3 -->|allow, confident| FWD
    M3 -->|allow, but unsure| M4

    M4{M4 ML Detector<br/>injection score}
    M4 -->|score above 0.9| BLOCK
    M4 -->|0.6 to 0.9| ASK
    M4 -->|below 0.6| FWD

    ASK[[Ask the human]] -->|approve| FWD
    ASK -->|reject| BLOCK

    FWD[M3 mints a capability token<br/>task, server.tool, schema pin, args hash,<br/>taint ceiling, nonce, expiry 30 s, HMAC-SHA256] --> VER
    VER{Forwarder verifies the token<br/>signature, expiry, unused nonce,<br/>args hash and schema still match?}
    VER -->|mismatch: swap, replay, expired| BLOCK
    VER -->|valid| SEND[Send the call to the real tool]
    SEND --> RES[Tool returns result]
    RES --> LABEL[M2 labels the result<br/>TRUSTED / INTERNAL / UNTRUSTED]
    LABEL --> BACK([Result goes back to agent])

    BLOCK([Blocked: agent gets an error message])

    BLOCK -.-> LOG[(M5 log)]
    FWD -.-> LOG
    ASK -.-> LOG
```

## Diagram 3: Build order (what we code, step by step)

The design is fixed, so we build from the bottom up and test each piece before moving on.

```mermaid
flowchart TD
    B1[Step 1: Sandboxed MCP tool servers<br/>files, email, web, database, shell] --> B2
    B2[Step 2: Malicious shadow server<br/>for attacks A3 and A6] --> B3
    B3[Step 3: Agent loop with Ollama<br/>+ 20 normal tasks] --> B4
    B4[Step 4: Reproduce attacks A1 to A7<br/>with NO defence] --> B5
    B5[Step 5: Attack benchmark dataset] --> B6
    B6[Step 6: Gateway proxy skeleton<br/>pass-through, no checks] --> B7
    B7[Step 7: M5 logging first<br/>so we can see everything] --> B8
    B8[Step 8: M1 -> M2 -> M3 + capability tokens -> M4<br/>one module at a time, each with tests] --> B9
    B9[Step 9: Experiments + graphs] --> B10
    B10[Step 10: Paper + thesis]

    style B1 fill:#b7e1b0,stroke:#2e7d32
    style B2 fill:#ffd27f,stroke:#c77700
```

**Step 1 is done** (green): 4 sandboxed servers plus 14 tests. **Next: Step 2** (orange). The shell server will be added once Docker is used for sandboxing. Running untrusted MCP servers in their own Docker sandbox (no network, read-only mounts) is a stretch goal (D-18).
