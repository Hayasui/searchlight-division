# 求援件：SD-PIPE-20261217-B0 槽位 R 跨平台独立只读复核（A 路线，B0 评论接口参数补证）

## 身份与边界

- 任务 ID：`SD-PIPE-20261217-B0`；批次：2026-12-17 B0 评论接口参数补证；槽位：R（跨平台独立只读复核）。
- 复核方：Neon `high`（Antigravity，新线程）；被复核执行方：Astra `gpt-6.3-astra` medium（Codex，`--deep`，workspace-write 已放行 HTTPS）。
- 只读：不修改任何文件，不执行任何命令。回执用中文、结论先行；拿不准的标出来，不编造读数。复核结论按 `--json-schema`（`schema_R_review.json`，`codex-review-result/v2`）回报，回执正文给中文说明。

## 复核对象与原件路径（工作区根 C:\Agent\UR，均为只读）

1. 主产物：`Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md`（11,689 字节，SHA-256 `5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8`）。
2. 槽位 E 执行信封：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_E/runs/SD-PIPE-20261217-B0-E/20261217T053458Z_54d3fc51_r1/envelope.json`（SHA-256 `da4e0263fb110471f3cec1ddaa7f6a755350359fd836ca384ea4ed9485b96578`）。
3. 槽位 E 侧车：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_E/paisley_sidecar.json`（SHA-256 `c006099e979a51a11d7f01acd6b93f3a1e4c23967b3f6748e9855f12ae2822b3`）。
4. 授权施工单：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/authorization/authorization_SD-PIPE-20261217-B0.md`（15,497 字节，SHA-256 `095e30d74ed0426d08f8b2a35879757334d3704aa48df813c5ac9debe84e0acc`）。
5. 冻结检查清单：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/frozen_checks.json`（SHA-256 `34d6367a98573deba8e855c7c8e60d63dfb9c079bcb9e0078fe5546d8ac1cd22`）。
6. 执行求援件：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_E/request_E.md`（SHA-256 `54d3fc51ef9197f61c31a9848581335dc8e6dc1bf55a4371e9c17ed660ea7dbd`）。
7. 原始证据（摘要与节选）：
   - `Searchlight Division/_scratch/B0/b0_summary.json`（1,380 字节，SHA-256 `34cf41ae13df1fcc0782e585753abc7f144d71a9b9f9815ab4cfadf019905c6f`）
   - `Searchlight Division/_scratch/B0/raw/b0_shape_probe.json`（3,308 字节，`cb56c5e324ccce97a8b4839cef8460f69ac3a535e1c11631e8efa5826d85e9ff`）
   - `Searchlight Division/_scratch/B0/raw/b0_reviews_excerpts.json`（25,289 字节，`ce1ec0bdd3159b532e33a3cf59f8a19b8ae517789be45bea0103fc426135309a`）
   - `Searchlight Division/_scratch/B0/raw/b0_web_baselines.json`（2,253 字节，`81ce09b4b7855f543cbe3808832ad6beab25534d22b26c62a3ae9168111ded67`）
   - `Searchlight Division/_scratch/B0/raw/b0_search_checks.json`（95,364 字节，`8636628dc8a34f988de80b976066d9f805d7828f45e82c6485402b88c3a79e5a`）
   - `Searchlight Division/_scratch/B0/evidence_manifest.json`（1,348 字节，`17ff256f1e323f6fc9272e4be650e2f3409cf78bc19aea98561db285fae726f0`）
8. 历史阻塞尝试（仅作背景，非本次审阅产物）：`.../slot_E/blocked_attempt_1/`。首次 E 槽因 Codex 沙箱网络 PermissionError 受阻；根目录修复 `codex_worker.py` 路线 A execute 沙箱 `sandbox_workspace_write.network_access=true` 后本次 E 重跑成功。`_tmp/verify_b0.py` 修订为 raw key 模式扫描仅对非 `.py` 生成物执行（避免脱敏正则源码误报），授权件已同步并重做 P 侧车。

## 请独立核对并给出结论

1. **产物与原始证据一致性**：打开报告、`b0_summary.json` 与各 raw JSON 抽核：前置枚举 P1–P4 与锁定的 `PT_ALL=1`/`PT_STEAM=0` 是否与 `b0_shape_probe.json` 一致；6 款主样本的 `en+PT_ALL`、`all+PT_ALL`、`en+PT_STEAM`、匿名=带Key 与报告第四节矩阵是否一致；P2/P3 同值、P4 消歧、`query_summary.total_reviews` 等于正负和、`num_reviews/reviews_returned_count`、`filter=1` 微测、搜索核查 S1–S5 数字与 raw 是否一致；有无抄错、把失败/缺失写成零或把未测说成已测。
2. **结论档位与判读规则**：授权施工单第二节 4 的三档量化判读规则（可用／需降级或人工核验／受阻）。本次 E 如实报告「需降级或人工核验」，并披露 3 项偏差：六款商店页静态摘要未提取到（选择器范围过窄，采集后扩宽但按每款一次限制未重抓，故当日网页基准偏差门槛未验证）；临界补样六款未命中 80–120；Python 验收采用授权冻结的 3.15.2 路径。请判断该结论与偏差披露是否符合冻结规则、是否足以支持报告第七节建议（先取评论再查详情、双源、暂缓硬过滤、以匿名英文全来源作初筛但不仅据单源拒收），以及是否存在证据不足下应判 `changes_required` 或 `inconclusive` 的阻断问题。
3. **E 槽执行与安全**：检查 `envelope.json`：`purpose=execute`、`task_id=SD-PIPE-20261217-B0`、`model=gpt-6.3-astra`、`reasoning=medium`、`sandbox_mode=workspace-write`、`route_id=A`、`exit_code=0`、`execution.status=succeeded`、`fsm_verdict_tag=EXEC_DONE`、`out_of_scope_files=[]`、`valid_result=true`、`checks_run` 四条覆盖全部冻结 `check_id` 与命令且退出码 0；`paisley_sidecar.json` 的 `valid_delivery=true`、`registry_consistent=true`、`authorization_sha256` 是否等于授权件实际哈希；身份/线程（`sd_b0_20261217_E2` round 1）是否有 CLI 事件可核。
4. **写界与凭据/正文边界**：工作区 `git -c core.quotepath=false status --porcelain=v1 -uall` 是否仅有 `?? 过程记录/B0_评论接口参数补证_20261217.md`；`_scratch/B0/` 是否零 Key 原文、零未脱敏 `key=`、零非空 `reviews` 数组/评论特有字段；证据清单 8 文件哈希与字节是否全匹配；是否禁止改动旧 `_scratch/Step0`、`Reference Tools`、治理文件与 `.gitignore`。注意 `b0_common.py` 含脱敏正则源码字符串，宿主校验已只对非 `.py` 生成物扫描 raw key 模式，真实 Key 值仍全文件扫描。
5. **残留缺口与对阶段一规格的影响**：检查报告第八节是否完整列出未验证项（当日商店静态基准缺失、80–120 临界缺口、枚举 2 独立验证、跨时段缓存、搜索 AND 语义无法严格证明等），以及这些缺口是否会使「可用/需降级/受阻」判定或 `purchase_type=1`/`0` 事实产生动摇。

## 结构化结论填写要求（`--json-schema` 的 v2 固定字段契约）

- `schema_version`：固定 `codex-review-result/v2`；`task_id`：固定 `SD-PIPE-20261217-B0`。
- `verdict`：`pass`（全部一致、无阻断、无备注）或 `pass_with_notes`（无阻断仅有非阻断备注）；发现阻断不一致给 `changes_required`；证据不足以判断给 `inconclusive`。`pass` 时 `findings` 必须为空数组 `[]`；`changes_required` 至少一条 `blocking:true` 的 finding。
- `summary`：一句中文结论。
- `findings`：数组，每项恰含 `finding_id`、`title`、`severity`（high/medium/low）、`blocking`（true/false）、`location`、`fix`（可另附可选 `evidence`）。
- `coverage`：至少含 `reviewed` 数组（列出实际核对的对象），可附 `unreviewed`、`limitations`。可附 `open_questions`。
- `reviewed_artifacts`：必填数组，至少一项且必须包含主产物 `{"path": "Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md", "sha256": "5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8"}`（path 为纯字符串相对 `C:\Agent\UR` 正斜杠路径，不加引号、不含反斜杠、非绝对路径、无首尾空白，与任务表 artifact 列逐字一致；sha256 严格 64 位小写 hex，由你从产物实际字节复核后填写，若不符按实际填写并在 finding 说明）。如需列其他只读证据，可另加项（path 同样相对 `C:\Agent\UR` 正斜杠）；但主产物这一项必须出现且路径逐字一致。
- 顶层只允许 schema 字段，不得加未知字段；不要使用旧 `reviewed_artifact_sha256` 自由键 map；`execution_envelope_sha256` 可选。
- 只读，不修改任何文件，不执行任何命令；拿不准的标出来，不编造。
