#!/usr/bin/env python3
"""Single-shot OpenRouter :free runner for Sklz deterministic skill outputs."""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODELS = [
    "openrouter/free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
]


def load_skill(skill_dir: Path) -> tuple[str, str]:
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", skill_md, count=1, flags=re.S).strip()
    schema_path = skill_dir / "references" / "schema.json"
    schema = schema_path.read_text(encoding="utf-8").strip() if schema_path.exists() else ""
    return body, schema


def run_script(script_path: Path, script_args: list[str]) -> str:
    res = subprocess.run(
        [sys.executable, str(script_path), *script_args],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Skill script failed ({res.returncode}): {res.stderr.strip()}")
    return res.stdout.strip()


def call_openrouter(
    api_key: str,
    models: list[str],
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 1200,
) -> tuple[str, str]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/Sl6nnm/Sklz",
        "X-Title": "Sklz Free-Tier Runner",
    }
    last_err = "No models attempted"
    for model in models:
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
            "max_tokens": max_tokens,
        }
        req = urllib.request.Request(
            OPENROUTER_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
            used_model = data.get("model", model)
            return used_model, content
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")[:200]
            last_err = f"{model} -> HTTP {e.code}: {err_body}"
        except Exception as e:
            last_err = f"{model} -> {e}"
    raise RuntimeError(f"All free models failed. Last error: {last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a Sklz skill via OpenRouter :free")
    parser.add_argument("--skill", required=True, help="Path to skill directory (e.g. skills/git-release-assistant)")
    parser.add_argument("--script", default="", help="Optional script relative to skill dir (e.g. scripts/changelog.py)")
    parser.add_argument("--task", required=True, help="User prompt/request for the skill")
    parser.add_argument("--model", default="", help="Primary OpenRouter model ID (defaults to openrouter/free fallback chain)")
    parser.add_argument("--dry-run", action="store_true", help="Print assembled prompt without calling OpenRouter")
    parser.add_argument("script_args", nargs=argparse.REMAINDER, help="Arguments passed after -- to the skill script")
    args = parser.parse_args()

    skill_dir = Path(args.skill).resolve()
    if not (skill_dir / "SKILL.md").exists():
        print(f"Error: SKILL.md not found in {skill_dir}", file=sys.stderr)
        return 1

    instructions, schema = load_skill(skill_dir)
    extra_args = [a for a in args.script_args if a != "--"]

    script_output = ""
    if args.script:
        script_path = skill_dir / args.script
        if not script_path.exists():
            print(f"Error: Script not found: {script_path}", file=sys.stderr)
            return 1
        script_output = run_script(script_path, extra_args)

    system_prompt = (
        f"{instructions}\n\n"
        "Constraints:\n"
        "- Execute in a single response using only the verified script output provided.\n"
        "- Never invent facts, commits, URLs, or metrics not present in the input."
    )
    if schema:
        system_prompt += f"\n\nReference JSON Schema:\n```json\n{schema}\n```"

    user_prompt = f"Task: {args.task}"
    if script_output:
        user_prompt += f"\n\nDeterministic Script Output:\n```json\n{script_output}\n```"

    if args.dry_run:
        print(json.dumps({"system": system_prompt, "user": user_prompt}, indent=2))
        return 0

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        print("Error: OPENROUTER_API_KEY is not set in environment.", file=sys.stderr)
        return 1

    models = [args.model] + [m for m in DEFAULT_MODELS if m != args.model] if args.model else DEFAULT_MODELS
    used_model, reply = call_openrouter(api_key, models, system_prompt, user_prompt)
    print(f"[Model: {used_model}]\n\n{reply}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
