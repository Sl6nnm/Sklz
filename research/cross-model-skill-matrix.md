# Free-Tier Cross-Model Skill Matrix (OpenRouter `:free` & CLI Harnesses)

## Design Reality for Free Endpoints
1. **Strict Request Budgets:** OpenRouter `:free` variants enforce **20 requests/minute** and **50 requests/day** (1,000/day with $10+ lifetime credits). Skills must finish in **1–2 model turns**, never multi-turn tool loops.
2. **Deterministic Local Heavy Lifting:** Parsing, diff analysis, and schema validation run in local Python/Bash scripts so the model only receives compact JSON.
3. **Prompt Logging / Privacy:** Sanitize sensitive identifiers or keys locally before sending text to free endpoints.

## Active Free Model Roles
| Role | Recommended `:free` Model / Router | Context | Best Use in `Sklz` |
| :--- | :--- | :--- | :--- |
| **Auto-Fallback Router** | `openrouter/free` | Up to 200K | Routes automatically to an available free model matching tool/JSON requirements |
| **Coding & Diff Triage** | `cohere/north-mini-code:free` / `recursive/flint-v1.1` | 256K–262K | Terminal coding, git diff summaries, and script generation |
| **Deep Reasoning** | `nvidia/nemotron-3-ultra-550b-a55b:free` / `baidu/ernie-5.5-flash-preview` | 1M | Multi-document synthesis and regulatory summaries |
| **Fast Structured JSON** | `google/gemma-4-26b-a4b-it:free` / `nvidia/nemotron-3.5-lightning:free` | 262K–1M | Low-latency function calling and JSON schema mapping |
