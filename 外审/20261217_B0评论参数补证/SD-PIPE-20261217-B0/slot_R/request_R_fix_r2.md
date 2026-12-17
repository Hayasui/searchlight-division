# 求援件：SD-PIPE-20261217-B0 槽位 R 复核回执格式更正（同线程第 2 轮）

## 说明

你第 1 轮回执 `receipt_R_neon.md` / `receipt_R_neon_structured.json` 的复核结论为 `pass_with_notes`、4 项均非阻断，正文与原始证据核对均被接受。但结构化件 `reviewed_artifacts` 列出了 14 项只读审阅对象（报告、`_scratch/B0/*`、授权件、`request_E.md` 等），而任务表 `artifact` 列与授权施工单冻结的受控审阅产物只有一项；适配器 `convert_review(artifact_paths=[主产物])` 因此给出 `reviewed_artifacts unexpected artifact not in artifact_paths` 并判 `valid_delivery=false`。这是求援件允许「另加项」的措辞错误，不是你的复核发现错误。

## 请在同一线程只更正结构化字段

请保留你的复核结论、`summary`、`findings`、`coverage`（`coverage.reviewed` 可继续列出你实际读过的文件，不受限制）、`open_questions` 与 `execution_envelope_sha256` 不变，仅把 `reviewed_artifacts` 数组改为**恰好一项**（这是任务表 `artifact` 列的逐字路径，主产物），不得再加任何其他路径：

```json
{
  "path": "Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md",
  "sha256": "5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8"
}
```

其余要求同上一轮：只读、不执行命令；`schema_version=codex-review-result/v2`、`task_id=SD-PIPE-20261217-B0`；顶层不得加未知字段；`path` 纯字符串无引号无反斜杠；`sha256` 64 位小写十六进制；若你复核实际哈希与上值不符，请按实际值填写并在 finding 说明。回执正文用中文简要说明本次仅按宿主格式要求收窄 `reviewed_artifacts`、复核结论不变即可。
