#!/usr/bin/env python3
"""credential_leak_scan.py — 工作流 JSON 中明文密钥候选扫描。

只做候选发现，不证明"没有密钥"，不替代专业密钥审计。
支持 --help / --json / --strict / --selfcheck。
"""

import argparse
import json
import os
import re
import sys

PATTERNS = [
    ("bearer_token", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{16,}", re.I)),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("api_key_field", re.compile(r'"(api[_-]?key|access[_-]?token|secret|password|authorization)"\s*:\s*"[^"{}]{8,}"', re.I)),
    ("x_api_key_literal", re.compile(r'"x-api-key"\s*:\s*"[^"{}]{8,}"', re.I)),
]


def scan_text(text):
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for label, pattern in PATTERNS:
            if pattern.search(line):
                hits.append({"line": lineno, "kind": label, "evidence": line.strip()[:160]})
    return hits


def scan_path(path):
    results = []
    if os.path.isfile(path):
        files = [path]
    else:
        files = []
        for root, dirs, names in os.walk(path):
            dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__")]
            for n in names:
                if n.endswith((".json", ".md", ".yaml", ".yml", ".txt")):
                    files.append(os.path.join(root, n))
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                hits = scan_text(fh.read())
        except (OSError, UnicodeDecodeError):
            continue
        for h in hits:
            h["file"] = f
            results.append(h)
    return results


def redact(hit):
    h = dict(hit)
    ev = h.get("evidence", "")
    h["evidence"] = re.sub(r"([A-Za-z0-9._\-]{6})[A-Za-z0-9._\-]{6,}", r"\1***", ev)
    return h


SELFCHECK_GOOD = '{"nodes":[{"parameters":{"header":"x-api-key","value":"={{ $credentials.apiKey }}"}}]}'
SELFCHECK_BAD = '\n'.join([
    SELFCHECK_GOOD,
    '{"authorization":"Bearer sk-abcdefghijklmnopqrstuvwxyz"}',
    '{"api_key":"AKIA1234567890ABCDEF"}',
])


def selfcheck(as_json):
    good = scan_text(SELFCHECK_GOOD)
    bad = scan_text(SELFCHECK_BAD)
    ok = not good and len({h["kind"] for h in bad}) >= 2
    payload = {"selfcheck": "PASS" if ok else "FAIL", "good_hits": len(good),
               "bad_kinds": sorted({h["kind"] for h in bad})}
    if as_json:
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(f"selfcheck {payload['selfcheck']}: good={payload['good_hits']} bad_kinds={payload['bad_kinds']}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="扫描工作流 JSON 中的明文密钥候选")
    ap.add_argument("--path", default=".", help="文件或目录路径")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    ap.add_argument("--strict", action="store_true", help="发现候选则退出 1")
    ap.add_argument("--selfcheck", action="store_true", help="用内置好/坏样本自证")
    args = ap.parse_args()

    if args.selfcheck:
        return selfcheck(args.json)

    hits = [redact(h) for h in scan_path(args.path)]
    payload = {"count": len(hits), "hits": hits}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"候选命中 {len(hits)} 处")
        for h in hits:
            print(f"  {h['file']}:{h['line']} [{h['kind']}] {h['evidence']}")
    return 1 if hits and args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
