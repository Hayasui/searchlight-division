# 待办 · Searchlight Division

## 现在在做

- [x] 已同步治理及详细需求，交接见 C:\Agent\UR\Remote Viewers Division\过程记录\跨项目交接_20261221.md
- [x] 治理改版已入库并推送 · 管家小助理 ｜ 2026-12-22 提交 63ed750c6458b88d44b110877121c0762080be20（AGENTS.md、CURRENT_STATE.md、_TODO.md、过程记录/详细需求_20261221.md、过程记录/阶段一规格_20261221.md）；推送后 origin/main 核对 OID 同为 63ed750c6458b88d44b110877121c0762080be20；改前备份与临时件未入库 ｜ 未验证：规格与样张待签，本地库接入、检索、证据回查、导出与 C* 未实跑，未联网采集、送审或发布 ｜ CURRENT_STATE.md
- [ ] 管家整理阶段一签认包，Neon 可按授权细化规划。核对只读入口、跨项目字段、人物和空间样例与覆写验收，交用户签认。 见 过程记录/阶段一规格_20261221.md
- [ ] 开工前记录本项目基线提交号、改动白名单与回滚点，未签不派生产施工。

## 已交产物待收尾归档

- [x] B0 极小补抓（同日商店静态摘要 + 80–120 临界样本）· 子代理 `b0-supplement`（three-seven／deepseek-v4.1-flash／high）／管家小助理验收 ｜ 报告 `过程记录\B0补抓_同日商店摘要与临界样本_20261217.md`（14,181 字节，SHA-256 `9e31703fdb4dd7465cc0e2800921e42bc541d6f702a5b747546dd904981db2ec`）；证据 `_scratch\B0_supplement\` 4 件已核；18 次只读请求全 200，耗时 17.59 秒；六款摘要 6/6，463220 All 389 对接口 533 差 144（37.02%）超门槛，临界样本 12 款未命中；宿主复跑 verify_b0s 两项 PASS ｜ 已验收，结论供阶段一规格使用 ｜ `过程记录\B0补抓_同日商店摘要与临界样本_20261217.md`
- [x] B0 评论接口参数补证路线 A 任务 `SD-PIPE-20261217-B0` · 路线 A P/E/R 槽／管家小助理验收 ｜ 首次 E 槽断网 EXEC_BLOCKED 原件归档 `slot_E\blocked_attempt_1\`；放行网络后 E2 EXEC_DONE、R `pass_with_notes`、R2 收窄 `reviewed_artifacts` 后 `valid_delivery=true`；task_fsm DONE rev 4、check rows=7 errors=0；主报告 `过程记录\B0_评论接口参数补证_20261217.md`（11,689 字节，SHA-256 `5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8`）；证据 `_scratch\B0\` 8 件 ｜ 已收口 ｜ `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_R\receipt_R_neon_r2_structured.json`
- [x] 接入 GitHub 仓库并按正规开发流程管理 · 管家小助理 ｜ 远端 `https://github.com/Hayasui/searchlight-division.git` main `d58724a`（MIT LICENSE）并入，本地历史 rebase 后推送，`origin/main` 与本地同步；后续批次走分支/提交/验收后合入 ｜ 已收口 ｜ `CURRENT_STATE.md`
- [x] 需求清单定稿并送反重力 CLI Neon · 管家小助理 ｜ 送件稿 `过程记录\需求清单_Neon_管线搭建_20261217_草稿.md`；回执 `外审\20261217_管线搭建规划_Neon\receipt_Neon_管线搭建需求_20261217.md`（thread `sd_pipeline_plan_20261217` round 1，7 条外部检索 W1–W7 与 6 项待裁；用户已逐项决定） ｜ 已回执并据此完成 B0 与补抓 ｜ `外审\20261217_管线搭建规划_Neon\receipt_Neon_管线搭建需求_20261217.md`
- [x] Step 0 探针子代理执行与验收 · 子代理 `step0-probe-runner`／管家小助理验收 ｜ `过程记录\Step0_接口与数据源探针实测_20261216.md`（40,946 字节）；证据 `_scratch\Step0\` 49 件；验收回执 `过程记录\Step0_子代理验收回执_20261216.md` ｜ 已验收；评论部分旧读数已被 B0 证实受参数错配影响，原文只读存档 ｜ `过程记录\Step0_子代理验收回执_20261216.md`

## 押后与缓办

- [ ] 签认并取得合格小库后验证 FTS5、证据定位及导出，见详细需求。原在线采集 B1–B6 不再照搬。
- [ ] 有真实漏例再评估向量、多模态等扩展，历史参考见 Project Background。
