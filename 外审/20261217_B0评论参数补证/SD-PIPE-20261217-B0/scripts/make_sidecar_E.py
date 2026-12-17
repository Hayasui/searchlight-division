"""Searchlight Division B0 路径 A 任务：由槽位 E 执行信封构造 paisley_sidecar.json。"""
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

from paisley import contracts, evidence  # noqa: E402
from paisley.adapters import codex as codex_adapter  # noqa: E402

AUTH_REL = f"{TMP_REL}/authorization/authorization_{TASK_ID}.md"
AUTH_SHA = hashlib.sha256((ROOT / AUTH_REL).read_bytes()).hexdigest().upper()
CHECKS = json.loads((TMP / "frozen_checks.json").read_text(encoding="utf-8"))
ARTIFACT_REL = "Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md"
ARTIFACT = ROOT / ARTIFACT_REL
ARTIFACT_SHA = hashlib.sha256(ARTIFACT.read_bytes()).hexdigest()

candidates = sorted((TMP / "slot_E" / "runs").rglob("envelope.json"))
if len(candidates) != 1:
    raise SystemExit(f"expected exactly one E envelope under slot_E/runs, found {len(candidates)}")
envelope_path = candidates[0]
data = json.loads(envelope_path.read_text(encoding="utf-8"))
envelope, result = data["envelope"], data["result"]

host_check = contracts.verify_host_checks(CHECKS, result.get("checks_run"), envelope.get("exit_code"))
if not host_check.get("ok"):
    raise SystemExit("host checks rejected: " + "; ".join(host_check.get("errors") or []))
registry_state = json.loads((envelope_path.parent / "registry_state.json").read_text(encoding="utf-8"))

authorization = {
    "ref": AUTH_REL,
    "sha256": AUTH_SHA,
    "frozen_at": "2026-12-17T10:04:04+0800",
}
converted = codex_adapter.convert_execute(
    str(envelope_path),
    task_id=TASK_ID,
    revision=2,
    slot="E",
    attempt_id=f"{TASK_ID}-E-r2",
    parent_attempt_id=f"{TASK_ID}-E-r1",
    route_version="paisley-routes/v1",
    policy_version="1.1.0",
    route_id="A",
    authorization=authorization,
    authorized_checks=CHECKS,
    host_check_result=host_check,
    reviewed_artifact_sha256={ARTIFACT_REL: ARTIFACT_SHA},
    registry_consistent=bool(registry_state.get("registry_consistent")),
    envelope_path=str(envelope_path),
)
sidecar = converted["sidecar"]
errors = evidence.SidecarRecord.from_dict(sidecar).validate()
if errors:
    raise SystemExit("E sidecar invalid: " + "; ".join(errors))
target = evidence.write_sidecar(TMP / "slot_E", sidecar)
report = {
    "envelope_path": str(envelope_path),
    "artifact_rel": ARTIFACT_REL,
    "artifact_sha256": ARTIFACT_SHA,
    "valid_delivery": converted["valid_delivery"],
    "host_check_ok": host_check.get("ok"),
    "host_check_matched": host_check.get("matched"),
    "sidecar": str(target),
    "sidecar_sha256": hashlib.sha256(target.read_bytes()).hexdigest().upper(),
    "delivery_point": converted.get("delivery_point"),
    "continuity": converted.get("continuity"),
    "authorization_sha256": AUTH_SHA,
}
(TMP / "slot_E" / "sidecar_build_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
