# 待办：Searchlight Division

> 只留能动手的条目，做完先标 `- [x]` 并附产物路径，写新交接件后再整行删；押后与缓办写进末节，一行一条并带唤醒条件与指针。任务面板读 `## 现在在做` 下的 `- [ ]` 行与 `## 押后与缓办`，续行会被丢掉。

## 现在在做

- [ ] 用户审阅 B0 结果并拍板补抓与过滤顺序 · 用户／管家小助理 ｜ B0 路线 A 已 DONE rev 4，R `pass_with_notes`；报告 `过程记录\B0_评论接口参数补证_20261217.md` 与 R 回执 `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_R\receipt_R_neon_r2.md`；核心缺口为当日商店静态摘要 0/6 未提取、463220 偏高 144、80–120 临界缺口 ｜ 用户拍板是否先补抓 6 款同日静态摘要与临界样本，以及过滤顺序；随后起草阶段一规格 ｜ `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_R\receipt_R_neon_structured.json`
- [ ] 接入 GitHub 仓库并按正规开发流程管理 · 管家小助理 ｜ 远端 `https://github.com/Hayasui/searchlight-division.git` main `d58724a` 仅 MIT LICENSE，本地历史独立（当前 `main` 领先 7 笔提交、未设 remote/未推送） ｜ 用户已指定为项目仓库：配置 origin、将远端 LICENSE 线性并入、推送基线，后续按批次分支/提交管理 ｜ `CURRENT_STATE.md`
- [ ] 起草阶段一规格与固定输入验收样张报签 · 管家小助理 ｜ 按 `_工作台\说明\模板_规格_业务口径与术语边界_20261210.md`、技能工程卡阶段一、Neon 回执与 B0 结果 ｜ 待 B0 缺口补抓与过滤顺序拍板后落规格：内部主存以方便分析的数据库优先+人类阅读副本、成人不剔除只隔离标记、TOML 配置、S1–S3 固定样张；用户签字前不写生产代码 ｜ `过程记录\`

## 已交产物待收尾归档

- [x] Step 0 探针子代理执行与验收 · 子代理 `step0-probe-runner`／管家小助理验收 ｜ `过程记录\Step0_接口与数据源探针实测_20261216.md`（40,946 字节，SHA-256 `3036e3d06076a211fafbd22d75fa1e3e5ef54f896dd7ac43af18ea940d9d8d5d`）；证据 `_scratch\Step0\` 49 件；验收回执 `过程记录\Step0_子代理验收回执_20261216.md` ｜ 已验收；评论部分旧读数已被 B0 证实为参数错配，原记录保持只读存档 ｜ `过程记录\Step0_子代理验收回执_20261216.md`
- [x] 需求清单定稿并送反重力 CLI Neon · 管家小助理 ｜ 送件稿 `过程记录\需求清单_Neon_管线搭建_20261217_草稿.md`；回执与原始信封 `外审\20261217_管线搭建规划_Neon\`（thread `sd_pipeline_plan_20261217` round 1，7 条外部检索 W1–W7） ｜ 回执已收并据此执行 B0；6 项待裁已按用户决定记录于 CURRENT_STATE ｜ `外审\20261217_管线搭建规划_Neon\receipt_Neon_管线搭建需求_20261217.md`
- [x] B0 评论接口参数补证路线 A 任务 `SD-PIPE-20261217-B0` · 路线 A P/E/R 槽／管家小助理验收 ｜ 首次 E 槽沙箱断网 EXEC_BLOCKED 归档 `slot_E\blocked_attempt_1\`；根目录放行网络后 E2 EXEC_DONE、R1 pass_with_notes、R2 收窄 reviewed_artifacts 后 `valid_delivery=true`；task_fsm DONE rev 4、check rows=7 errors=0；主报告 `过程记录\B0_评论接口参数补证_20261217.md`（11,689 字节，SHA-256 `5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8`）；证据 `_scratch\B0\` 8 件登记；R 备注 4 项非阻断 ｜ 已收口，待用户拍板过滤顺序与是否补抓同日静态摘要 ｜ `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_R\receipt_R_neon_r2_structured.json`

## 押后与缓办

- [ ] 阶段二生产管线施工（`src/steam_client.py`、`recall.py`、`collector.py`、`collect.py`、`validator.py`、`overrides.py`、`exporter.py`、`discover.py` 等） ｜ 阶段一规格、固定输入验收样张与项目基线经用户签字后 ｜ `CURRENT_STATE.md`、Neon 回执第四节 B1–B6
- [ ] 第二期事项（自建或清洗全量描述语料仓、多模态全量读图、评论正文抓取与分析、第二轮以上自动扩搜、SteamSpy 与鉴赏家） ｜ 首期路线定案且出现新需求或新证据时 ｜ `Project Background\项目背景_Steam题材挖掘_20261216.md` 第五节与第七节
