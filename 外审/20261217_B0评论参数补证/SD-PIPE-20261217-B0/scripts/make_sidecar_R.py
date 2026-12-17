"""Searchlight Division B0 路径 A 任务：由 R2 回执/结构化件/线程侧车构造 paisley_sidecar.json。"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(r"C:\Agent\UR")
TMP_REL = "Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0"
TMP = ROOT / TMP_REL
TASK_ID = "SD-PIPE-20261217-B0"
sys.path.insert(0, str(ROOT / "_工作台" / "脚本"))

from paisley import evidence  # noqa: E402
from paisley.adapters import antigravity as agy_adapter  # noqa: E402

AUTH_REL = f"{TMP_REL}/authorization/authorization_{TASK_ID}.md"
AUTH_SHA = hashlib.sha256((ROOT / AUTH_REL).read_bytes()).hexdigest().upper()
CHECKS = json.loads((TMP / "frozen_checks.json").read_text(encoding="utf-8"))
ARTIFACT_REL = "Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md"
ARTIFACT_SHA = hashlib.sha256((ROOT / ARTIFACT_REL).read_bytes()).hexdigest()
EXPECTED_REVIEWED = {ARTIFACT_REL: ARTIFACT_SHA}

receipt = TMP / "slot_R" / "receipt_R_neon_r2.md"
structured_path = TMP / "slot_R" / "receipt_R_neon_r2_structured.json"
thread_path = TMP / "slot_R" / "receipt_R_neon_r2_thread.json"
for path in (receipt, structured_path, thread_path):
    if not path.is_file():
        raise SystemExit(f"missing R original: {path}")
structured = json.loads(structured_path.read_text(encoding="utf-8"))
thread_meta = json.loads(thread_path.read_text(encoding="utf-8"))

authorization = {
    "ref": AUTH_REL,
    "sha256": AUTH_SHA,
    "frozen_at": "2026-12-17T10:04:04+0800",
}
converted = agy_adapter.convert_review(
    str(receipt),
    task_id=TASK_ID,
    revision=3,
    slot="R",
    attempt_id=f"{TASK_ID}-R-r2",
    parent_attempt_id=None,
    route_version="paisley-routes/v1",
    policy_version="1.1.0",
    authorization=authorization,
    authorized_checks=CHECKS,
    artifact_paths=[ARTIFACT_REL],
    workspace=ROOT,
)
sidecar = converted["sidecar"]
sidecar["route_id"] = "A"
sidecar["execution_status"] = "succeeded" if converted["valid_delivery"] else "invalid_result"
record = evidence.SidecarRecord.from_dict(sidecar)
errors = record.validate()
if errors:
    raise SystemExit("R sidecar invalid: " + "; ".join(errors))
if not converted["valid_delivery"]:
    raise SystemExit("R2 delivery invalid: " + "; ".join(sidecar.get("problems") or []))
if sidecar.get("problems"):
    raise SystemExit("R2 sidecar problems non-empty: " + "; ".join(sidecar.get("problems") or []))
if sidecar.get("reviewed_artifact_sha256") != EXPECTED_REVIEWED:
    raise SystemExit(
        "R2 sidecar reviewed_artifact_sha256 unexpected: "
        + json.dumps(sidecar.get("reviewed_artifact_sha256"), ensure_ascii=False)
    )

target = TMP / "slot_R" / "paisley_sidecar.json"
text = json.dumps(record.to_dict(), ensure_ascii=False, indent=2) + "\n"
with target.open("w", encoding="utf-8", newline="\n") as handle:
    handle.write(text)

structured_declared = structured.get("reviewed_artifacts") or []
structured_map = {
    item["path"]: item["sha256"]
    for item in structured_declared
    if isinstance(item, dict) and isinstance(item.get("path"), str) and isinstance(item.get("sha256"), str)
}
report = {
    "receipt_path": str(receipt),
    "receipt_sha256": hashlib.sha256(receipt.read_bytes()).hexdigest(),
    "structured_path": str(structured_path),
    "structured_sha256": hashlib.sha256(structured_path.read_bytes()).hexdigest(),
    "structured_verdict": structured.get("verdict"),
    "structured_reviewed_artifact_sha256": structured_map,
    "structured_reviewed_artifacts": structured_declared,
    "thread_path": str(thread_path),
    "thread_meta": thread_meta,
    "valid_delivery": converted["valid_delivery"],
    "verification": converted["verification"],
    "sidecar": str(target),
    "sidecar_sha256": hashlib.sha256(target.read_bytes()).hexdigest().upper(),
    "reviewed_artifact_sha256": sidecar.get("reviewed_artifact_sha256"),
    "problems": sidecar.get("problems"),
    "delivery_point": converted.get("delivery_point"),
    "continuity": converted.get("continuity"),
}
(TMP / "slot_R" / "sidecar_build_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
)
print(json.dumps({
    "valid_delivery": report["valid_delivery"],
    "structured_verdict": report["structured_verdict"],
    "structured_reviewed_artifact_sha256": report["structured_reviewed_artifact_sha256"],
    "structured_reviewed_artifacts": report["structured_reviewed_artifacts"],
    "sidecar_reviewed_artifact_sha256": report["reviewed_artifact_sha256"],
    "problems": report["problems"],
    "sidecar": report["sidecar"],
    "sidecar_sha256": report["sidecar_sha256"],
}, ensure_ascii=False, indent=2))
