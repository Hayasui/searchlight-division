# 当前状态

Current stage: 阶段一规划：B0 评论接口参数补证路线 A 已收口（DONE rev 4，R 判 pass_with_notes）；待用户就同日商店静态摘要补抓与过滤顺序拍板后起草阶段一规格
Current objective: 用户审阅 B0 报告与 R 复核备注，决定是否先对 6 款样本补抓同日商店静态摘要（重点 463220、1222670）并把「先评论分流还是先 appdetails 验型」拍死；再由管家起草阶段一规格与固定输入验收样张报签
Last updated: 2026-12-17

> 2026-12-17 建立。三行英文键是工作台项目卡同步读的字段，中文小节只作人读补充，状态以三行为准。过期信息删掉，不堆历史。

## 当前卡点

- 无硬卡点。B0 路线 A 任务 `SD-PIPE-20261217-B0` 已收口：`task_fsm` 状态 DONE rev 4，`task_fsm.py check` rows=7 errors=0 四项全 0；E 槽 Codex Astra medium 重跑成功（放行 HTTPS 后 EXEC_DONE，32.6 万毫秒级、46 次请求全 200），R 槽 Neon high 第 1 轮 `pass_with_notes`、同线程第 2 轮仅收窄 `reviewed_artifacts` 为任务表唯一主产物后 `valid_delivery=true`、`paisley_sidecar.json` 校验通过。
- 首次 E 槽 EXEC_BLOCKED（Codex 沙箱 PermissionError errno 13）原件已归档 `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_E\blocked_attempt_1\`；`_tmp\verify_b0.py` 修订为未脱敏 raw key 模式仅扫非 `.py` 生成物，授权件同步并重做 P 侧车。根目录已完成 Codex 沙箱网络放行（`_handoff_20261217.md`）。
- B0 主报告：`过程记录\B0_评论接口参数补证_20261217.md`（11,689 字节，SHA-256 `5a52ca049f30a648f50c3a448060e46870650069c284fd8a100e3c60d99d4ca8`）；R 复核原件在 `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_R\`。

## B0 实测核心读数（详见报告与 R 结构化回执）

- 正确调用形态：`IUserReviewsService/GetAppReviews/v1/?input_json=...`，`languages` 数组、`purchase_type` 整型（实测锁定 PT_ALL=1、PT_STEAM=0）、缺省 `filter`/`review_type`、`filter_offtopic_activity=true`、`num_per_page=1`。前置探测 P1(0)=0、P2(1)=127、P3(2)=127、P4 用 2347910 得 513，锁定 1 为全来源；`purchase_type=2` 未在付费作独立验证。
- 6 款主样本（英/全来源 en+PT_ALL｜全语种+全来源 all+PT_ALL｜英文+Steam限定 en+PT_STEAM）：3721180 91/127/0；2347910 126/513/80；2876240 5/10/5；400220 12/13/10；463220 226/533/170；1222670 108,765/204,400/46,537。六款均满足 en+PT_STEAM ≤ en+PT_ALL ≤ all+PT_ALL，四组匿名=带 Key 读数差 0。1222670 en+PT_ALL 108,765 与 Step 0 商店页 English Reviews 108,849 仅差 −84（−0.077%），说明 Step 0「新接口全部偏低」主要是旧扁平参数错配；免费作 3721180 与 2347910 的 all+PT_ALL 分别等于昨日商店 All Reviews 127 与 513。
- 未验证关键项：当日 6 款商店静态摘要提取 0/6（E 的解析选择器先用 `//div` 漏掉 `<a class="user_reviews_summary_row">`，采集后原地改 `matrix.py` 未重跑；须按 R 备注补抓同日摘要并留 `data-tooltip-html`/短节选）；463220 all+PT_ALL=533 比 Step 0 静态 All Reviews 389 高 144（+37.02%）待核；严格 80–120 临界新样本未命中（6 款抽查均在外）；枚举 2、跨时段缓存、行级标签能否严格证明服务端 AND 未证。报告结论档位按冻结规则保守判「需降级或人工核验」。
- 搜索轻量核查：S1 `tags=10235,91114` total 981、行级双标签命中 28/100；S2 加 `filter=topsellers` total 65、命中 15/65、前 10 与 S1 重合 8；S3 `tags=97376,4747&filter=topsellers` total 70、命中 8/70；S4 汉服 `l=schinese&cc=cn` total 41 vs S5 `l=english&cc=us` total 36，整页交集 36、中文多 5；行级标签可能仅子集，严格 AND 语义待证。
- R 复核对报告与证据核对结论 pass_with_notes，4 项非阻断备注：① `_scratch/B0/b0_summary.json` 两处中文字段问号乱码（数值字段完好，后续汇总必须由脚本内 UTF-8 写入）；② 当日静态摘要 0/6 因选择器与事后改脚本未重跑；③ 临界补样未剔除主样本 2876240 浪费 1 个名额；④ 第八节未把第五六节限制收拢、第七节过滤顺序需明确交用户拍板。

## 用户 2026-12-17 已定事项

- 工作线 `skill-dev`；配置与人审表采用做法甲（TOML + 自审 HTML/CSV，零第三方依赖）；已为 Python 3.15.2 安装 `lxml 6.2.1`、`PyYAML 6.0.5`、`openpyxl 3.1.5`，B0 起改用 3.15.2；3.12.14 仅作对照。
- 成人内容：同意分级隔离做法，但**不要剔除成人游戏**（保留在数据存储中，用标记与视图隔离/高亮，不从数据库或候选总表删除）。
- 数据库以方便数据存储与后续数据分析为最高优先级（SQLite 等关系库优先候选），保留一份人类可读副本即可；阶段一规格按此定内部主存储与阅读副本。
- 宽标签按建议做法甲：Otome 全量，Shop Keeper/Job Simulator 分段冷却尝试全量，Life Sim/Cozy/Character Customization 用交集+抽样；开启 6–8 个中文词轻量对照。
- 过滤顺序（先评论门槛还是先 appdetails）待 B0 结果后再判断。

## 未决

- 是否先做一次极小补抓：对 6 款主样本用修复后的 `//*` 选择器重抓同日商店静态摘要（重点 463220、1222670），并补 80–120 临界样本，以消除 B0 唯一关键缺口；之后锁定阶段一规格。
- 「先取英文评论门槛再拉 appdetails 验型」还是原顺序，待用户结合 B0（含补抓）拍板。
- 阶段一规格、固定输入验收样张、批次划分与项目基线待起草报签；最终对外表形态保持开放。
- GitHub 仓库已接入：`origin` 指向 `https://github.com/Hayasui/searchlight-division.git`，远端初始提交 `d58724a`（MIT LICENSE）已作为基线，本地 `main` 线性 rebase 后 9 笔本地提交重放并推送到 `origin/main`，远端 `main` 与本地同为 `17c9171`，上游跟踪已设；后续批次按正规 Git 流程用分支/批次提交并通过 PR 或验收后合入，禁止 `git clean -fdx`/`git reset --hard` 误删受保护证据与 Key 文件。
