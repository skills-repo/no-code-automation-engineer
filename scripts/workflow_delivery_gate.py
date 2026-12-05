#!/usr/bin/env python3
"""workflow_delivery_gate.py — 工作流交付清单字段与状态一致性门禁。

交付清单是"能不能交给下游"的确定性检查，不代替线上运行验证。
支持 --help / --json / --strict / --selfcheck。
"""

import argparse
import json
import sys

REQUIRED = [
    "workflow_name", "trigger", "inputs", "outputs", "credentials",
    "error_path", "test_evidence", "known_limits", "owner", "status",
]
ALLOWED_STATUS = {"draft", "validated", "tested", "ready_to_publish", "published"}


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return [{"code": "not_object", "message": "清单根节点必须是对象"}]
    for key in REQUIRED:
        if key not in data or data[key] in (None, "", [], {}):
            errors.append({"code": "missing_field", "field": key,
                           "message": f"必填字段 {key} 缺失或为空"})
    status = data.get("status")
    if status is not None and status not in ALLOWED_STATUS:
        errors.append({"code": "bad_status", "field": "status",
                       "message": f"status 必须是 {sorted(ALLOWED_STATUS)} 之一"})
    # 声明 published / ready_to_publish 必须给出测试证据与错误路径
    if status in ("ready_to_publish", "published"):
        if not data.get("test_evidence"):
            errors.append({"code": "no_test_evidence", "field": "test_evidence",
                           "message": "发布态必须附测试证据"})
    if isinstance(data.get("credentials"), list):
        for i, c in enumerate(data["credentials"]):
            if not isinstance(c, dict) or not c.get("type") or not c.get("label"):
                errors.append({"code": "bad_credential", "field": f"credentials[{i}]",
                               "message": "凭据需含 type 与 label（禁止明文值）"})
            if isinstance(c, dict) and any(k in c for k in ("value", "token", "secret", "api_key")):
                errors.append({"code": "plaintext_credential", "field": f"credentials[{i}]",
                               "message": "凭据字段禁止明文值，仅允许 type/label/id"})
    if isinstance(data.get("error_path"), dict) and data["error_path"].get("status_code", 200) == 200:
        if data["error_path"].get("on_error"):
            errors.append({"code": "silent_failure", "field": "error_path",
                           "message": "错误分支返回 200 属静默失败"})
    return errors


SELFCHECK_BAD = {
    "trigger": "webhook", "workflow_name": "x",
    "status": "published", "test_evidence": "",
    "inputs": [], "outputs": "y", "known_limits": "none", "owner": "me",
    "error_path": {"status_code": 200, "on_error": True},
    "credentials": [{"type": "httpHeaderAuth", "label": "L", "value": "sk-secret"}],
}


def selfcheck(as_json):
    good = {
        "workflow_name": "demo", "trigger": "webhook",
        "inputs": {"id": "string"}, "outputs": {"ok": "boolean"},
        "credentials": [{"type": "httpHeaderAuth", "label": "上游 API"}],
        "error_path": {"status_code": 500, "on_error": True},
        "test_evidence": "pinned sample 2026-12-06", "known_limits": "无",
        "owner": "team", "status": "ready_to_publish",
    }
    good_errors = validate(good)
    bad_errors = {e["code"] for e in validate(SELFCHECK_BAD)}
    expected = {"missing_field", "no_test_evidence", "plaintext_credential", "silent_failure"}
    ok = not good_errors and expected.issubset(bad_errors)
    payload = {"selfcheck": "PASS" if ok else "FAIL",
               "good_errors": len(good_errors), "bad_codes": sorted(bad_errors)}
    if as_json:
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(f"selfcheck {payload['selfcheck']}: good_errors={payload['good_errors']} bad_codes={payload['bad_codes']}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="校验工作流交付清单的完整性与状态一致性")
    ap.add_argument("--input", help="交付清单 JSON 路径")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    ap.add_argument("--strict", action="store_true", help="有错误则退出 1")
    ap.add_argument("--selfcheck", action="store_true", help="用内置好/坏样本自证")
    args = ap.parse_args()

    if args.selfcheck:
        return selfcheck(args.json)
    if not args.input:
        ap.error("--input 或 --selfcheck 必须提供一个")

    try:
        with open(args.input, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"errors": [{"code": "unreadable", "message": str(exc)}]}, ensure_ascii=False))
        return 1

    errors = validate(data)
    payload = {"ok": not errors, "errors": errors}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("OK" if not errors else f"发现 {len(errors)} 处问题")
        for e in errors:
            print(f"  [{e['code']}] {e['message']}")
    return 1 if errors and args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
