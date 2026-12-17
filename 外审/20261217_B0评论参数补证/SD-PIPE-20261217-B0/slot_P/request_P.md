# 求援件：SD-PIPE-20261217-B0 槽位 P 只读规划（A 路线，Step 0 评论接口参数补证 B0）

## 本轮身份与边界

- 任务 ID：`SD-PIPE-20261217-B0`；任务修订：1；批次：2026-12-17 B0 评论接口参数补证；槽位：P（规划）。
- 请求模型与档位：Neon `high`（Antigravity，只读外审通道；新线程，不复用旧会话）。
- 你只产出规划建议，供 DSH 审阅并冻结为授权施工单；规划是建议，不是授权，不得声称已授权。
- 只读：不修改任何文件，不执行任何命令；回执用中文、结论先行；禁止输出结案判词字段。

## 背景与上游依据

- 用户 2026-12-17 指示：用佩斯利公园路径 A（新会话）执行 B0 评论接口参数补证。
- 你 2026-12-17 的管线需求回执（`Searchlight Division/外审/20261217_管线搭建规划_Neon/receipt_Neon_管线搭建需求_20261217.md`，特别是总体结论、3.1 节、第四节 B0 行、8 节待裁 1 与 9 节 W1/W3）指出：Step 0 探针 3 调 `IUserReviewsService/GetAppReviews/v1/` 时可能用错了参数名与类型（应为 `input_json` 载体、`languages` 数组、`purchase_type`/`review_type`/`filter` 为 int32 枚举、`num_per_page=1`），导致 5/5 偏低；商店静态页低评区间只显全语种 `All Reviews`。需要先跑 5–10 分钟 B0 补证核对正确参数，再签阶段一规格。
- 项目仓库：`C:\Agent\UR\Searchlight Division`，当前干净基线 `5e24413`。Step 0 实测记录与 `_scratch\Step0\` 原始证据为只读输入，不得改写；`Reference Tools\Steam API Key.txt`（32 字节）只可在请求时读入内存，不得打印或写入任何文件/日志/报告。
- 用户已同意做法甲（TOML 配置 + 自审 HTML/CSV、允许必要时安装 PyYAML/openpyxl），并已同意先执行 B0；用户同意成人分级但明确「不要剔除成人游戏」（仅作后续规格约束，B0 不涉及）。用户询问为何此前用 Python 3.12；管家已在 Python 3.15.2（`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe`，`py -3.15`）安装 `lxml 6.2.1`、`PyYAML 6.0.5`、`openpyxl 3.1.5`，B0 与本后续管线优先使用该 3.15.2 解释器（DSH 内置 3.12.14 仍有 lxml/openpyxl/pandas 可作回退；所有脚本须与 3.15.2 兼容）。

## 给 E 槽的任务目标（供你规划）

在项目仓库内完成 B0 评论接口参数补证，产物为 `过程记录\B0_评论接口参数补证_20261217.md` 与 `_scratch\B0\` 下的脚本、汇总 JSON、脱敏原始节选。允许写入范围仅：`过程记录\B0_评论接口参数补证_20261217.md` 与 `_scratch\B0\`（已被 `.gitignore` 覆盖）；其他文件一律只读，禁止写治理文件、Project Background、Reference Tools、外审、_tmp，禁止 git 提交/reset/clean。

B0 核心内容（以你回执 3.1 与 B0 行为准，请你给出精确参数与步骤）：

1. **正确 `input_json` 形态重测新评论接口**：对 6 款样本（3721180、2347910、2876240、400220、463220、1222670；若能从公开搜索很快补到 1–2 款 80–120 评区间样本则一并加测，找不到如实记缺口）分别请求 `https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?input_json=...`（或你检索到的官方实际形态），至少覆盖：
   - `languages=["english"], purchase_type=1`（All 含免费与外部激活码）；
   - `languages=["all"], purchase_type=1`；
   - `languages=["english"], purchase_type=0`（默认仅 Steam 付费）作对照；
   - 固定 `review_type=All`（或你确认的整数/字符串枚举）、`filter` 默认、`filter_offtopic_activity=true`、`num_per_page=1`（只取摘要最小响应，响应内 `reviews` 正文落盘前强制剥离，仅记 `reviews_returned_count`）；匿名与带单 Key（从 Key 文件读取，脱敏）各测必要组合，避免无谓重复。若首批参数仍报 400/异常，按你规划做有限受控探测（最多几次）并如实记录。
2. **对账与判读**：将各组合读数与 Step 0 商店静态页基准逐款对照（注意商店静态页有 `All Reviews` 与 `English Reviews` 口径区别；1222670 页面明示 English Reviews 108,849；其他 5 款当时页面为 All Reviews），记录每款各字段 `query_summary.total_reviews/num_reviews/total_matching/day_range_used` 等实测响应。给出 B0 结论：新接口在正确参数下是否与商店基准吻合、能否作为英文评论数默认主源、`purchase_type=0/1` 差异、是否还保留异常/备查双源开关、过滤顺序（先评论门槛后 appdetails）是否可定；任何未验证或偏差如实列明，不编造。
3. **顺手轻量核查**（纳入 B0 但控请求量，总计 4–8 次以内）：核查 `search/results/?tags=<id1>,<id2>&category1=998&l=english&cc=us&start=0&count=100&infinite=1` 标签交集是否为 AND 且与 `filter=topsellers` 联用是否兼容、`l=schinese&cc=cn` 搜「汉服」是否返回可用结果；如某项不兼容或失败如实记，不阻塞 B0 主结论。
4. **运行环境记录**：在报告文首记 Python 3.15.2 版本及 `lxml`/`PyYAML`/`openpyxl` 可导入版本（管家已装好，可直接验证），并注明本机 3.12.14 仅作对照不需要安装。
5. **报告要求**：中文、结论先行；至少含文首元数据（日期、解释器版本、基线提交 `5e24413`、总请求数、耗时、无 Key 值声明）、探针目标与样本表、参数对照矩阵、逐款对账表（含 Step 0 旧读数与本次正确读数）、字段语义核实、限流/错误状态、额外核查结果、B0 结论与对阶段一规格的建议、未验证项/缺口/证据索引。报告中不得出现 `[待填写]`、`TODO`、`TBD`、`FIXME`；不得含 Key 原文或 `key=` 原值；评论正文不得落盘。
6. **时间与预算**：E 槽 worker 硬上限 900 秒；B0 全流程预计 ≤450 秒、只读请求 35–50 次左右；遇持续 429/403、连续两次网络失败、参数连续受阻或接近 600 秒时按规划停下记卡点并以已得数据成稿；不无限重试，不编造。

## 请给出的规划建议

1. 精确的请求构造（`input_json` 编码、字段名/类型/枚举值、`num_per_page=1`、`filter_offtopic_activity`、匿名与带 Key 组合、请求头与超时）以及按什么顺序跑；如需先做 1–2 次形状探测，写明停止上限与判读。
2. 样本清单与补样规则（6 款主样本 + 可选 80–120 评区间样本的公开搜索筛选办法、抽查上限与缺口记录）。
3. 脚本与证据落点：`_scratch\B0\` 下脚本名、汇总 JSON 名、`raw\` 脱敏节选命名、请求数与耗时统计方法；如何强制剥离评论正文与凭据脱敏。
4. 实测记录章节与表头字段、B0 结论的判读规则（何种读数判「可用/需降级或人工核验/受阻」）。
5. 冻结验收检查草案：2–4 条可在 `C:\Agent\UR\Searchlight Division` 原样重跑的检查（命令、预期退出码、预期 stdout 摘要、evidence_ref），至少覆盖产物存在且含完整对账与结论、零凭据泄露/无评论正文、原始证据清单哈希匹配、仓库写界仅新增报告；若需宿主预置只读校验脚本，请说明脚本逻辑与固定输出文本（不要建议占位命令）。
6. 风险、停止条件、回滚方式与交给 R 槽复核的交接要点（产物路径/SHA-256、证据清单、检查读数、残留缺口）。

## 附件索引（随件附上）

- `Searchlight Division/外审/20261217_管线搭建规划_Neon/receipt_Neon_管线搭建需求_20261217.md`
- `Searchlight Division/过程记录/Step0_接口与数据源探针实测_20261216.md`
- `Searchlight Division/过程记录/Step0_子代理施工单_20261216.md`
- `Searchlight Division/_scratch/Step0/probe_3_reviews.py`（如需核对旧探针参数错配位置）
