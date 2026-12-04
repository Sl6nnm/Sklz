---
name: git-release-assistant
description: Audit repository status, analyze commits and diffs since the last tag, recommend a semantic version bump, and generate a schema-validated changelog. Use when preparing a release, drafting release notes, or auditing git history before tagging.
compatibility: Requires git and Python 3.10+.
---

# Git Release Assistant

Audit a Git repository and generate a deterministic, schema-validated release summary and changelog without modifying repository state by default.

## Workflow
1. Run `python3 skills/git-release-assistant/scripts/changelog.py --repo .` (read-only).
2. Inspect the JSON output against `references/schema.json` (`current_version`, `suggested_version`, `bump_type`, `is_clean`, `commits`, `markdown_changelog`).
3. Present the recommended bump, categorized changes, any uncommitted-file warnings, and the copy-ready changelog.
4. Do **not** run `git commit`, `git tag`, or `git push` unless explicitly confirmed by the user.
