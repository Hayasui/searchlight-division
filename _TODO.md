# 待办：Searchlight Division

> 只留能动手的条目，做完先标 `- [x]` 并附产物路径，写新交接件后再整行删；押后与缓办写进末节，一行一条并带唤醒条件与指针。任务面板读 `## 现在在做` 下的 `- [ ]` 行与 `## 押后与缓办`，续行会被丢掉。

## 现在在做

- [ ] 用户看筛选流程图并拍板过滤顺序 · 用户／管家小助理 ｜ 流程图 `过程记录\筛选流程图_Steam管线_20261217.html` 已生成；B0 补抓已验收（`过程记录\B0补抓_同日商店摘要与临界样本_20261217.md`，6/6 摘要提取、五款对账通过、463220 不通过、临界样本仍缺） ｜ 用户拍板采用「先英文评论分流后 appdetails 验型」或另定顺序，并确认灰区/双源规则后起草阶段一规格 ｜ `过程记录\筛选流程图_Steam管线_20261217.html`
- [ ] 起草阶段一规格与固定输入验收样张报签 · 管家小助理 ｜ 按 `_工作台\说明\模板_规格_业务口径与术语边界_20261210.md`、技能工程卡阶段一、Neon 回执与 B0 结果 ｜ 用户拍板后落规格：内部主存以方便分析的数据库优先（SQLite 候选）+人类阅读副本、成人不剔除只分级标记视图、TOML 配置、双源与灰区规则、S1–S3 固定样张（含 463220 反例）、批次与回滚点；用户签字前不写生产代码 ｜ `过程记录\`

## 已交产物待收尾归档

- [x] B0 极小补抓（同日商店静态摘要 + 80–120 临界样本）· 子代理 `b0-supplement`（three-seven／deepseek-v4.1-flash／high）／管家小助理验收 ｜ 报告 `过程记录\B0补抓_同日商店摘要与临界样本_20261217.md`（14,181 字节，SHA-256 `9e31703fdb4dd7465cc0e2800921e42bc541d6f702a5b747546dd904981db2ec`）；证据 `_scratch\B0_supplement\` 4 件已核；18 次只读请求全 200，耗时 17.59 秒；六款摘要 6/6，463220 All 389 对接口 533 差 144（37.02%）超门槛，临界样本 12 款未命中；宿主复跑 verify_b0s 两项 PASS ｜ 已验收，结论供阶段一规格使用 ｜ `过程记录\B0补抓_同日商店摘要与临界样本_20261217.md`
- [x] B0 评论接口参数补证路线 A 任务 `SD-PIPE-20261217-B0` · 路线 A P/E/R 槽／管家小助理验收 ｜ 首次 E 槽断网 EXEC_BLOCKED 原件归档 `slot_E\blocked_attempt_1\`；放行网络后 E2 EXEC_DONE、R `pass_with_notes`、R2 收窄 `reviewed_artifacts` 后 `valid_delivery=true`；task_fsm DONE rev 4、check rows=7 errors=0；主报告 `过程记录\B0_评论接口参数补证_20261217.md`（11,689 字节，SHA-256 `5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8`）；证据 `_scratch\B0\` 8 件 ｜ 已收口 ｜ `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_R\receipt_R_neon_r2_structured.json`
- [x] 接入 GitHub 仓库并按正规开发流程管理 · 管家小助理 ｜ 远端 `https://github.com/Hayasui/searchlight-division.git` main `d58724a`（MIT LICENSE）并入，本地历史 rebase 后推送，`origin/main` 与本地同步；后续批次走分支/提交/验收后合入 ｜ 已收口 ｜ `CURRENT_STATE.md`
- [x] 需求清单定稿并送反重力 CLI Neon · 管家小助理 ｜ 送件稿 `过程记录\需求清单_Neon_管线搭建_20261217_草稿.md`；回执 `外审\20261217_管线搭建规划_Neon\receipt_Neon_管线搭建需求_20261217.md`（thread `sd_pipeline_plan_20261217` round 1，7 条外部检索 W1–W7 与 6 项待裁；用户已逐项决定） ｜ 已回执并据此完成 B0 与补抓 ｜ `外审\20261217_管线搭建规划_Neon\receipt_Neon_管线搭建需求_20261217.md`
- [x] Step 0 探针子代理执行与验收 · 子代理 `step0-probe-runner`／管家小助理验收 ｜ `过程记录\Step0_接口与数据源探针实测_20261216.md`（40,946 字节）；证据 `_scratch\Step0\` 49 件；验收回执 `过程记录\Step0_子代理验收回执_20261216.md` ｜ 已验收；评论部分旧读数已被 B0 证实受参数错配影响，原文只读存档 ｜ `过程记录\Step0_子代理验收回执_20261216.md`

## 押后与缓办

- [ ] 阶段二生产管线施工（`src/steam_client.py`、`recall.py`、`collector.py`、`collect.py`、`validator.py`、`overrides.py`、`exporter.py`、`discover.py` 等） ｜ 阶段一规格、固定输入验收样张与项目基线经用户签字后 ｜ `CURRENT_STATE.md`、Neon 回执第四节 B1–B6
- [ ] 第二期事项（自建或清洗全量描述语料仓、多模态全量读图、评论正文抓取与分析、第二轮以上自动扩搜、SteamSpy 与鉴赏家） ｜ 首期路线定案且出现新需求或新证据时 ｜ `Project Background\项目背景_Steam题材挖掘_20261216.md` 第五节与第七节
