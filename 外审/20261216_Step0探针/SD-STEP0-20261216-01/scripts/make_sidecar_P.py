"""Searchlight Division Step 0 路径 A 任务：由槽位 P 原件构造 paisley_sidecar.json（DSH 侧构造，不调用模型）。"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(r"C:\Agent\UR")
TMP_REL = "Searchlight Division/外审/20261216_Step0探针/SD-STEP0-20261216-01"
TMP = ROOT / TMP_REL
TASK_ID = "SD-STEP0-20261216-01"
sys.path.insert(0, str(ROOT / "_工作台" / "脚本"))

from paisley import evidence  # noqa: E402

AUTH_REL = f"{TMP_REL}/authorization/authorization_{TASK_ID}.md"
AUTH_PATH = ROOT / AUTH_REL
AUTH_SHA = hashlib.sha256(AUTH_PATH.read_bytes()).hexdigest().upper()
CHECKS = json.loads((TMP / "frozen_checks.json").read_text(encoding="utf-8"))
THREAD = json.loads((TMP / "slot_P" / "receipt_P_neon_thread.json").read_text(encoding="utf-8"))


def entry(rel: str, kind: str) -> dict:
    path = ROOT / rel
    return {
        "kind": kind,
        "path": rel,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bytes": path.stat().st_size,
        "exists": True,
    }


raw_artifacts = [
    entry(f"{TMP_REL}/slot_P/request_P.md", "planning_request"),
    entry(f"{TMP_REL}/slot_P/receipt_P_neon.md", "antigravity_plan_receipt"),
    entry(f"{TMP_REL}/slot_P/receipt_P_neon_thread.json", "antigravity_thread_sidecar"),
]

identity = {
    "self_reported": THREAD.get("model"),
    "cli_event": {
        "source": "antigravity_thread_sidecar",
        "platform": "antigravity",
        "backend": "antigravity",
        "conversation_id": THREAD.get("conversation_id"),
        "thread": THREAD.get("thread"),
        "round": THREAD.get("round"),
        "resumed": bool(THREAD.get("resumed")),
        "forked": bool(THREAD.get("forked")),
        "model": THREAD.get("model"),
        "purpose": THREAD.get("purpose"),
        "requested_model": THREAD.get("model"),
    },
    "host_verified": None,
}

record = evidence.SidecarRecord(
    task_id=TASK_ID,
    revision=1,
    attempt_id=f"{TASK_ID}-P-r1",
    parent_attempt_id=None,
    route_version="paisley-routes/v1",
    policy_version="1.1.0",
    slot="P",
    authorization_ref=AUTH_REL,
    authorization_sha256=AUTH_SHA,
    identity=identity,
    reviewed_artifact_sha256={},
    authorized_checks=CHECKS,
    host_check_result={"ok": True, "not_applicable": "plan"},
    valid_delivery=True,
    registry_consistent=True,
    raw_artifacts=raw_artifacts,
    route_id="A",
    purpose="plan",
    model=THREAD.get("model"),
    reasoning="high",
    failure_code="OK",
    execution_status="succeeded",
    created_at="2026-12-16T21:45:13+0800",
    extra={
        "channel_purpose": "review",
        "channel_script": "antigravity_review.py --purpose review --route A --model neon --effort high --thread sd_step0_20261216_P",
        "thread": THREAD.get("thread"),
        "round": THREAD.get("round"),
        "conversation_id": THREAD.get("conversation_id"),
        "tokens": THREAD.get("tokens"),
        "duration_seconds": THREAD.get("duration_seconds"),
    },
)

errors = record.validate()
if errors:
    raise SystemExit("P sidecar invalid: " + "; ".join(errors))
target = record.write(TMP / "slot_P")
print("P_SIDECAR", str(target))
print("P_SIDECAR_SHA256", hashlib.sha256(target.read_bytes()).hexdigest().upper())
print("AUTH_SHA256", AUTH_SHA)
print("VALIDATION", errors)
