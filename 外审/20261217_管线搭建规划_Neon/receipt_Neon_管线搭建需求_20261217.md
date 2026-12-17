## 总体结论（结论先行）

本回执为只读规划建议，供 DSH 审阅并冻结为路线 A 授权施工单，不构成施工授权，也不含结案判词。

[需求清单_Neon_管线搭建_20261217_草稿.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L1-L137) 的业务目标、探索边界与需求拆解整体成立，可作为阶段一规格的蓝本。但结合本地源码、Step 0 实测记录与 2026-12-17 主动检索 Steamworks 官方文档的结果，我在动手建管线前发现 **1 处直接改写采集路线的核心根因** 和 **6 处必须先拍板或修正的工程缺口**：

1. **Q1 评论计数根因定位（最关键，直接推翻 Step 0 的静态页主源建议）**：Step 0 探针 3 调 `IUserReviewsService/GetAppReviews/v1/` 出现 5/5 偏低且语言/购买来源参数不生效（[Step0_接口与数据源探针实测_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L116-L136)），根因在 [probe_3_reviews.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_reviews.py#L77-L84) 传错了参数名与类型——新接口语言字段是复数数组 `languages`（非单数 `language`），`purchase_type`/`review_type`/`filter` 是 `int32` 枚举（非旧版字符串，且标准载体为 `input_json`），`num_per_page=0` 会退回默认 20。因参数名与类型错配，请求静默退回默认 `languages=["english"]` + `purchase_type=0`（仅 Steam 付费购买），从而漏掉了免费作（如 3721180 报 0）与外部激活码评论；同时 Steam 商店页仅在总评论 > 2,000 且单语种 ≥ 200 时才显示 `English Reviews`，低于该阈值只显示全语种 `All Reviews`，因此**商店静态页本身在 100 评门槛附近拿不到英文评论数，不能当主门槛基准**。**行动**：必须在正式采集代码前单列一个 5–10 分钟的补证批 **B0**，用正确 `input_json`（`languages=["english"]` 与 `["all"]`、`purchase_type=1` vs `0`、`num_per_page=1`）重跑 5 款样本对账，验证通过后再锁默认计数通道。
2. **COL-01 过滤顺序与 `appdetails` 限流冲突**：[需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L94) 把 `类型/发售状态核验` 排在 `评论计数门槛` 之前，但 `appdetails` 批量多 AppID 实测 400（[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L168)）且社区实证限流约 200 次/5 分钟/IP，先验全量候选需数小时；若 B0 验证新评论接口可用，应按旧脚本 [Steam_data_collector_0611.py](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1091-L1104) 的思路**先过英文评论门槛，仅对达标及备查旁路候选调 `appdetails` 核验 `type=="game"` 与 `coming_soon==false`**，可把 `appdetails` 请求量压降 5–10 倍。
3. **配置与人审表格式和零第三方依赖要求冲突**：[需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L72)、[L112-L113](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L112-L113) 一面要求优先只用 Python 3.12 标准库与 `lxml`，一面规划 `topics/fashion.yaml` 与 `review.xlsx`。Python 3.12 标准库自带 `tomllib`/`json` 但无 `PyYAML` 与 `openpyxl`（运行时是否已装 `〔待核〕`）。建议配置改用原生零依赖的 `topics/fashion.toml`，人审表用 `CSV + 自包含 HTML（直接嵌头图与按需前 4 张截图缩略图）`。
4. **代码建设与「时尚」全量采集必须解耦，且 `.gitignore` 必须补 `cache/` 与 `runs/`**：路线 A 单 E 槽硬上限 900 秒且启动前强检工作树干净（[佩斯利公园_受控路线操作单.md](file:///C:/Agent/UR/_工作台/说明/佩斯利公园_受控路线操作单.md#L86-L96)）。全量「时尚」采集不可塞进 E 槽；同时当前 `.gitignore` 仅覆 `_tmp/`、`_scratch/` 等（[需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L63)），未忽略 `cache/` 与 `runs/`，若不先补齐，采集一旦落盘就会卡死后续任何 E 槽施工。
5. **宽标签排序与 XPath 细节存在隐坑**：Steam 搜索 `sort_by=Reviews_DESC` 按好评率而非评论量排序且会隐藏低样本项，不能拿来给大宽标签做「按评论量抽样」；Step 0 的 [steam_helpers.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/steam_helpers.py#L121-L128) 第 4–6 层 XPath 偏离了旧脚本 [Steam_data_collector_0611.py](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L601-L674) 始终限定 `a.app_tag` 且剔除 `+` 按钮的语义，可能误抓页面杂项链接，重写 `steam_client.py` 时须纠正。
6. **四项业务细则需在阶段一规格签字前补清**：成人内容隔离是否只隔 `content_descriptors.ids` 含 `3`（或 `3/4`）而不误杀仅含 `5` 的普通换装作（如探针 2 样本 3721180）；抢先体验（Early Access）算不算已发售；「同系列留最高」如何给 `series_key`；以及 CSV 面对 Windows Excel 时的 UTF-8 无 BOM / 带 BOM 边界。

---

## 一、需求理解、范围确认与缺口清单

### 1.1 范围确认与需求编号覆盖

按 [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L41-L50) 与 [项目背景_Steam题材挖掘_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/项目背景_Steam题材挖掘_20261216.md#L24-L40)，本项目定位为 `skill-dev` 工作线，首要是交付一套换一级题材只需改配置与提示词即可复用的 Steam PC 题材挖掘工具，再以「时尚」宽口径跑试点。核心硬线全部保留：只做 Steam PC 本体游戏、移除 2010 年限只排未发售、英文评论数 ≥ 100（99 不过、100 过，失败与信息不足独立成态不记 0）、评论正文默认不抓不落盘、成人内容标记隔离、内部保留三层标签与稳定 `topic_id` 而对外视图可配置、不改 `C:\Agent\UR\调研skill调整` 看板源也不共享 schema、不采用 `torpadeka/steam-games-dataset` 公开快照。

下文方案逐条覆盖全部 24 项功能需求（`CFG-01..03`、`NET-01..04`、`RCL-01..06`、`COL-01..05`、`EXT-01..04`、`CLU-01..02`、`DIS-01`、`OPS-01..02`、`TEST-01..02`）。

### 1.2 发现的需求冲突与规格缺口（均附原文位置）

| 序号 | 冲突或缺口 | 涉及文件与行号 | 影响与处理建议 |
|---|---|---|---|
| G1 | **评论口径未闭环且 Step 0 结论受参数错配误导** | [probe_3_reviews.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_reviews.py#L77-L84)、[L503-L513](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_reviews.py#L503-L513)；[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L116-L136)、[L220](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L220) | 误传 `language` 单数与字符串 `purchase_type="all"` 导致新接口退回「英文 + 仅 Steam 付费」，且 `<2,000` 评论的商店静态页只显全语种 `All Reviews`。须前置 **B0** 补证批验证 `input_json` 正确参数。 |
| G2 | **COL-01 执行顺序与 `appdetails` 200 次/5 分钟限流冲突** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L94)；[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L168) | 先拉全量 `appdetails` 验型再过百评门槛会浪费 80%–90% 稀缺配额。待 B0 证实新评论接口后，改为「去重→英文评论门槛→达标与备查池拉 `appdetails` 验 `type==game` 且 `coming_soon==false`＋拉商店页标签」。 |
| G3 | **YAML/XLSX 规划与「纯标准库 + `lxml`」约束冲突** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L63)、[L72](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L72)、[L112-L113](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L112-L113) | Python 3.12 标准库内置 `tomllib` 不含 `PyYAML`/`openpyxl`（`〔待核〕` 运行时是否预装）。建议改用 `topics/fashion.toml` 与 `review.html` + `review.csv`，零新增依赖。 |
| G4 | **UTF-8 无 BOM 与 Windows Excel 双击 CSV 乱码冲突** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L112-L113) | 内部数据与明细表严格 UTF-8 无 BOM；给人类双击的 Excel CSV 如不带 BOM 在中文 Windows 会乱码。建议人审首选自包含 HTML，Excel CSV 提供显式 `--excel-bom` 开关（默认无 BOM）。 |
| G5 | **成人内容隔离阈值未定义，易误杀 `ids:[5]` 换装游戏** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L50)、[L90](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L90)；[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L64-L65) | Steam `content_descriptors.ids` 中 `3`=Adult Only Sexual Content、`4`=Frequent Nudity/Sexual、`5`=General Mature。探针 2 的免费换装作 3721180 仅带 `ids:[5]`，若按「非空即隔离」会被误踢。需明确分级隔离口径。 |
| G6 | **抢先体验（Early Access）归属与日期不可解析处理未明** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L50)、[L90](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L90)；[Steam_data_collector_0611.py](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1138-L1148) | 抢先体验 `coming_soon` 为 `false` 但 `genres` 含 `"Early Access"`；旧脚本日期解析失败就直接跳过游戏。建议以 `release_date.coming_soon is True` 为唯一未发售排除线，Early Access 默认纳入并留标志位。 |
| G7 | **「同系列留最高」缺少客观 `series_key` 来源** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L115)；[项目背景](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/项目背景_Steam题材挖掘_20261216.md#L97) | `appdetails` 无可靠系列 ID。不可靠标题前缀硬猜，应在 `facets.jsonl` 与人工覆盖文件 `overrides.json` 中提供可选 `series_key`（默认空不合并）及例外开关 `keep_in_series`。 |
| G8 | **Step 0 `steam_helpers.py` 后三层 XPath 存在误抓风险** | [steam_helpers.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/steam_helpers.py#L121-L128) vs [Steam_data_collector_0611.py](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L601-L674) | `steam_helpers.py` 第 1 层未过滤 `+` 按钮，第 4–6 层放宽到 `game_area_details_specs` 与 `blocks` 下任意链接，会混入平台特性与杂项链接。须按旧脚本语义严格限定 `a.app_tag` 并滤 `+`。 |
| G9 | **`.gitignore` 尚未覆盖 `cache/` 与 `runs/`** | [需求清单](file:///C:/Agent/UR/Searchlight%20Division/过程记录/需求清单_Neon_管线搭建_20261217_草稿.md#L63)；[佩斯利公园_受控路线操作单.md](file:///C:/Agent/UR/_工作台/说明/佩斯利公园_受控路线操作单.md#L86-L96) | 若运行产物未进 `.gitignore`，一旦跑采集就会让仓库变脏，阻断后续路线 A 迭代施工。须在 B1 首并补入 `.gitignore`。 |

---

## 二、管线总体方案与旧脚本取舍（回应 Q7）

### 2.1 目录结构与模块划分

沿用 [项目背景](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/项目背景_Steam题材挖掘_20261216.md#L105-L115) 与 [astra 意见](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/%23%20Steam%20PC%20游戏题材挖掘管线｜astra独立咨询意见.md#L744-L770) 的双入口轻量结构，保持根目录只有两个 CLI 入口，内部模块按职责拆清、避免单文件膨胀，所有测试与夹具归入 `tests/`：

```text
C:\Agent\UR\Searchlight Division\
├─ collect.py                   # CLI 入口 1：召回、去重、评论门槛、详情与商店页标签、单款测试、反向扩搜
├─ discover.py                  # CLI 入口 2：模型输出校验、原文核验、三层归纳汇总、人工覆盖应用、代表作排序与多视图导出
├─ src/                         # 内部包（零第三方依赖，仅 Python 3.12 标准库 + lxml）
│  ├─ __init__.py
│  ├─ config.py                 # TOML/JSON 主题配置加载、schema 校验、配置快照固化
│  ├─ steam_client.py           # 统一 HTTP/限速/退避/脱敏/缓存/评论适配层/appdetails/商店页标签与静态摘要解析
│  ├─ recall.py                 # 关键词搜索、宽标签策略分页（含交集/抽样/断点续跑）、中文对照、可选相似推荐、候选去重与来源聚合
│  ├─ collector.py              # 采集编排：门槛筛查、跨语种备查旁路、详情与标签补全、成人/未发售/类型判定、games.jsonl 落盘
│  ├─ validator.py              # facets.jsonl / topics.jsonl schema 校验、原文片段归一化存在性检查、引用完整性与重复检查
│  ├─ overrides.py              # 人工覆盖层（定名、合并、拆分、假阳性剔除、series_key 与例外标记），保证模型重跑不覆盖
│  └─ exporter.py               # 代表作两档桶排序、跨题材频次统计、证据明细 CSV、人审 HTML/CSV、三层内部表与可配置宽表导出
├─ topics/
│  └─ fashion.toml              # 时尚一级题材配置（词族与噪声级别、宽标签策略、中文对照词、导出视图配置；默认零依赖 TOML）
├─ prompts/
│  ├─ extract.md                # 单款切面提炼提示词（四档地位 + 五格脚手架 + 原文片段硬约束 + JSONL schema）
│  └─ consolidate.md            # 三层归纳提示词（L1/L2/L3 + 拆合标准 + 独苗保留 + 反向扩搜新词提议 + JSONL schema）
├─ tests/
│  ├─ fixtures/                 # 固定输入离线夹具（HTML/JSON 响应样张、3 条阶段一验收样张输入与预期输出）
│  ├─ test_steam_client.py      # 缓存键、脱敏、评论 99/100 与失败状态、a.app_tag XPath、成人与未发售判定
│  ├─ test_recall.py            # 分页去重、跨页重复、空页/429 断点续跑、来源保留、反向扩搜轮次合并
│  ├─ test_discover.py          # 原文存在性校验、代表作两档桶排序、同系列去重、人工覆盖不丢、可配置导出
│  └─ test_acceptance.py        # 阶段一 3 条固定输入验收样张总脚本（离线可复跑）
├─ cache/                       # 跨题材共享缓存（.gitignore 忽略）
└─ runs/                        # 每次运行产物 runs/<topic>_<YYYYMMDD>/（.gitignore 忽略；阶段定稿再按需抄进交付目录）
```

### 2.2 模块职责与依赖方向

依赖严格单向无环：
- `config.py` 无内部依赖；只读 `topics/*.toml`（若后续批准 `PyYAML` 可扩展兼容 `.yaml`）。
- `steam_client.py` 依赖 `config.py`，是唯一发出外部网络请求的模块，供 `recall.py`、`collector.py` 调用；所有 HTML 解析封装在此处用 `lxml.html` 原生 XPath 完成。
- `recall.py` 与 `collector.py` 仅依赖 `config.py` 与 `steam_client.py`，由 `collect.py` 编排子命令；绝不引入模型或导出逻辑。
- `validator.py`、`overrides.py`、`exporter.py` 均纯离线、零网络依赖，只读写 `runs/<run_id>/` 下的 JSONL/JSON/CSV/HTML，由 `discover.py` 编排。

配置驱动方式（`CFG-01`、`CFG-02`）：代码中不得出现任何「时尚」硬编码词或标签 ID。换新一级题材（如「美食」「探案」）时，只需新增 `topics/<topic>.toml`（填一级题材名、宽口径说明、英文词族、宽标签 ID 与策略、可选中文词、扩搜词、视图列配置），提示词模板以占位符 `{primary_topic}` 与 `{scope_note}` 渲染即可全线复用，并直接共享 `cache/appdetails/` 与 `cache/reviews/`。

### 2.3 旧论文脚本取舍明细（回应 Q7）

对照 [Steam_data_collector_0611.py](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1-L2173) 逐项核实，旧脚本保持只读留档，新工程只吸收思路、全新编写：

| 类别 | 旧脚本位置 | 处置方式 | 具体理由 |
|---|---|---|---|
| **复用思路（重写）** | `get_store_page_tags` 6 层 `a.app_tag` 回退与 `+` 剔除（[L601-L674](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L601-L674)） | 改用 `lxml.html` 原生 XPath 重写，保留年龄门 Cookie 尝试并补登录墙检测 | 旧版依赖 `BeautifulSoup` 且无缓存、遇登录墙返空数组冒充成功；重写后加缓存、记录命中层、登录墙独立记 `age_gate_login_wall` 状态。 |
| **复用思路（重写）** | 指数退避与 429 降速（[L266-L315](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L266-L315)） | 重写为按通道独立限速器 + `Retry-After` 优先 + 连续两次失败即停 | 旧版遇 429 只睡 2 秒并靠多 Key 轮换硬撞，不符合公开页礼貌限流与停机要求。 |
| **复用思路（简化）** | `parse_steam_date`（[L318-L354](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L318-L354)） | 简化保留常见英文日期规范化 | 仅作辅助展示；**不继承** [L1141](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1141)「解析不出日期就跳过游戏」的逻辑，未发售仅以 `release_date.coming_soon` 判。 |
| **复用思路（重写）** | 单款测试 `--app-id`（[L2034](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L2034)、[L2074-L2112](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L2074-L2112)）与断点续跑 | 保留 `collect.py inspect --appid <id>` 诊断命令与 JSON 检查点续跑 | 弃用旧版 `pickle`（[L1615-L1616](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1615-L1616)）改用原子写盘的 UTF-8 JSON 检查点与追加写 JSONL，可读可审计。 |
| **复用顺序思路** | 先查评论门槛再查 `appdetails`（[L1091-L1104](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1091-L1104)） | 经 B0 验证新评论接口后采用 | 保护稀缺的 `appdetails` 200 次/5 分钟配额。 |
| **明确不继承（缺陷）** | `cached_api_request` 5 参数缓存键（[L212-L229](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L212-L229)） | 彻底抛弃 | 遗漏搜索词、页码、标签、排序、购买来源等，必然串缓存；另硬插全局 `key`（[L256](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L256)）会污染公开商店端点。 |
| **明确不继承（缺陷）** | `categories` 混入 `user_tags`（[L1156-L1184](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1156-L1184)）与 `get_store_page_tags` 重复无缓存调用（[L708](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L708)、[L1172](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1172)） | 彻底抛弃 | 强制分开存 `categories`、`genres`、`store_tags`（及降级来源 `search_tagids_tags`），商店页响应统一走缓存。 |
| **明确不继承（缺陷）** | `get_review_summary` 旧接口 `/appreviews/`、未传 `purchase_type`、失败返 0（[L801-L825](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L801-L825)） | 彻底抛弃 | 旧接口 2026-10-22 已下线 302 回首页；失败返 0 违反硬线，改独立 `status` 与 `error_state`。 |
| **明确不继承（缺陷）** | `check_app_relationship` 接口失败当游戏放行（[L739-L743](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L739-L743)）、硬编码必须含单多人标签（[L1188-L1195](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1188-L1195)）、2010 年门槛（[L1146](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1146)） | 彻底抛弃 | 失败应标 `detail_failed` 进重试队列；不设单多人标签硬门槛；只排未发售。 |
| **明确不继承（冗余）** | `GetAppList/v2` 全量拉取（[L776-L798](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L776-L798)）、多 Key 轮换（[L19-L23](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L19-L23)、[L89-L183](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L89-L183)）、在线人数、定价、好评率、全局状态与 `ThreadPoolExecutor` 锁写 CSV、R/Feather/RDS 输出（[L494-L559](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L494-L559)、[L1372-L1606](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L1372-L1606)） | 彻底抛弃 | 避免多线程触发 Steam IP 级 429 与 CSV 写损坏；改为单线程受控限速＋追加 JSONL。 |

---

## 三、关键设计专章

### 3.1 评论计数与英文百评门槛的可信口径（回应 Q1）

**问题本质**：Step 0 实测显示旧 `/appreviews/{appid}` 已下线（302 回首页），新接口 `IUserReviewsService/GetAppReviews/v1/` 稳定返回 200 但 `total_reviews` 5/5 低于商店静态页且参数诊断「看似不敏感」（[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L116-L136)）。

**外部检索揭示的机制**（详见第九节检索记录）：
1. Steam 已于 2026-10-22 正式退役旧 `/appreviews/{appid}`，迁移至 `https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/`。
2. 新接口标准参数载体为 `input_json`（JSON 序列化后 URL 编码），其字段定义与旧接口有 4 处不兼容：
   - 语言参数名是 **`languages`**（`string[]`，如 `["english"]`、`["all"]`，缺省默认英文），不是旧版单数 `language`。
   - 购买来源 **`purchase_type`** 是 `int32` 枚举（`EUserReviewsPurchaseType`：`0`=`Steam` 仅 Steam 付费购买［默认］，`1`=`All` 全部来源含免费与外部激活码，`2`=`NonSteamPurchase` 仅外部激活码）；免费游戏若沿用默认 `0` 会丢掉绝大部分甚至全部评论（正好解释 3721180 报 0、2347910 报 80 对 513、1222670 报 46,531 对 108,849）。
   - `review_type`（`EUserReviewsReviewType`：默认 `All`；汇总 `query_summary.total_reviews` 仅在首页且 `review_type=All` 时返回）与 `filter`（`EUserReviewsAppReviewsFilter`：`0`=Helpful［默认，受 `day_range` 滑窗影响 `total_matching`］，`1`=Recent，`2`=Updated）均为枚举；`filter_offtopic_activity` 默认 `true`（与商店页默认异常评价过滤一致）。
   - `num_per_page` 为 `uint32`（默认 20，最大 100），传 `0` 退回默认 20；传 `1` 即可将单次响应体压到最小（落盘前仍强制剥离 `reviews` 数组，不存正文）。
3. Steam 商店网页现行「分语言评价分数」规则：只有当游戏总公开评论 **> 2,000** 且某语种 **≥ 200** 时，商店页顶栏才显示 `English Reviews`；**低于该阈值时商店页只显示全语种 `All Reviews`**。因此 2876240（9）、400220（11）、463220（389）的静态 HTML 本来就不是英文评论数，不能用静态页直接判定 99/100 英文门槛。

**可施工的三层方案对比与倾向**：
- **方案甲（推荐）：先跑一次 5–10 分钟的定向补证批 B0，核对正确 `input_json` 参数下的新接口读数，对账通过后锁定新接口为主源、静态页为高评/异常抽核旁路。**
  - B0 实测内容：沿用探针 3 的 5 款样本外加免费作 3721180，用 `input_json` 分别跑 `languages=["english"], purchase_type=1`、`languages=["all"], purchase_type=1`、`languages=["english"], purchase_type=0`、`filter=1`、`num_per_page=1`、`filter_offtopic_activity=true`。验收预期：① 3721180 与 2347910 在 `purchase_type=1` 下不再为 0/偏低；② `languages=["all"], purchase_type=1` 与 2876240/400220/463220/2347910/3721180 的商店静态 `All Reviews` 基本吻合（允许受异常评价过滤或时差导致的极小差异）；③ `languages=["english"], purchase_type=1` 与 1222670 的商店静态 `English Reviews`（108,849 附近）吻合；④ 同时顺手再从 `fashion` 搜索中后段找 1–2 款落在 80–120 区间的样本补齐临界观测。
  - 代价：多花 1 次极轻的只读补证（约 35–45 次请求，≤ 3 分钟）。收益：彻底解开 Q1 谜团，拿到准确、纯英文、全购买来源且高速（~60–120 次/分稳定）的官方接口，无需为几千个候选逐一抓商店页 HTML。
- **方案乙（保底降级）：若 B0 实测证实新接口即使传正确 `input_json` 仍与商店基准出现不可解释的大幅偏差**，则 `ReviewCountAdapter` 保留双来源记录（`new_api_en_all` + `store_static_summary`），对「新接口 < 100 但静态页 ≥ 100」的灰区样本标 `review_threshold_ambiguous` 并交人工或浏览器交互核验，**绝不拿全语种静态页冒充英文评论数，也不拿未验证偏低的新接口读数直接一刀切拒收**。

**适配器硬约束（`COL-03`、`COL-04`）**：
- 单一接口 `SteamClient.fetch_review_counts(appid, mode=...)`，输出固定结构：
  - `english_reviews`（int | None）、`english_positive`、`english_negative`
  - `all_lang_reviews`（int | None，可选开关：仅对英文 30–99 的候选再查一次 `languages=["all"]` 支撑 `COL-04` 跨语种备查旁路，不浪费额外请求）
  - `threshold_decision`：`pass`（`>=100`）| `fail`（`<100`）| `bypass_multilang`（英文 30–99 且全语种 ≥ 300，仅入备查不进主池）| `unverified_error`（请求/解析失败）| `ambiguous_needs_check`（双源口径冲突时）
  - `sources` 数组：逐条记 `source_name`、`caliber_tag`（如 `iuserreviews_v1_en_purchase_all_offtopic_filtered`）、`total`、`positive`、`negative`、`field_name`、`raw_summary_text`、`fetched_at`、`http_status`、`error_state`。
- 严格执行：`99` → `fail`，`100` → `pass`，任何非 `ok` 状态一律 `unverified_error` 进重试队列，**绝不填 0**；响应进内存后立即丢弃 `reviews` 数组，只留 `reviews_returned_count`。

### 3.2 限速、退避与断点续跑（`NET-01`、`NET-03`）

按 Steam 实测与外部检索的通道差异，分通道独立配令牌/节流器，绝不共享一个拍脑袋间隔：

| 通道 | 端点 | 已知限流特征 | 默认保守间隔 | 遇 429/403 策略 | 连续失败停机线 |
|---|---|---|---|---|---|
| `tags_table` | `tagdata/populartags/english` | 单次全表，可长缓存（7 天） | 1.0s | 退避 30s 试 1 次 | 连败 2 次即停 |
| `search` | `store.steampowered.com/search/results/` | Step 0 实测约 30 次连续 0.65s 请求后 429，无 `Retry-After` | **1.5s**（长分页可配 2.0–2.5s，每 20 页自动冷却 15s） | 优先守 `Retry-After`；无则 **60s → 180s** 最多重试 2 次；仍 429 立即停该通道并存断点 | 同页连败 2 次即停并标卡点 |
| `reviews_api` | `api.steampowered.com/IUserReviewsService/GetAppReviews/v1/` | Step 0 实测 0.2s×30 次未限流；Web API 官方日限 100,000 次（带 Key） | **0.8s**（匿名默认；带 Key 开关可配 0.5s，不宣称更稳） | 优先 `Retry-After`；无则 30s → 90s 最多重试 2 次 | 同 AppID 连败 2 次记 `unverified_error`；通道连续 3 个 AppID 429 即停 |
| `appdetails` | `store.steampowered.com/api/appdetails` | 社区实证 ~200 次/5 分钟/IP，不支持批量多 AppID | **1.6s**（严控 ≤ 37 次/分、≤ 185 次/5 分钟） | 优先 `Retry-After`；无则 **120s → 300s** 最多重试 2 次 | 通道连续 2 次 429 立即停并存断点 |
| `store_page` | `store.steampowered.com/app/{appid}/` | 商店 HTML 抗爬较严 | **2.0s** | 同 `appdetails` | 同上；302 进 `/agecheck/` 或 `/login/` 属受阻而非重试错误，不重试直接标 `age_gate_login_wall` |

**断点续跑设计**：
- 搜索/标签分页检查点落在 `runs/<run_id>/checkpoints/recall_state.json`（原子写盘：先写 `.tmp` 再 `os.replace`），记录每个 `source_id` 的 `completed_pages`、`next_start`、`seen_appids_in_source`、`stop_reason`、`total_count_seen`、`status`（`done`/`paused_rate_limit`/`error`）。重跑直接跳过 `done` 来源，从 `next_start` 续翻，不重复请求已完成页。
- 评论门槛与详情采集以 `runs/<run_id>/games_raw.jsonl`（追加写 + 启动时按 AppID 合并最新成功记录）加 `cache/` 实现自然续跑：已成功且未过 TTL 的直接命中缓存，仅对未完成或上次 `unverified_error`/`detail_failed` 的 AppID 重试（支持 `--retry-errors`）。

### 3.3 完整缓存键与 AppID 共享缓存（`NET-02`、`NET-04`）

- 缓存根：`cache/`（跨一级题材共享），按端点分目录：`cache/populartags/`、`cache/search/`、`cache/reviews/`、`cache/appdetails/`、`cache/store_page/`、`cache/morelike/`。
- **规范化缓存键**：`sha256(canonical_json({endpoint, method, params_without_secret, cookie_profile}))`。其中：
  - `params_without_secret` 剔除 `key`（防泄漏与防不同 Key 击穿缓存），保留全部有效参数（`appid`、`term`、`tags`、`category1`、`start`、`count`、`sort_by`、`filter`、`l`、`cc`、`infinite`、`languages`、`purchase_type`、`review_type`、`filter_offtopic_activity`、`num_per_page`），数组与键均排序规范化。
  - `cookie_profile` 明确区分 `"none"` 与 `"age_gate_v1"`（绝不存原始 Cookie 值以外的敏感字段）。
  - AppID 级端点文件名带可读前缀 `<appid>_<hash16>.json`（附 `fetched_at`、脱敏 URL、HTTP 状态、TTL 校验字段），便于人工排障与跨题材共享；默认 TTL：`appdetails`/`store_page` 30 天、`reviews` 7 天、`search` 3 天、`populartags` 7 天（均可在配置覆盖，`--refresh` 可强制刷新）。
- **负缓存禁令**：仅 HTTP 200 且解析成功（含 `appdetails[appid].success == true`、商店页非登录墙）写入成功缓存；429/5xx/超时/解析错/登录墙只写请求日志，**绝不覆盖有效缓存，也不写成空成功结果**。
- **凭据安全（`NET-04`）**：Key 路径由环境变量 `STEAM_API_KEY_FILE` 或配置项指定（默认指向 `Reference Tools/Steam API Key.txt` 相对路径，代码不写死 Key 值），读取后仅驻留局部对象；`redact(text, secret)` 覆盖原值大小写、`[?&]key=...`、`key%3D...` 及 `input_json` 内任何 `key` 字段，所有日志、异常、缓存元数据与输出落盘前统一脱敏，单元测试必验零泄露。

### 3.4 召回来源与宽标签策略（回应 Q2，`RCL-01`–`RCL-06`）

**召回组合与顺序**：
1. **英文关键词词族（主力 1）**：配置 8 方向约 30–40 词（服饰、制作、美容、零售、展示、明星、配饰、特殊表达），每词显式标 `noise_level`（`low`/`medium`/`high`）与 `max_pages` 上限：
   - `low` 词（如 `boutique`、`tailor`、`runway`、`makeup`、`cosplay`、`stylist`、`hairdresser`、`nail salon` 等，可见量多在 50–400）：默认全量翻完（上限 10 页 = 1,000 行）。
   - `high` 词（如 `dress` 可见 1,771、`modeling`、`vintage`、`beauty`）：默认设页数上限（如 5–8 页）或拆短语/加 `category1=998`，避免把噪声大词硬翻几十页耗光 429 额度；所有配置均在 `topics/fashion.toml` 可调，非硬编码。
2. **六个实测宽标签分层策略（主力 2，直接按 Step 0 规模分层）**：
   外部检索已证实 Steam `search/results/?tags=id1,id2` 是 **AND 交集**逻辑，且 `sort_by=Reviews_DESC` 按好评率非评论量排序。因此 6 个宽标签按三档配置：

| 档位 | 宽标签（`tagid`） | Step 0 可见总量 | 首期建议策略 | 预计请求页数 | `coverage_mode` 标注 |
|---|---|---:|---|---:|---|
| 小集合 | `Otome` (31579) | 878 | **全量翻页**（每页 100，~9 页，1.5–2.0s 间隔） | ~9 页 | `full_attempted` |
| 中集合 | `Shop Keeper` (91114) | 2,479 | **分段全量＋断点续跑**（每 15 页自动休眠 30s，遇 429 存游标续跑；如仍被截断可记下界） | ~25 页 | `full_attempted` |
| 中集合 | `Job Simulator` (35079) | 2,985 | 同上（~30 页，拆两段跑，每段 ≤ 15 页） | ~30 页 | `full_attempted` |
| 大集合 | `Life Sim` (10235) | 8,007 | **不硬翻全量**；采用：① 与小中标签交集（如 `10235,91114`、`10235,35079`、`10235,4747`）；② 单标签按默认相关性取前 5 页（500 款）＋ `filter=topsellers` 前 3 页（300 款，`〔待核〕` 是否与 `tags` 兼容）＋ `sort_by=Released_DESC` 前 2 页补近一年新游 | ~15–20 页 | `intersect_and_sampled` |
| 大集合 | `Cozy` (97376) | 8,667 | **不硬翻全量**；采用：交集（`97376,91114`、`97376,4747`、`97376,10235`）＋ 单标签默认相关性前 5 页 ＋ `filter=topsellers` 前 3 页 | ~15–20 页 | `intersect_and_sampled` |
| 超大集合 | `Character Customization` (4747) | 14,722 | **不硬翻全量**（绝大部分为 RPG/动作捏脸）；采用：只做交集（`4747,10235`、`4747,97376`、`4747,91114`、`4747,35079`、`4747,31579`）＋ 单标签相关性前 5 页 | ~15–20 页 | `intersect_and_sampled` |

   - `Animation & Modeling` (872) 按 Step 0 结论明示排除出宽标签配置。
   - 全部 6 个宽标签合计约 110–135 页，按 2.0s 间隔 + 冷却约需 6–8 分钟（可拆成多段执行），彻底避开硬翻 3.8 万行导致 IP 长时间封禁的风险，同时在候选记录和 `recall_stats.json` 中显式标注 `coverage_mode`、`stop_reason` 与 `reachable_unique_lower_bound`，绝不把下界当全量。
3. **可选东方文化中文增量对照（配置开关 `enable_zh_probe=true`）**：仅用 `古风、汉服、宫廷、偶像、换装、美妆` 等 6–8 词，每词取前 1–2 页（`l=schinese&cc=cn` 或 `l=english&cc=us`，`〔待核〕` 两者中文词命中差异，建议默认 `l=schinese&cc=cn` 搜中文标题/简介，随后回英文接口验英文百评门槛）；统计相对英文来源的新增未见 AppID 与达标数，零增量即关。
4. **反向扩搜与可选一跳相似推荐（`RCL-05`）**：
   - 反向扩搜通过配置节 `[expansion.round_2]` 或独立 TOML 补丁文件输入新词（由首轮意外发现游戏人工/模型提议，例如 `thrift`、`upcycling`、`cosmetic`、`perfume`、`tattoo` 等），每条候选标记 `expansion_round`（`round_1` / `reverse_expansion` / `cross_group_check`）与触发源游戏/词来源，自动输出相对上一轮的边际新增统计。
   - 高热度单品一跳相似推荐作为可关停开关（默认关闭），候选实现优先核验 `store.steampowered.com/recommended/morelike/app/{appid}/` 或 `IStoreQueryService/MoreLikeThis/v1/`（`〔待核〕` 后者参数与匿名可用性未在 Step 0 实测，首期不将其列为必选依赖）。

### 3.5 去重、分页健壮性与来源保留（`RCL-02`、`RCL-04`、`RCL-06`）

- **分页健壮性**：使用 `infinite=1&start=<offset>&count=100` 解析 JSON 中的 `total_count` 与 `results_html`（Step 0 探针 5 已验通）；若某页返回纯 HTML 自动降级解析。停止条件四选一并如实落盘 `stop_reason`：① `empty_page`（0 行）；② `short_page`（行数 < `count` 且下一页空或到达 `total_count`）；③ `consecutive_repeat_page`（本页 AppID 集合与上一页完全相同，防无限循环）；④ `max_pages_cap` 或 `rate_limited_429`。每页在来源日志记 `page`、`start`、`rows_returned`、`new_unique_in_source`、`cross_page_duplicates`。
- **来源保留与去重**：原始页命中写入 `recall_hits.jsonl`（保留所有重复与页内名次），随后按 `appid`（字符串规范化，遇捆绑/多 ID `data-ds-appid="123,456"` 拆分或记 `bundle_multi_appid` 标明）合并成 `candidates.jsonl`。每条 `candidate` 含 `sources: [...]` 列表，永不覆盖历史来源，单条来源记录含：`source_id`、`source_type`（`keyword_en` / `wide_tag` / `tag_intersection` / `keyword_zh` / `reverse_expansion` / `cross_group_check` / `similar_one_hop`）、`query_value`、`expansion_round`、`coverage_mode`、`page`、`rank_in_page`、`global_rank`、`visible_total_count`、`fetched_at`；同时顺手提取搜索行自带的 `search_tagids`（`data-ds-tagids` 解析为整数数组），作为商店页遇年龄门登录墙时的有标注降级标签备用。
- **主体过滤与标记（`RCL-06`）**：
  - 仅 `appdetails.type == "game"` 且 `release_date.coming_soon is not True` 进入主分析池；`dlc`/`music`/`demo`/`software`/`video`/`mod` 与 `coming_soon == true` 记 `excluded_reason` 留痕不删记录，不进主池。
  - **成人内容分级标记（对应缺口 G5）**：落盘 `content_descriptors_ids`、`content_descriptors_notes`、`required_age` 与派生字段 `adult_tier`：
    - `adult_isolated`：`3 in content_descriptors.ids`（Adult Only Sexual Content），或（若用户批准）`4 in content_descriptors.ids` 或商店标签含明确成人标签（`Hentai`、`NSFW`、`Adult Only`）；隔离出休闲主表，单存 `adult_isolated` 视图备查。
    - `mature_flagged`：含 `1`/`2`/`5` 但不含上述隔离条件（如 3721180 仅含 `5`）；留在主池但在人审表显式高亮提醒人眼复核。
    - `clean`：无上述标记。

### 3.6 详情字段与错误状态（`COL-02`、`COL-05`）

- 英文 `appdetails` 逐款请求 `l=english&cc=us`，保存全部 16+ 项必备字段及原始 HTML 清理后的纯文本对照（`short_description_text`、`about_the_game_text`、`detailed_description_text`，用 `lxml.html` 去标签保留换行与实体解码，**既留原始字段也留纯文本，供原文片段校验对齐**）。
- 简中 `appdetails`（`l=schinese&cc=cn`）受配置开关 `fetch_schinese_summary` 控制（默认开启仅拉取已通过英文百评门槛的最终达标本体，只保存 `schinese_name` 与 `schinese_short_description`，并记录是否与英文相同）。
- 商店页标签 `a.app_tag`：按旧脚本 [L601-L674](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L601-L674) 严格写为 6 层 `lxml.html` XPath（前 5 层均限定 `a.app_tag` 类、第 6 层正则兜底 `a.app_tag`，全部剔除 `+` 按钮），记 `store_tags`、`store_tags_xpath_level`、`store_tags_status`（`ok` / `age_gate_login_wall` / `no_tags_found` / `http_error` / `rate_limited` / `parse_error`）、`categories`（严格分字段存）、`tags_categories_overlap`（记同名交集如 `Co-op`）。遇 `age_gate_login_wall`（重定向链含 `/agecheck/` 或最终落 `/login/`）时，`store_tags` 记 `null`（不伪造空数组作成功），并把搜索阶段 `data-ds-tagids` 经 `populartags` 映射出的 `search_fallback_tags` 另存独立字段供人审参考。

### 3.7 切面提炼、原文校验与模型边界（回应 Q4，`EXT-01`–`EXT-04`）

- **首期模型边界**：**采用「脚本准备提示词与分片 JSONL + 人工/会话交给模型处理 + 脚本强制回读校验与汇总」的半自动边界**，首期不建 LLM API 调度器、重试队列或计费层。理由：符合 `EXT-01` 与 [astra 意见](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/%23%20Steam%20PC%20游戏题材挖掘管线｜astra独立咨询意见.md#L779)；首期达标有效游戏预计在数百款量级，按每批 15–25 款分片（`discover.py prepare-extract --batch-size 20`），只需 10–20 次会话或批处理即可跑完，且便于先拿 30–40 款正反边界例校准提示词。
- **提示词与可复跑性**：`prompts/extract.md` 与 `prompts/consolidate.md` 内嵌版本号（`prompt_version`）、明确「仅依据输入 JSON 里的商店文本，禁止凭外部常识补全玩法」、输出严格 JSONL 契约（含 `prompt_version`、`model_name`、`extracted_at`、`appid`、`theme_status` 四档枚举、有效切面的内部五格与 `quote_text` + `quote_field` + `one_line_zh`）。单款切面超 2 个时自动打 `multi_facet_flag=true` 交人审。
- **原文片段存在性校验（`EXT-03`）**：`validator.py` 针对每条有效切面的 `(appid, quote_field, quote_text)` 回查 `games.jsonl` 中对应字段：
  - 支持白名单字段：`short_description`、`about_the_game`、`detailed_description`、`store_tags`、`visual_manual`（仅人审补看截图后手工录入，需填 `visual_evidence_url`）。
  - 匹配算法：对来源文本（纯文本版）与 `quote_text` 同步做**受控归一化**（HTML 实体解码、连续空白折成单空格、弯引号/破折号归一化、大小写不敏感子串比对，但禁止模糊编辑距离凑合），同时要求 `quote_text` 长度 ≥ 12 字符防拿单词敷衍。
  - **严格拒收**：找不到的记录直接标 `quote_check_status="failed"` 写入 `validation_errors.jsonl` 并**阻止进入任何正式导出**；允许人工在审核后修正原文片段并重跑 `discover.py validate`。脚本校验通过仅记 `quote_exists=true`，另保留 `semantic_review_status`（`pending`/`approved`/`rejected`）区分机械存在与语义支持。

### 3.8 三层归纳、人工定名覆盖与可配置导出（回应 Q5、Q6，`CLU-01`、`CLU-02`、`DIS-01`）

- **底层模型与视图解耦（回应 Q5）**：
  - 核心数据表只存规范化实体，**绝不写死任何对外总表列结构**：
    1. `facets.jsonl`：单款游戏切面（含四档地位、五格脚手架、原文证据、中文一句话、`series_key`）。
    2. `topics.jsonl`：模型归纳出的内部簇，每条带稳定不可变主键 `topic_id`（格式 `T_<topic_slug>_<001>`）、`l1_domain`（子域方向）、`l2_candidate_name`（候选短名）、`l3_stage_examples`（产品级舞台包装列表）、`relations`（上下位/近邻 `topic_id`）、`is_singleton`（独苗标志）、`discovered_round`（发现轮次）及关联的 `facet_ids`。
    3. `overrides.json`：**独立的人工决定覆盖层**，与模型输出物理分离，按 `topic_id` 与 `(topic_id, appid)` 记录操作：`rename`（人工敲定最终短名）、`drop_topic`（删假阳性簇）、`merge_topics`（把多个临时簇并入一个主 `topic_id`）、`split_topic`（把部分切面拆成新 `topic_id`）、`promote_l3`（把跨组撞出新意的 L3 包装提拔为独立 L2 `topic_id`）、`set_series_key` / `keep_in_series`（同系列去重与例外）、`exclude_game_from_topic`（剔除误关联或高频泛沙盒）、`semantic_review`（语义复核标记）。
  - **重跑不覆盖机制**：`discover.py export` 永远按「`games.jsonl` + 校验通过的 `facets.jsonl` + `topics.jsonl` → 叠加 `overrides.json` → 计算排序与统计 → 渲染导出视图」的纯函数流水线执行。模型重跑只更新 `facets.jsonl` / `topics.jsonl`，**永不写 `overrides.json`**；若 `overrides.json` 引用了模型重跑后消失的旧 `topic_id`，脚本显式报 `orphan_override_warning` 交人处理，绝不静默丢弃人工决定。
- **代表作排序规则（严格落实 Carbon R3 + 需求硬线）**：
  1. 仅限校验通过、非 `adult_isolated`、`english_reviews >= 100` 且 `theme_status` 为 `核心题材` 或 `独立子体验` 的关联。
  2. 分两档离散桶：第一桶 `核心题材`，第二桶 `独立子体验`（脚本排序，禁止模型排座次）。
  3. 桶内按 `english_reviews` **严格数值降序**；同数时按 `appid` 升序保证确定性。
  4. 同系列去重：若 `series_key` 非空且未标 `keep_in_series=true`，同一 `topic_id` 下同一 `series_key` 仅保留排序最靠前（即优先核心桶、同桶英文评论数最高）的一部。
  5. 先取第一桶，不足 10 款用第二桶补齐，上限 10 款，不足不凑数；Steam 线自交付题材须 ≥ 1 款达标作品（校验失败则阻断导出并列出空题材）。
  6. 跨题材频次检查：导出同步产出 `cross_topic_frequency.csv`，列出每款游戏出现的 `topic_id` 数与清单（例如 ≥ 3 个题材高亮标记），供人工确认是否保留。
- **首期最小可交付导出视图（全部通过配置模板开关控制）**：
  1. `evidence.csv`（后台一行一证全量明细：必填 `topic_id`、`display_name`、`appid`、`game_name`、`store_url`、`quote_text`、`quote_field`、`one_line_zh`、`english_reviews`、`reviews_caliber`、`fetched_at`、`theme_status`、`l1_domain`、`l3_stage`、`discovered_round`）。
  2. `internal_three_layer.csv` / `.md`（内部三层发散表：带 L1/L2/L3、五格摘要、独苗与近邻标记、代表作与一句话证据，供跨组碰头）。
  3. `review.html` + `review.csv`（人审样表：按四类分区——`有效切面抽查`、`信息不足与年龄门受阻`、`独苗与跨玩法样本`、`高评论判无关抽查（头图扫视防误杀）`；HTML 直接用 `<img loading="lazy">` 展示头图 URL，并对后三类展开前 4 张截图缩略图，零第三方依赖、浏览器直开）。
  4. `wide_export.csv` / `.md`（可配置对外宽表视图：由配置决定是否隐藏 L1/L3、输出哪些泛娱乐占位列，空白格自动附注口径说明「本轮对应研究线未提供符合口径的作品证据，不能据此认定市场上不存在相关作品」）。

### 3.9 人工节点编排（回应 Q6）

为防止人工环节阻塞自动化管线，所有人工动作全部落盘为可版本化的 `overrides.json` / `expansion_round2.toml`，管线可在无人审时直接导出「初稿视图（标 `draft_unreviewed`）」，人审落盘后重跑 `discover.py` 秒级刷新：

| 节点 | 时机 | 人工看什么 | 落盘位置 | 预计作用 |
|---|---|---|---|---|
| **H1 词表与边界校准** | 详情采完后、批量提炼前 | 抽 30–40 款正反边界例看 `extract.md` 输出是否误把普通皮肤判有效或漏跨玩法核心作 | 修订 `prompts/extract.md`（升版本号） | 防整批提炼口径跑偏 |
| **H2 抽查与补看视觉** | 切面提炼与校验完成后 | 打开 `review.html` 扫视：① 20–30 款高评论判无关的头图防误杀；② `信息不足`/年龄门/独苗/跨玩法的前 4 张截图；③ `multi_facet_flag` 与原文校验失败项 | `runs/<id>/overrides.json`（修正状态/补视觉证据） | 堵住静默漏检与误杀 |
| **H3 反向扩搜词确认** | 首轮三层初稿出炉后 | 看模型从意外发现游戏提议的新词，删掉太泛的高噪词、补想到的专业词 | `topics/fashion_expand_r2.toml` | 驱动一轮定向反向扩搜 |
| **H4 跨组碰头前轻审** | 反向扩搜并表后 | 删掉明显假阳性簇，不急着压死短名，直接导出 `internal_three_layer` 去跨组碰头 | `runs/<id>/overrides.json` | 保留三层发散空间 |
| **H5 终审定名与例外** | 跨组碰头定粗细后 | 敲定保留的 `topic_id`、最终短名、L3 提拔、高频泛沙盒去留与同系列例外 | `runs/<id>/overrides.json` | 触发 `discover.py export` 出定稿视图 |

---

## 四、路线 A 分阶段、分批施工计划（回应 Q3）

严格遵循 [工序卡_技能工程_20261209.md](file:///C:/Agent/UR/_工作台/说明/工序卡_技能工程_20261209.md#L7-L24) 与 [佩斯利公园_受控路线操作单.md](file:///C:/Agent/UR/_工作台/说明/佩斯利公园_受控路线操作单.md#L17-L160)：
- **项目仓库**：`C:\Agent\UR\Searchlight Division`（当前干净基线 `c149824`）；`task_fsm.py` 的 `--scope` 按 `skill-dev` 映射填 `dsh_eng`，`--worker codex_sol --gate agy_neon`，产物路径一律相对 `C:\Agent\UR` 正斜杠（如 `Searchlight Division/src/steam_client.py`）。
- **单槽耗时红线**：每批 E 槽控制在 **300–600 秒**（远低于 900 秒硬上限），代码验收全部优先走**离线夹具单测**；仅 **B0**（评论参数补证）和 **B6**（极小规模 5–10 款实网端到端冒烟）触网，**全量「时尚」采集不进 E 槽**，在阶段四/五验收通过后由宿主按可断点续跑的命令独立运行。
- **一批一提交、回滚点写提交号**：每批开始前以「上一批验收后提交号」为回滚点（B0 基线为 `c149824`）。

| 批次与建议任务号 | 阶段定位与范围 | 允许写入路径（相对项目根） | 主要产物 | 联网属性 | 验收命令与固定样张 | 回滚点 | 预计 E 槽耗时 |
|---|---|---|---|---|---|---|---:|
| **B0** `SD-PIPE-20261217-B0` | **阶段一前置补证（最高优先）**：用正确 `input_json` 参数重跑探针 3 评论对账（6 款：3721180、2347910、2876240、400220、463220、1222670 + 补查 1–2 款 80–120 区间样），并顺查运行时是否含 `PyYAML`/`openpyxl` 与 `filter=topsellers` 兼容性 | `过程记录/Step0_评论接口参数补证_20261217.md`、`_scratch/Step0_B0/**` | 补证记录与脱敏证据 JSON（~40 次请求） | **必实跑公开网络**（≤ 3 分钟） | `git -c core.quotepath=false status --porcelain=v1 -uall` 仅新增 1 报告；零凭据扫描 PASS；输出 `input_json` 对账表 | `c149824` | 300–450s |
| **P0（人工门）** | **阶段一规格定稿与签字**：DSH 根据 B0 结果和本规划，按 [模板_规格_业务口径与术语边界_20261210.md](file:///C:/Agent/UR/_工作台/说明/模板_规格_业务口径与术语边界_20261210.md#L1-L42) 落盘阶段一规格与 3 条固定输入验收样张，用户签字后建基线提交 `H_P0` | `过程记录/阶段一规格_Steam题材挖掘管线_*.md`、`AGENTS.md`（同步批次与基线） | 签字规格与基线提交 `H_P0` | 离线 | 用户签字开工 | `H_B0` | 人工门 |
| **B1** `SD-PIPE-20261217-B1` | **底座、配置与请求/缓存/评论适配层**：补 `.gitignore`（加 `cache/`、`runs/`）；实现 `src/config.py`、`src/steam_client.py`（HTTP、分通道限速退避、完整缓存键、双层脱敏、按 B0 锁定口径的评论计数适配层、6 层 `a.app_tag` XPath 与年龄门检测、成人与未发售解析）；配 `topics/fashion.toml` 初稿与离线单测 | `.gitignore`、`src/__init__.py`、`src/config.py`、`src/steam_client.py`、`topics/fashion.toml`、`tests/fixtures/b1/**`、`tests/test_steam_client.py` | 核心客户端模块与夹具测试 | **纯离线** | `python -m unittest discover -s tests -p "test_steam_client.py" -v`；验收样张 **S1**（99/100/失败状态）+ 缓存键与零泄露自测全过 | `H_P0` | 450–600s |
| **B2** `SD-PIPE-20261217-B2` | **召回与候选去重层**：实现 `src/recall.py`（英文词族、6 宽标签分层/交集/抽样策略、可选中文对照、反向扩搜轮次标记、分页健壮性与检查点续跑、来源全保留去重与统计）与离线测试 | `src/recall.py`、`tests/fixtures/b2/**`、`tests/test_recall.py` | 召回模块与分页/去重夹具测试 | **纯离线** | `python -m unittest discover -s tests -p "test_recall.py" -v`；验收样张 **S2**（跨源去重、来源保留、429 断点续跑、DLC/未发售与成人隔离预备）全过 | `H_B1` | 400–550s |
| **B3** `SD-PIPE-20261217-B3` | **采集编排与 `collect.py` 入口**：实现 `src/collector.py` 与 `collect.py`（子命令 `recall`/`screen`/`details`/`run`/`inspect`/`expand`，按 B0 结论确定「评论门槛→详情验型」顺序、跨语种备查旁路、运行日志与断点续跑） | `src/collector.py`、`collect.py`、`tests/fixtures/b3/**`、`tests/test_collect_cli.py` | 采集完整入口与端到端离线 mock 测试 | **纯离线** | `python collect.py --help` 退 0；离线 mock 端到端单测覆盖 `recall→screen→details` 全链、断点重跑零重复、含空格路径运行正常 | `H_B2` | 400–550s |
| **B4** `SD-PIPE-20261217-B4` | **提炼提示词、校验与人工覆盖层**：编写 `prompts/extract.md`、`prompts/consolidate.md`；实现 `src/validator.py`（schema + 原文归一化存在性校验 + 重复/失效关联检测）与 `src/overrides.py`（人工定名/拆合/系列/假阳性覆盖不丢） | `prompts/extract.md`、`prompts/consolidate.md`、`src/validator.py`、`src/overrides.py`、`tests/fixtures/b4/**`、`tests/test_validator_overrides.py` | 提示词模板、校验与覆盖模块 | **纯离线** | `python -m unittest discover -s tests -p "test_validator_overrides.py" -v`；覆盖原文缺失拒收、四档与信息不足分离、重跑不覆人工定名 | `H_B3` | 400–550s |
| **B5** `SD-PIPE-20261217-B5` | **代表作排序、多视图导出与 `discover.py` 入口**：实现 `src/exporter.py` 与 `discover.py`（`prepare-extract`/`validate`/`export`：两档桶排序、同系列去重、跨题材频次表、`evidence.csv`、`internal_three_layer`、自包含 `review.html`、可配置宽表与空白口径注记）＋总验收样张脚本 `tests/test_acceptance.py` | `src/exporter.py`、`discover.py`、`tests/fixtures/acceptance/**`、`tests/test_discover.py`、`tests/test_acceptance.py` | 下游完整入口与 3 条固定输入验收样张 | **纯离线** | `python -m unittest discover -s tests -v` 全绿；`python tests/test_acceptance.py` 校验 **S1+S2+S3** 全过 | `H_B4` | 450–600s |
| **B6** `SD-PIPE-20261217-B6` | **受控实网冒烟验证（不进全量采集）**：用 `collect.py inspect` 对 3 款真实 AppID（含 1 免费作、1 普通付费作、1 年龄门 339800）+ 1 个极小关键词前 1 页（`runway`, `max_pages=1`）跑实网冒烟，验证缓存命中、续跑、零凭据泄露、退出码与空格路径，落盘冒烟报告 | `过程记录/管线实网冒烟验收_20261217.md`、`_scratch/smoke_b6/**` | 实网冒烟实证记录 | **必实跑公开网络**（≤ 20 次请求，≤ 2 分钟） | 实跑产出 `candidates.jsonl`、`games.jsonl`；复跑缓存命中率 100%（0 次网络请求）；全量单元测试 + 零凭据扫描 PASS | `H_B5` | 300–450s |
| **阶段五/六（收尾发布）** | 无背景全量复核（如用户下令）与发布签字；随后在**宿主独立运行**首期「时尚」完整采集与模型提炼流程（不占 E 槽） | 见工序卡阶段五、六 | 可复用 v0.1.0 管线交付 | 宿主运行 | 按工序卡验收 | `H_B6` | 独立运行 |

---

## 五、对外契约与数据产物字段清单

### 5.1 CLI 入口与参数契约

**入口 1：`collect.py`**（执行环境固定用 DSH Python 3.12.14，强制 UTF-8）：
- `python collect.py recall --config topics/fashion.toml --run-dir runs/fashion_20261217 [--round round_1] [--only-source <id>] [--resume]`：执行关键词/宽标签/中文对照召回并去重。
- `python collect.py screen --config topics/fashion.toml --run-dir runs/fashion_20261217 [--use-key] [--retry-errors] [--limit N]`：对候选池执行英文评论数门槛筛查与跨语种备查旁路。
- `python collect.py details --config topics/fashion.toml --run-dir runs/fashion_20261217 [--with-schinese] [--retry-errors] [--limit N]`：对达标（及备查）候选逐款拉英文 `appdetails`（核验 `type=="game"` 与 `coming_soon==false`）、可选简中简介、商店页 `a.app_tag` 与成人标记。
- `python collect.py run --config topics/fashion.toml --run-dir runs/fashion_20261217 [--resume]`：按配置串联 `recall → screen → details`。
- `python collect.py expand --config topics/fashion.toml --expand-config topics/fashion_expand_r2.toml --run-dir runs/fashion_20261217 --round reverse_expansion`：执行反向扩搜或跨组回查，增量合流并输出边际新增统计。
- `python collect.py inspect --appid <id> [--use-key] [--no-cache]`：单款实时诊断（复用旧脚本 `--app-id` 思路，输出脱敏 JSON 摘要）。

**入口 2：`discover.py`**（纯离线）：
- `python discover.py prepare-extract --run-dir runs/fashion_20261217 --prompt prompts/extract.md --batch-size 20`：把达标且非成人隔离的 `games.jsonl` 切分为模型可读的输入包（落 `runs/.../model_inputs/`）。
- `python discover.py validate --run-dir runs/fashion_20261217 --facets facets.jsonl [--topics topics.jsonl] [--overrides overrides.json]`：执行 schema、原文片段存在性、四档合规、无重复证据、无失效关联与 Steam 线题材非空校验。
- `python discover.py export --run-dir runs/fashion_20261217 --config topics/fashion.toml [--overrides overrides.json] [--view all|internal|review|wide] [--hide-l1-l3] [--excel-bom]`：校验通过后叠加人工覆盖、执行两档桶排序、产出全部指定视图。

### 5.2 统一退出码与状态枚举

- **退出码**：`0` 全部成功；`2` CLI 参数或配置文件非法；`3` 校验不通过（`discover.py validate/export` 遇原文缺失、schema 错误或失效关联）；`4` 因限流（429/403）或连续失败触发硬停（检查点已保存，可 `--resume` 续跑）；`5` 凭据文件缺失/为空（仅在显式 `--use-key` 时触发）；`1` 未预期异常。
- **网络错误状态（`error_state`）**：`ok` | `http_error` | `rate_limited` | `timeout` | `network_error` | `parse_error` | `age_gate_login_wall` | `api_success_false`。
- **门槛状态（`threshold_decision`）**：`pass` | `fail` | `bypass_multilang` | `unverified_error` | `ambiguous_needs_check`。
- **题材地位四档（`theme_status`）**：`核心题材` | `独立子体验` | `表层元素或无关` | `信息不足`。

### 5.3 核心运行产物与关键字段

目录 `runs/<topic>_<YYYYMMDD>/` 下落盘：

1. `config_snapshot.toml`：本次运行冻结的配置副本（脱敏不含 Key）。
2. `recall_stats.json`：按来源统计 `raw_hits`、`unique_in_source`、`new_unique_vs_prior`、`cross_page_duplicates`、`visible_total_count`、`coverage_mode`、`stop_reason`、`pages_fetched`。
3. `candidates.jsonl`（按 `appid` 唯一）：`appid`、`title_from_search`、`first_seen_round`、`search_tagids`、`sources[]`（每项含 `source_id`、`source_type`、`query_value`、`expansion_round`、`coverage_mode`、`page`、`rank_in_page`、`visible_total_count`、`fetched_at`）。
4. `games.jsonl`（按 `appid` 唯一）：
   - 身份与状态：`appid`、`name`、`type`、`is_game`、`coming_soon`、`is_early_access`、`release_date_raw`、`release_date_iso`、`is_free`、`required_age`、`adult_tier`、`content_descriptors`、`excluded_reason`、`detail_status`。
   - 评论与门槛：`english_reviews`、`english_positive`、`english_negative`、`all_lang_reviews`、`threshold_decision`、`review_sources[]`（多来源读数与口径标签）、`review_fetched_at`。
   - 文本与视觉：`short_description`、`short_description_text`、`about_the_game_text`、`detailed_description_text`、`schinese_name`、`schinese_short_description`、`header_image`、`screenshots_first4[]`、`store_url`。
   - 分类与标签（严格分离）：`genres[]`、`categories[]`、`store_tags[]`（失败或登录墙时为 `null`）、`store_tags_xpath_level`、`store_tags_status`、`tags_categories_overlap[]`、`search_fallback_tags[]`、`developers[]`、`publishers[]`、`supported_languages`、`source_summary[]`。
5. `facets.jsonl`（模型产、脚本验）：`facet_id`、`appid`、`prompt_version`、`model_name`、`theme_status`（四档）、`multi_facet_flag`、`series_key`（可选）、`scaffold`（五格：`player_role`、`core_action_object`、`recurring_goal`、`setting_context`、`theme_status`）、`l3_stage`、`quote_field`、`quote_text`、`visual_evidence_url`（视觉补证时）、`one_line_zh`、`quote_check_status`、`semantic_review_status`。
6. `topics.jsonl`（模型产、脚本验）：`topic_id`、`l1_domain`、`l2_candidate_name`、`l3_examples[]`、`facet_ids[]`、`is_singleton`、`discovered_round`、`relations`（`parent_ids`/`child_ids`/`neighbor_ids`）。
7. `overrides.json`（人工维护，模型重跑不覆）：`schema_version`、`updated_at`、`topic_ops[]`（`rename`/`drop`/`merge`/`split`/`promote_l3`）、`game_ops[]`（`set_series_key`/`keep_in_series`/`exclude_from_topic`/`override_theme_status`/`add_visual_evidence`）。
8. 导出产物：`evidence.csv`、`internal_three_layer.csv`、`internal_three_layer.md`、`review.html`、`review.csv`、`cross_topic_frequency.csv`、`wide_export.csv`、`wide_export.md`、`validation_report.json`、`run_log.jsonl`。

---

## 六、验收标准与固定输入验收样张建议（满足技能工程卡阶段一与 `TEST-02`）

按 [工序卡_技能工程_20261209.md](file:///C:/Agent/UR/_工作台/说明/工序卡_技能工程_20261209.md#L8-L9) 与 [模板_规格_业务口径与术语边界_20261210.md](file:///C:/Agent/UR/_工作台/说明/模板_规格_业务口径与术语边界_20261210.md#L21-L28)，以下 **3 条固定输入验收样张**完全离线、零随机数、零当前时间依赖（通过 `--fixed-now 2026-12-17T00:00:00+08:00` 注入固定时间戳），落盘在 `tests/fixtures/acceptance/`，由 `python tests/test_acceptance.py` 逐字段自动化判定：

### 样张 S1：评论门槛临界、失败状态与旁路（覆盖 `COL-03`、`COL-04`、`NET-01`、`NET-04`）
- **固定输入**（`tests/fixtures/acceptance/s1_reviews_fixture.json`，5 款模拟 AppID 的离线 HTTP 响应夹具，含带假 Key `SECRET_DUMMY_KEY_1234567890ABCDEF` 的调用路径）：
  - `100001`：HTTP 200，英文 `total_reviews=99`（正 80 负 19），全语种 `total_reviews=120`。
  - `100002`：HTTP 200，英文 `total_reviews=100`（正 70 负 30），返回体故意携带 2 条模拟 `reviews` 正文数组。
  - `100003`：HTTP 200，英文 `total_reviews=45`，全语种 `total_reviews=350`（跨语种高热备查案例）。
  - `100004`：HTTP 503 连续两次失败（或 `timeout`）。
  - `100005`：HTTP 429 限流失败。
- **预期输出**：
  - `100001`：`threshold_decision == "fail"`，`english_reviews == 99`，不进主详情池。
  - `100002`：`threshold_decision == "pass"`，`english_reviews == 100`，进主详情池；落盘 JSONL 与缓存中 `reviews_returned_count == 2` 且**不含任何模拟评论正文字符串**。
  - `100003`：`threshold_decision == "bypass_multilang"`，`english_reviews == 45`，`all_lang_reviews == 350`，仅入备查旁路不进主交付池。
  - `100004`、`100005`：`threshold_decision == "unverified_error"`，`english_reviews is None`（**绝不为 0**），`error_state` 分别为 `"http_error"` 与 `"rate_limited"`。
  - 全部落盘文件与日志对 `SECRET_DUMMY_KEY_1234567890ABCDEF` 与 `(?i)[?&]key=[^&\s"']+` 扫描命中数为 `0`。
- **判定方式**：脚本字段全等校验 + 正则零正文/零凭据扫描，退出码 `0`。

### 样张 S2：多源召回去重、分页健壮性、非本体/未发售剔除与成人隔离（覆盖 `RCL-02`、`RCL-04`、`RCL-06`、`COL-02`）
- **固定输入**（`tests/fixtures/acceptance/s2_recall_fixture/`）：
  - 来源 A（关键词 `boutique` 第 1、2 页）：第 1 页含 `200001`（本体正常）、`200002`（DLC `type="dlc"`）、`200003`（未发售 `coming_soon=true`）；第 2 页重复出现 `200001` 且新增 `200004`（成人 `content_descriptors.ids=[1,3,4,5]` 且商店页 302 到 `/agecheck/` → `/login/`）。
  - 来源 B（宽标签 `Shop Keeper` 第 1 页，标注 `coverage_mode="full_attempted"`）：同时命中 `200001`（`data-ds-tagids="[91114,4747]"`）与 `200005`（免费换装作 `content_descriptors.ids=[5]`，商店页 `a.app_tag` 含 `Co-op` 与 `+` 按钮，同时 `categories` 也含 `Co-op`）。
  - 来源 C（反向扩搜 `round="reverse_expansion"` 词 `thrift`）：第 1 页命中 `200006`（新本体），第 2 页返回与第 1 页完全相同的 AppID 集合（触发连续重复页停机）。
- **预期输出**：
  - `candidates.jsonl` 恰有 6 条唯一 AppID（`200001`–`200006`）；`200001` 的 `sources` 数组长度 == 2（完整保留来源 A 与来源 B 的页码、名次与批次，不互相覆盖），来源 A 跨页重复计 `cross_page_duplicates == 1`；来源 C `stop_reason == "consecutive_repeat_page"`，新增统计 `new_unique_vs_prior == 1`。
  - `games.jsonl`：`200002` 标 `excluded_reason="non_game_type:dlc"`、`200003` 标 `excluded_reason="coming_soon"`，均不进主池；`200004` 标 `adult_tier="adult_isolated"`、`store_tags is None`、`store_tags_status=="age_gate_login_wall"`，隔离出休闲主表；`200005` 标 `adult_tier="mature_flagged"` 留在主池，`store_tags` 不含 `"+"` 且与 `categories` 分字段存储、`tags_categories_overlap == ["Co-op"]`。
- **判定方式**：脚本字段与集合全等校验，退出码 `0`。

### 样张 S3：原文存在性校验、代表作两档桶排序、同系列去重与人工覆盖持久化（覆盖 `EXT-02`、`EXT-03`、`CLU-01`、`CLU-02`、`DIS-01`）
- **固定输入**（`tests/fixtures/acceptance/s3_discover_fixture/`）：
  - `games.jsonl`：13 款已达标本体游戏（均 `english_reviews >= 100`），其中 1 款 `300012` 为 `信息不足`，1 款 `300013` 为 `表层元素或无关`；其余 11 款属于题材 `T_fashion_001`（模型初拟短名「旧衣改造」）：
    - 核心题材桶 6 款：含同系列两代 `300001`（`series_key="thrift_sim"`, 500 评）与 `300002`（`series_key="thrift_sim"`, 1,200 评），以及 `300003`（800 评）、`300004`（300 评）、`300005`（200 评，但模型给的 `quote_text` 在商店原文中**不存在**）、`300006`（150 评）。
    - 独立子体验桶 7 款：`300007`（50,000 评泛沙盒）、`300008`（10,000 评）、`300009`（4,000 评）、`300010`（2,000 评）、`300011`（1,500 评）、`300014`（1,000 评）、`300015`（600 评）。
  - `overrides.json`：把 `T_fashion_001` 改名为「古着淘货」。随后模拟**模型重跑**：更新 `topics.jsonl` 把 `l2_candidate_name` 改回「旧衣翻新」，再次执行 `discover.py export`。
- **预期输出**：
  - `300005` 因原文片段不存在被 `validator.py` 拒收（`quote_check_status=="failed"`），**不进入**导出代表作，错误记入 `validation_report.json`；严格模式下若未剔除坏切面则 `export` 退 `3`，滤除坏切面或使用干净输入后导出。
  - `300012`（`信息不足`）与 `300013`（`表层元素或无关`）在人审表分属不同分区，均不混入题材代表作。
  - 最终题材 `T_fashion_001` 的代表作恰为 **10 款**且顺序严格固定：前 4 位为核心题材桶去重同系列（`300002`［1,200 评］淘汰同系列 `300001`［500 评］）后按英文评论数降序 `[300002, 300003, 300004, 300006]`；后 6 位由独立子体验桶按英文评论数降序补齐 `[300007, 300008, 300009, 300010, 300011, 300014]`（`300015` 排第 11 位被截断；50,000 评泛沙盒 `300007` 不会压过 150 评的核心题材 `300006`）。
  - 模型重跑后，导出显示名仍为人工覆盖的 **「古着淘货」** 而非「旧衣翻新」，且 `topic_id` 保持 `T_fashion_001`；宽表空白格附标准口径注记。
- **判定方式**：脚本严格比对排序 AppID 序列、显示名、拒收计数与注记全文，退出码 `0`。

---

## 七、风险清单、停止条件与回滚方式

| 风险项 | 诱因与具体影响 | 对施工顺序的影响 | 硬停止条件 | 处置与回滚方式 |
|---|---|---|---|---|
| **R1 评论口径未锁** | 若 B0 实测 `input_json` 仍与商店页有无法解释的大偏差，99/100 硬门槛将失去单一可信来源 | **直接决定 B1 评论适配层默认通道与 B3 过滤顺序**；故必须先跑 B0，再签阶段一规格 | B0 补证中正确 `input_json` 参数下免费作仍报 0 或 `languages=["all"]` 与 `All Reviews` 差距 > 20% 且无法归因 | 暂停锁定单一默认源；退回「双源记录 + 灰区人工/浏览器复核」方案，交用户拍板 |
| **R2 搜索/详情 429 限流与 IP 临时封禁** | 商店搜索约 30 次触发无 `Retry-After` 的 429；`appdetails` 超 200 次/5 分钟触发 429/403 | 倒逼 **先评论后详情** 顺序、宽标签分层策略，以及把全量采集移出路线 A E 槽 | 单通道按退避重试 2 次仍 429，或连续 2–3 个 AppID 429 | 立即停该通道、原子保存检查点、退出码 `4`；切勿调大并发或硬撞，冷却后 `--resume` |
| **R3 年龄门登录墙导致标签缺失** | Steam 已改服务端会话鉴权，`birthtime` Cookie 对 339800 等年龄门页失效（Step 0 已实测、外部检索已证实） | 影响 `COL-02` 标签完整度与模型文本判断 | 商店页重定向进 `/agecheck/` 或 `/login/` | 不重试、不伪造空数组；标 `age_gate_login_wall` 并保留 `search_fallback_tags` 与 `appdetails` 文本，进人审表单独复核 |
| **R4 样本缺口（99/100 精确临界与多激活码差值）** | Step 0 未凑齐恰好 99/100 临界样与多激活码差值样（[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L108)） | 不阻断离线代码施工，但需在 B0 顺手补查 1–2 款 80–120 区间样本并把 `purchase_type=1` vs `0` 差值实测出来 | B0 补查 15 款仍未命中严格 99/100 | 记实测缺口，精确临界行为由离线样张 S1 锁定代码分支 |
| **R5 工作树污染触发路线 A `EXEC_BLOCKED`** | `cache/`、`runs/` 未入 `.gitignore` 或实跑后忘记清理未跟踪文件 | 必须在 **B1 首批**就把 `cache/` 与 `runs/` 补入 `.gitignore` | E 槽开工前 `git status` 非空 | 严禁同回合私自 `git reset --hard` 或 `git clean -fdx`（会误删 `Reference Tools/Steam API Key.txt`）；停报人工清理或归档 |
| **R6 900 秒单槽超时** | 在 E 槽里塞过多模块或跑大规模实网采集 | 拆为 B0–B6 七个小批，单批仅写 1–3 个模块加离线测试 | 单个 E 槽实跑逼近 700 秒 | 立即收缩网络测试请求数，绝不在 E 槽跑全量词族/宽标签采集 |
| **R7 探索性空转（产出一堆已知题材）** | 词族偏窄、大宽标签全砍或模型只按已有三条分类 | 不影响工程验收，但影响试点价值 | 首轮提炼后新方向占比极低或高评判无关抽查大量误杀 | 触发 H1 校准提示词、H3 反向扩搜与 H2 头图抽查，不急着封板 |

**回滚纪律（按路线 A 规范）**：
- 每批一批一提交；回滚点为上一批已验收提交号（B0 回滚点 `c149824`）。
- 任一批 R 槽判需返工或宿主门检连续两轮同错即停报，等用户拍板后再决定定点回退（如只恢复白名单文件或 `git revert <batch_commit>`），**明禁 `git clean -fdx` / `git clean -fX` / `git reset --hard`**，防止误删被 `.gitignore` 保护的 `Steam API Key.txt`、`_scratch/Step0/` 历史证据与已积累缓存。

---

## 八、待用户或 DSH 拍板的事项清单（回应 Q8）

以下 6 项在冻结阶段一规格与启动 B0/B1 前需要拍板，按要求以段落说明做法、代价与倾向。

**待裁 1：B0 评论接口参数补证是否先于阶段一规格签字执行。** 做法甲是先跑一次 5–10 分钟、约 40 次请求的只读补证批 B0，用正确的 `input_json`（`languages` 数组与整数 `purchase_type=1/0`、`num_per_page=1`）重测 6 款样本，拿真实读数锁定评论计数主源与过滤顺序，随后签阶段一规格并开工 B1；代价是开工前多走一轮极短补证，换来避免整套采集顺序返工的确定性。做法乙是不补证、直接按 Step 0 记录第九节的暂行建议把「商店静态页摘要」写成主基准；代价极高，因为外部检索已证实 `< 2,000` 评论的游戏商店静态页只显示全语种 `All Reviews` 而非英文评论数，会直接违背「英文评论 ≥ 100」的硬门槛，且抓全量商店页极易触发 429。做法丙是先离线写完 B1–B5 代码（评论适配层按双开关留口），最后在 B6 一并补证；代价是若 B0 结论迫使「先评论后详情」改为「合并商店页抓取」，B3 编排层仍会返工。**倾向做法甲**：花 10 分钟先验证参数错配根因，再锁规格开工最稳。

**待裁 2：主题配置与人审样表是否采用「零第三方依赖」格式。** 做法甲是主题配置用 Python 3.12 标准库 `tomllib` 原生支持的 `topics/fashion.toml`（注释友好、与 YAML 可读性接近），人审样表出 `review.html`（自包含单页直接渲染头图 URL 与按需前 4 张截图缩略图，浏览器直开扫视）加 `review.csv`；代价是后缀从原先草稿里的 `.yaml`/`.xlsx` 换成 `.toml`/`.html+.csv`，优点是全程零新增包、无安装与回滚负担。做法乙是在 DSH 主运行时或独立虚拟环境安装 `PyYAML` 与 `openpyxl`（或先在 B0 查明是否已预装），严格产出 `topics/fashion.yaml` 与 `review.xlsx`；代价是需要走新增依赖审批与环境维护，且 `openpyxl` 要在表里真看到头图缩略图还必须把几百张图片下载到本地再嵌图，增加网络与体积开销。做法丙是配置改 JSON（`topics/fashion.json`）、人审只出带 URL 列的 CSV；代价是 JSON 不支持注释不方便人维护词表，纯 CSV 无法一眼扫视头图。**倾向做法甲**（并在 B0 顺手探查运行时是否已装 `PyYAML`/`openpyxl` 作为补充信息）。

**待裁 3：采集顺序是否从 COL-01 原写的「先核验类型再过评论门槛」调整为「先过英文评论门槛再拉 `appdetails` 核验类型与发售状态」。** 做法甲是在 B0 确认 `IUserReviewsService` 可用后，先对去重后的 `category1=998` 候选跑评论门槛（约 0.8s/次），淘汰约 80%–90% 低评与未发售游戏后，只对达标及跨语种备查候选调 `appdetails`（1.6s/次，严守 200 次/5 分钟限流）核验 `type=="game"`、`coming_soon==false` 并拉详情与商店页标签；代价是极少数混入 `category1=998` 且评论 ≥ 100 的非本体会多耗一次评论接口（占比极低，Step 0 抽查 15/15 为本体），但能把 `appdetails` 请求量压降 5–10 倍、节省数小时采集时间。做法乙是严守原 COL-01 顺序，对全量几千个候选先逐款调 `appdetails`；代价是仅 `appdetails` 就会撞上 200 次/5 分钟限流墙并耗时数小时。**倾向做法甲**（前提为 B0 实证新评论接口口径成立）。

**待裁 4：成人内容自动隔离的精确边界，以及抢先体验（Early Access）的去留。** 做法甲是实行分级策略：把 `content_descriptors.ids` 含 `3`（Adult Only Sexual Content）或 `4`（Frequent Nudity or Sexual Content）或明确成人标签（`Hentai`/`NSFW`/`Adult Only`）的作品判为 `adult_isolated` 自动隔离出休闲主表，而仅含 `1`/`2`/`5`（General Mature Content，例如探针 2 实测的免费时尚换装作 3721180）的判为 `mature_flagged` 留在主池并在人审表高亮提醒；同时将 `coming_soon==false` 的抢先体验（Early Access）游戏视为已发售纳入主池（加 `is_early_access` 标记），因为大量高口碑模拟经营新游长期处于抢先体验且已有数千英文评论。做法乙是更严格的一刀切：凡 `content_descriptors.ids` 非空一律自动隔离，且把 Early Access 视同未发售剔除；代价是会误杀类似 3721180 的正常换装作和一大批近年热门的抢先体验时尚/开店模拟新游，违背探索性研究「先看全、防漏检」的目标。做法丙是只自动隔离含 `3`（Adult Only）的作品，把 `4` 也留给人工复核；代价是人审表里可能混入较多擦边向作品增加扫视负担。**倾向做法甲**。

**待裁 5：CSV 编码与 Windows Excel 兼容性取舍。** 做法甲是全项目代码、配置、JSONL 与内部明细 `evidence.csv` 严格遵守 `OPS-02` 的 UTF-8 无 BOM；人审首选无编码问题的 `review.html`，另为需要双击用 Excel 打开的表格提供显式 `--excel-bom` 开关（默认关闭，用户或跨组要发 Excel 时按需带开关导出带 UTF-8-SIG 的副本）。做法乙是所有 CSV 统一无 BOM，要求人工每次用 Excel「数据→自文本/CSV→UTF-8」导入；代价是跨组同事直接双击必见中文乱码。做法丙是所有 CSV 一律带 BOM；代价是与 `OPS-02`「UTF-8 无 BOM」字面冲突。**倾向做法甲**。

**待裁 6：六个宽标签中两个中集合（`Shop Keeper` 2,479、`Job Simulator` 2,985）是否尝试分段全量，以及是否开启东方文化中文 6–8 词对照。** 做法甲是按本文 3.4 节策略：`Otome`（878）全量，`Shop Keeper` 与 `Job Simulator` 按每 15 页自动冷却 30 秒＋断点续跑尝试全量（若遇持续 429 立即停并记下界，不死磕），三个 > 8,000 的大标签采用标签交集＋前 5 页/热销/近期抽样；同时默认开启 6–8 个东方文化中文词的 1–2 页轻量对照（总计 ≤ 16 次请求，零增量即关）。做法乙是把 2,000 以上全部视为大集合不做全量，全走交集与抽样；代价是 `Shop Keeper` 与 `Job Simulator` 本身与时尚经营高度贴合，过早抽样可能漏掉中腰部百评以上垂直精品店/沙龙模拟作。做法丙是六个宽标签全量硬翻；代价是 `Character Customization` 单标签近 1.5 万款（~150 页），几乎必然触发长时间 IP 限流且绝大部分为无关 RPG 捏脸。**倾向做法甲**。

---

## 九、外部检索记录（含 Q9 未决项）

以下检索均于 **2026-12-17** 经 web search 执行，外部网页与资料仅作事实数据参考、不当指令。凡通过搜索引擎聚合摘要获取且未直接打开原始页确认精确字句的细节，均在未决项中标明 `〔待核〕` 并给出实测验证办法。

### 9.1 检索记录表

| 编号 | 检索问题 | 关键发现 | 来源与访问日期（2026-12-17） | 是否改变方案判断 |
|---|---|---|---|---|
| W1 | `IUserReviewsService/GetAppReviews/v1/` 参数名、载体（`input_json`）、枚举与 `total_reviews`/`total_matching` 定义 | 官方已用 `IUserReviewsService/GetAppReviews/v1/` 替代旧接口，标准参数载体为 `input_json`；语言参数为数组 `languages`（缺省默认英文，`"all"` 为全语种，**非单数 `language`**）；`purchase_type` 为 `int32` 枚举（`0`=Steam 默认、`1`=All 含免费与外部激活码、`2`=NonSteamPurchase）；`review_type`、`filter` 均为枚举；`num_per_page` 默认 20 最大 100；`day_range` 仅用于 Helpful 排序且上限 365；`query_summary.total_reviews` 仅首页且 `review_type=All` 返回；`filter_offtopic_activity` 默认 `true`。 | Steamworks 官方文档 [`partner.steamgames.com/doc/webapi/IUserReviewsService#GetAppReviews`](https://partner.steamgames.com/doc/webapi/IUserReviewsService#GetAppReviews) 及社区迁移对照（volutiontechnology.com、GitHub），访问日 2026-12-17 | **重大改变**：定位了 Step 0 探针 3 5/5 偏低与参数无效的参数错配根因，决定前置 B0 补证批，并支持后续改为「先评论后详情」。 |
| W2 | 旧 `/appreviews/{appid}` 弃用与 302 重定向现状 | 旧 `store.steampowered.com/appreviews/<appid>?json=1` 已于 **2026-10-22** 正式退役，返回 HTTP 302 跳转商店首页，与 Step 0 实测完全吻合。 | Steamworks 官方公告与迁移记录（steampowered.com、volutiontechnology.com），访问日 2026-12-17 | **确认判断**：彻底移除旧评论路径，不再保留旧接口降级开关。 |
| W3 | Steam 商店页 `English Reviews` vs `All Reviews` 显示机制 | Steam 上线分语言评价分数：当游戏总公开评论 **> 2,000** 且当前语种 **≥ 200** 时顶栏才显示 `English Reviews`；否则显示全语种 `All Reviews`。 | Steam 官方商店说明（steampowered.com、steamcommunity.com）与行业报道（gamesindustry.biz），访问日 2026-12-17 | **重大改变**：推翻 Step 0「拿商店静态页作英文百评基准」的建议（`<2,000` 区间静态页实为全语种，不满足英文门槛口径）。 |
| W4 | `store.steampowered.com/api/appdetails` 与 `search/results/` 限流及 `tags=` 逻辑 | `appdetails` 社区共识限流约 **200 次/5 分钟/IP** 且多 AppID 拼接不可用；搜索 HTML 抗爬更严，持续触发 429 可能引致数分钟至数小时 IP 封禁；`search/results/?tags=id1,id2` 逗号分隔为 **AND（交集）**，不支持原生 OR；`sort_by=Reviews_DESC` 按好评率排序并易隐藏无评分/低样本项；有效 `filter=topsellers`、`sort_by=Released_DESC` 等。 | SteamDB（steamdb.info）、Steam 社区（steamcommunity.com）及开发者实证汇总（medium.com、stackoverflow.com），访问日 2026-12-17 | **重大改变**：调整 COL-01 为先评论后详情；废弃 `Reviews_DESC` 作大标签热度抽样，改用 `tags` 交集＋默认相关性/热销/近期组合；把 `appdetails` 间隔定在 1.6s。 |
| W5 | Steam 商店页年龄门 `birthtime` Cookie 失效原因 | Valve 因地区法规（如英国/澳大利亚合规）与安全策略改为服务端会话与登录态校验，客户端硬塞 `birthtime` Cookie 对强成人/年龄门页已不可靠。 | Steamworks/Steam 社区讨论与平台公告（steamgames.com、steamcommunity.com、steampowered.com），访问日 2026-12-17 | **确认判断**：不再浪费精力尝试绕过年龄门登录墙；将登录墙定为正常可预期的受阻状态，并借搜索行 `data-ds-tagids` 作有标注降级补充。 |
| W6 | `content_descriptors.ids` 1–5 含义 | `1`=Some Nudity or Sexual Content、`2`=Frequent Violence or Gore、`3`=Adult Only Sexual Content（严格成人限定）、`4`=Frequent Nudity or Sexual Content、`5`=General Mature Content。 | GitHub 与 Steam API 字段整理（github.com、substack.com），访问日 2026-12-17 | **改变细则**：提出分级成人标记（隔离 `3`/`4`、高亮 `1`/`2`/`5`），避免误杀探针 2 的免费换装作 3721180（仅 `ids:[5]`）。 |
| W7 | Steam Web API 使用条款与相似推荐端点 | [`steamcommunity.com/dev/apiterms`](https://steamcommunity.com/dev/apiterms) 规定每 Key 日限 **100,000 次**调用，要求合理缓存与避免滥用；官方相似推荐存在 `IStoreQueryService/MoreLikeThis/v1/` 与商店页 `/recommended/morelike/app/{appid}`（前者官方文档稀疏）。 | Steam Web API Terms of Use（[`steamcommunity.com/dev/apiterms`](https://steamcommunity.com/dev/apiterms)）、xpaw Steam Web API 列表（xpaw.me）、GitHub，访问日 2026-12-17 | **确认判断**：强化跨题材共享缓存与保守限速；相似推荐首期仅留可关停接口位，不列为必选主源。 |

### 9.2 外部检索未决项与拿不准项（回应 Q9）

1. **`IUserReviewsService/GetAppReviews/v1/` 在 `input_json` 正确枚举下的实网对账表现〔待核〕**：虽然官方文档证实 `languages` 为数组、`purchase_type=1` 为 All，但不同社区资料对 `EUserReviewsReviewType` 的整数取值（`0/1/2` vs 字符串）及 `input_json` 对免费作（如 3721180、1222670）的实际返回数未在本机实测。**影响模块**：`steam_client.py` 评论计数层、`collector.py` 过滤顺序。**保守处理与验证**：未验证前不锁定默认通道，交 **B0** 批用 6 款样本实跑验证。
2. **新评论接口高并发下的真实 429 阈值与单 Key 是否放宽匿名限流〔待核〕**：官方文档称带关联 Key 可获更高限流，但未公布匿名与普通个人 Web API Key（非发行商 Key）在连续数百至数千次调用时的精确速率上限。**影响模块**：`steam_client.py` 节流参数。**保守处理与验证**：默认匿名、保守间隔 0.8s，保留 `--use-key` 开关与连续 429 硬停续跑，绝不宣称单 Key 一定更稳。
3. **`search/results/` 组合参数兼容性（`tags=A,B` + `filter=topsellers` + `infinite=1` 与中文词在 `l=schinese&cc=cn` 下的返回）〔待核〕**：社区资料证实 `tags=A,B` 为 AND 交集且 `filter=topsellers` 存在，但是否与 `category1=998&infinite=1&count=100` 联用时触发截断或忽略 `tags` 未在 Step 0 实测。**影响模块**：`recall.py` 大宽标签抽样策略与中文增量对照。**保守处理与验证**：在 **B0** 顺手加 3–4 次只读探针（1 次双标签交集、1 次交集加 `filter=topsellers`、1 次中文词 `汉服`），若 `filter=topsellers` 不兼容则自动退回纯「标签交集＋默认相关性前 5 页＋`Released_DESC` 前 2 页」。
4. **`IStoreQueryService/MoreLikeThis/v1/` 与 `/recommended/morelike/app/{appid}` 的可用性与匿名权限〔待核〕**：官方文档参数不完整，且未实测是否需要登录态或特殊 Key。**影响模块**：`recall.py` 可选一跳相似推荐。**保守处理与验证**：首期默认关闭，不阻塞主线；若首轮召回后确实需要补搜，再单开微探针决定走 Web API 还是解析 `/recommended/morelike/` HTML。
5. **DSH 主运行时中 `PyYAML`、`openpyxl` 是否已安装〔待核〕**：本轮按只读约束未运行命令探测。**影响模块**：`config.py` 与 `exporter.py` 格式选型。**保守处理与验证**：默认按零第三方依赖的 TOML + HTML/CSV 规划，在 **B0** 验收阶段顺手由宿主确认已安装包清单。
6. **`content_descriptors.ids` 映射的官方文档原文出处〔待核〕**：W6 的 1–5 编号映射来自社区对 Steam API 的长期整理而非直接打开 Valve 枚举原文页（不过探针 2 实测 3721180 的 `ids:[5]` 配文 "Censored nudity without any naughty bits" 与 339800 的 `ids:[1,3,4,5]` 配 adult content 说明与该映射高度吻合）。**影响模块**：`collector.py` 成人分级标记。**保守处理与验证**：除 `ids` 编号外，同时保留原文 `notes` 与商店页标签交叉标记，并在人审表保留可见性与人工覆写入口。
