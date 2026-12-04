---
name: app-scaffolder
description: Scaffold a zero-dependency Python CLI tool or single-file HTML/CSS/JS web app with built-in tests and .agents/skills wiring. Use when starting a new script, prototype, or micro-app.
compatibility: Requires Python 3.10+.
---

# App Scaffolder

Generate a clean, deterministic project skeleton locally before writing feature code so free-tier models focus only on core logic rather than boilerplate.

## Workflow
1. Run `python3 skills/app-scaffolder/scripts/scaffold.py --name <project-name> --type <python-cli|web-app> --out <parent-dir>`.
2. Inspect the generated file tree and test entrypoints returned in JSON.
3. Implement only the user's specific business logic inside the scaffolded `main.py` or `index.html` and run the included test/verification step.
