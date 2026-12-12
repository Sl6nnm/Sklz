#!/usr/bin/env python3
import argparse, json, os, re, sys
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}[a-z0-9]$|^[a-z0-9]$")

CLI_MAIN = '''#!/usr/bin/env python3
import argparse, json

def run(query: str) -> dict:
    return {"status": "ok", "input": query}

def main() -> int:
    p = argparse.ArgumentParser(description="{name}")
    p.add_argument("query", help="Input value")
    args = p.parse_args()
    print(json.dumps(run(args.query), indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
'''

CLI_TEST = '''import unittest
from main import run

class TestMain(unittest.TestCase):
    def test_run(self):
        res = run("ping")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["input"], "ping")

if __name__ == "__main__":
    unittest.main()
'''

WEB_HTML = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{name}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; background: #0f1115; color: #e6edf3; }}
    input, button {{ padding: .6rem .9rem; border-radius: 6px; border: 1px solid #30363d; background: #161b22; color: inherit; }}
    button {{ cursor: pointer; background: #238636; border-color: #2ea043; font-weight: 600; }}
    pre {{ background: #161b22; padding: 1rem; border-radius: 8px; overflow-x: auto; }}
  </style>
</head>
<body>
  <h1>{name}</h1>
  <div>
    <input id="q" placeholder="Enter input..." />
    <button onclick="processInput()">Run</button>
  </div>
  <pre id="out">Ready.</pre>
  <script>
    function processInput() {{
      const val = document.getElementById("q").value.trim();
      document.getElementById("out").textContent = JSON.stringify({{ ts: new Date().toISOString(), input: val }}, null, 2);
    }}
  </script>
</body>
</html>
'''

def scaffold(name: str, kind: str, out_dir: Path) -> dict:
    if not SLUG_RE.match(name):
        raise ValueError("Project name must be lowercase alphanumeric with hyphens (1-64 chars).")
    root = (out_dir / name).resolve()
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"Target directory is not empty: {root}")
    root.mkdir(parents=True, exist_ok=True)
    created = []
    if kind == "python-cli":
        (root / "main.py").write_text(CLI_MAIN.format(name=name), encoding="utf-8")
        os.chmod(root / "main.py", 0o755)
        (root / "test_main.py").write_text(CLI_TEST, encoding="utf-8")
        created = ["main.py", "test_main.py"]
    else:
        (root / "index.html").write_text(WEB_HTML.format(name=name), encoding="utf-8")
        created = ["index.html"]
    (root / "README.md").write_text(f"# {name}\n\nScaffolded with `app-scaffolder` ({kind}).\n", encoding="utf-8")
    created.append("README.md")
    return {"project_dir": str(root), "type": kind, "files": created}

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--name", required=True, help="Lowercase slug name (e.g. omar-tool)")
    p.add_argument("--type", choices=["python-cli", "web-app"], default="python-cli")
    p.add_argument("--out", default=".", help="Parent directory")
    args = p.parse_args()
    try:
        print(json.dumps(scaffold(args.name, args.type, Path(args.out)), indent=2))
        return 0
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
