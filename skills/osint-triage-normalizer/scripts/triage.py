#!/usr/bin/env python3
import argparse, hashlib, json, re, sys
from pathlib import Path
from typing import Any

OMAN_PHONE_RE = re.compile(r"(?:\+?968[\s.-]?)?([279]\d{7})\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
URL_RE = re.compile(r"https?://[^\s<>\"']+")
DOMAIN_RE = re.compile(r"\b(?:[a-zA-Z0-9-]+\.)+(?:om|com|net|org|io|co|ae|sa|gov\.om|edu\.om)\b", re.I)
HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@([A-Za-z0-9_.]{3,30})\b")

def normalize_text(raw: str, redact: bool = False) -> dict[str, Any]:
    sha256 = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    phones = sorted({f"+968{m}" for m in OMAN_PHONE_RE.findall(raw)})
    emails = sorted({m.lower() for m in EMAIL_RE.findall(raw)})
    urls = sorted({m.rstrip(".,;:)") for m in URL_RE.findall(raw)})
    domains = sorted({m.lower() for m in DOMAIN_RE.findall(raw)})
    handles = sorted({f"@{m.lower()}" for m in HANDLE_RE.findall(raw)})

    preview = raw
    if redact:
        for idx, p in enumerate(phones, 1):
            local_num = p.replace("+968", "")
            preview = re.sub(rf"(?:\+?968[\s.-]?)?{local_num}\b", f"[PHONE_{idx}]", preview)
        for idx, e in enumerate(emails, 1):
            preview = re.sub(re.escape(e), f"[EMAIL_{idx}]", preview, flags=re.I)

    entities = {"oman_phones": phones, "emails": emails, "urls": urls, "domains": domains, "handles": handles}
    return {
        "evidence_sha256": sha256,
        "redacted": redact,
        "entity_count": sum(len(v) for v in entities.values()),
        "entities": entities,
        "text_for_llm": preview.strip(),
    }

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", default="", help="Input text file")
    p.add_argument("--text", default="", help="Raw input string")
    p.add_argument("--redact", action="store_true", help="Mask phones and emails in text_for_llm")
    args = p.parse_args()

    raw = Path(args.file).read_text(encoding="utf-8") if args.file else args.text
    if not raw.strip():
        print(json.dumps({"error": "Provide --file or --text"}), file=sys.stderr)
        return 1
    print(json.dumps(normalize_text(raw, redact=args.redact), indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
