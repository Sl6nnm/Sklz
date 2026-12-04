# Sklz — Free-Tier Cross-Model AI Skill Pack

Portable, deterministic agent skills built on the [agentskills.io](https://agentskills.io) standard and optimized for **single-shot execution on free endpoints** (such as OpenRouter `:free` models and CLI harnesses).

## Structure
- `research/cross-model-skill-matrix.md` — Free-tier model roles, constraints, and anti-patterns
- `skills/git-release-assistant/` — Deterministic git audit, semver bump, and changelog skill
- `adapters/openrouter/run_skill.py` — Zero-dependency single-shot OpenRouter `:free` runner
