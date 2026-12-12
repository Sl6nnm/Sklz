#!/usr/bin/env python3
import argparse, json, os, re, subprocess, sys
from typing import Any

CONVENTIONAL_RE = re.compile(r"^(?P<type>[a-zA-Z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s*(?P<subject>.+)$")
SEMVER_RE = re.compile(r"^v?(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$")

def run_git(repo: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=False)

def parse_commit(sha: str, subject: str, body: str = "") -> dict[str, Any]:
    m = CONVENTIONAL_RE.match(subject.strip())
    brk = "BREAKING CHANGE:" in body or "BREAKING-CHANGE:" in body
    if m:
        return {"sha": sha[:7], "type": m.group("type").lower(), "scope": m.group("scope"), "breaking": bool(m.group("breaking")) or brk, "subject": m.group("subject").strip()}
    return {"sha": sha[:7], "type": "other", "scope": None, "breaking": brk, "subject": subject.strip()}

def compute_next_version(current: str, commits: list[dict[str, Any]]) -> tuple[str, str]:
    m = SEMVER_RE.match(current.strip())
    major, minor, patch = (int(m.group("major")), int(m.group("minor")), int(m.group("patch"))) if m else (0, 0, 0)
    if not commits:
        return f"v{major}.{minor}.{patch}", "none"
    if any(c["breaking"] for c in commits):
        return f"v{major + 1}.0.0", "major"
    if any(c["type"] == "feat" for c in commits):
        return f"v{major}.{minor + 1}.0", "minor"
    return f"v{major}.{minor}.{patch + 1}", "patch"

def render_markdown(version: str, commits: list[dict[str, Any]]) -> str:
    sections: dict[str, list[str]] = {"Breaking Changes": [], "Features": [], "Fixes": [], "Other Changes": []}
    for c in commits:
        scope = f"**{c['scope']}:** " if c["scope"] else ""
        line = f"- {scope}{c['subject']} (`{c['sha']}`)"
        if c["breaking"]: sections["Breaking Changes"].append(line)
        elif c["type"] == "feat": sections["Features"].append(line)
        elif c["type"] == "fix": sections["Fixes"].append(line)
        else: sections["Other Changes"].append(line)
    out = [f"## {version}", ""]
    for title, items in sections.items():
        if items:
            out.extend([f"### {title}", *items, ""])
    return "\n".join(out).strip() if len(out) > 2 else f"## {version}\n\n- No commits since last release."

def analyze_repo(repo: str) -> dict[str, Any]:
    branch = run_git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "unknown"
    is_clean = run_git(repo, "status", "--porcelain").stdout.strip() == ""
    tag_res = run_git(repo, "describe", "--tags", "--abbrev=0")
    current_version = tag_res.stdout.strip() if tag_res.returncode == 0 and tag_res.stdout.strip() else "v0.0.0"
    log_range = f"{current_version}..HEAD" if current_version != "v0.0.0" else "HEAD"
    log_res = run_git(repo, "log", log_range, "--format=%H%x1f%s%x1f%b%x1e")
    commits = []
    for rec in log_res.stdout.split("\x1e"):
        parts = rec.strip().split("\x1f")
        if len(parts) >= 2 and parts[0] and parts[1]:
            commits.append(parse_commit(parts[0], parts[1], parts[2] if len(parts) > 2 else ""))
    suggested_version, bump_type = compute_next_version(current_version, commits)
    return {"repository": os.path.basename(os.path.abspath(repo)), "branch": branch, "is_clean": is_clean, "current_version": current_version, "suggested_version": suggested_version, "bump_type": bump_type, "commit_count": len(commits), "commits": commits, "markdown_changelog": render_markdown(suggested_version, commits)}

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default=".")
    args = p.parse_args()
    if not os.path.isdir(os.path.join(args.repo, ".git")):
        print(json.dumps({"error": f"Not a git repository: {args.repo}"}), file=sys.stderr)
        return 1
    print(json.dumps(analyze_repo(args.repo), indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
