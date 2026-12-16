### 总体结论与前置审阅发现

本回执为 `SD-STEP0-20261216-01` 槽位 P 只读规划建议，供 DSH 审阅并冻结为授权施工单，不构成施工授权。

原方案（[Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L24-L45)）的探针拆解与判读逻辑成立，可直接指导 Step 0；但在 900 秒 worker 硬上限与纯标准库环境下有 **5 处必须在冻结施工单前收紧的缺口**：

1. **总耗时预算冲突**：方案预计执行 30–60 分钟、总计 45–75 分钟且探针 6 限时 30 分钟（[Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L34-L36)），超出 E 槽 900 秒（15 分钟）硬上限（[request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md#L37)）。冻结单必须将全流程网络预算压进 **600 秒（10 分钟）内**、探针 6 压缩为 **150 秒硬限时**，留出 300 秒写报告与自检。
2. **探针 4 样本来源不足**：方案要求从探针 2 的 6 款详情里挑 3–5 款「标题与前 20 标签均不含探针词、仅正文含该词」的已知游戏（[Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L30-L32)），但探针 2 含非游戏/DLC 负例，有效本体最多 4–5 款，极难自然满足三条件。需增加一步轻量候选补充（从宽标签首页另抽 8–12 款本体做程序化三条件筛查）。
3. **商店网页评论基准防循环对账**：方案要求用「商店评论页 English、全部购买来源、默认异常过滤下的可见总数」作基准（[Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L31)）。但在无浏览器的纯 HTTP 环境下，商店页静态 HTML 里的评价摘要可能受默认「仅 Steam 购买」或「全语种」影响，而页面交互切换筛选后调用的底层接口本身可能就是 `/appreviews/`（`〔待核〕`）。冻结单须要求 E 槽同时抓商店页静态 HTML 评价块并标注其页面明示口径，禁止拿 `/appreviews/` 返回值伪装成独立网页基准。
4. **探针 1 与探针 5 的宽标签数量差**：探针 1 核查 7 个标签（[Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L29)），探针 5 测 6 个宽标签（[L33](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L33)）。依据 [项目背景_Steam题材挖掘_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/项目背景_Steam题材挖掘_20261216.md#L80-L81)，`Animation & Modeling` 为 3D 建模软件（同形异义），冻结单应明确探针 5 的 6 个宽标签为：`Character Customization`、`Life Sim`、`Job Simulator`、`Shop Keeper`、`Cozy`、`Otome`。
5. **运行环境与编码限制**：环境只有 Python 3.12.14 + `lxml` + 标准库 `urllib`，无 `requests` 与 `bs4`（[request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md#L37)），且 `lxml.cssselect` 可能未装（`〔待核〕`）。冻结单应规定 HTML 解析一律用 `lxml.html` + 原生 XPath，文件读写与终端输出强制 UTF-8，且 `git status` 检查显式加 `-c core.quotepath=false` 避免 Windows 中文路径八进制转义。

---

### 一、分步执行计划与样本自选方案

#### 1. 执行顺序与时间/请求预算（总控 ≤ 720 秒）

探针 0 已按用户决定取消（[request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md#L16)），仅在实测记录保留一行取消注记，其余按 **1 → 样本筛选 → 2 → 3 → 4 → 5 → 6 → 汇总成稿** 顺序串行执行，每步落盘 JSON 证据，便于任一步遇阻时已得证据不丢。

| 步骤 | 对应探针与任务 | 目标输出文件（均在 `_scratch\Step0\`，最终汇总到 `过程记录\`） | 预计请求数 | 预计耗时 | 完成判据 |
|---|---|---|---:|---:|---|
| S1 | 探针 1：标签表基线 | `p1_tags.json`、`raw\p1_populartags_excerpt.json` | 1 | 5–10 秒 | HTTP 状态、标签总数、7 个目标标签 `tagid`/计数、5 个直接时尚词是否在表全部落盘 |
| S2 | 轻量公开样本发现（为探针 2/3 备选） | `s2_sample_selection.json` | 15–25 | 30–50 秒 | 锁定探针 2 的 6 款样本与探针 3 的 5 款样本（每款写明来源渠道与筛选校验值；缺口显式记 `gap`） |
| S3 | 探针 2：详情字段与商店页标签 | `p2_details.json`、`raw\p2_appdetails_*.json`、`raw\p2_store_*.html.txt` | 14–16 | 30–45 秒 | 6 款英文 `appdetails` + 6 款带 Cookie 商店页 + 1–2 款不带 Cookie 年龄门对照 + 2 款简中 `appdetails` 全部记录齐备度与 `a.app_tag` 分离结果 |
| S4 | 探针 3：评论口径对账与限流 | `p3_reviews.json`、`raw\p3_channels_excerpt.json` | 70–120 | 150–240 秒 | 5 款 ×（网页静态摘要 + 旧接口英/全 + 新接口匿名 + 新接口带 Key）对账完成；每可用通道完成慢到快限流测试（上限 30 次、遇首个 429/403 即停、冷却等待单通道总计 ≤ 60 秒） |
| S5 | 探针 4：关键词搜索深度、年龄偏好与节点结构 | `p4_search.json`、`raw\p4_search_*.html.txt` | 20–35 | 45–75 秒 | 凑足 3–5 款三条件正文样本（含必要补抽）并测 2–3 探针词命中与名次；记节点属性与 `category1=998` 效果；完成带/不带 `wants_mature_content=1` 差集对照 |
| S6 | 探针 5：宽标签翻页、重复与截断 | `p5_tag_paging.json`、`raw\p5_paging_log.jsonl` | 65–75 | 90–140 秒 | 6 个宽标签各取前 2 页；最大 1 个连续翻页至空页、连续重复页或 60 页/6000 行上限；记有效翻页参数、每页条数、重复起点、截断点与非本体混入率 |
| S7 | 探针 6：公开元数据快照摸底（硬限时 150 秒） | `p6_snapshot.json`、`raw\p6_github_meta.json` | ≤ 6 | 10–150 秒 | 仅查 `torpadeka/steam-games-dataset` 元数据、README、字段、许可与最新提交/更新月份，得出采用／不采用／无法访问结论，不下载数据本体 |
| S8 | 证据清单、实测记录成稿与本地复核 | `_scratch\Step0\evidence_manifest.json`、`过程记录\Step0_接口与数据源探针实测_20261216.md` | 0 | 90–150 秒 | 实测记录覆盖探针 0–6 与路线建议；清单含全量原始证据 SHA-256；通过全部冻结检查 |
| **合计** | — | — | **约 190–275** | **约 450–860 秒（典型 550 秒）** | 留足缓冲不撞 900 秒硬上限 |

#### 2. 样本自选规程（无旧 CSV、无用户给名单）

所有样本均须在 `s2_sample_selection.json` 与实测记录中列出 `appid`、`name`、获取它的公开搜索词或标签来源、以及程序化校验字段，找不到严格边界时保留最近可得样本并标 `缺口`。

- **探针 2（6 款详情样本）筛选方式**：
  - 公开检索 `search/results/` 拿候选：搜 `fashion`（带 `category1=998`）、搜 `dress up`（带 `maxprice=free&category1=998`）、搜 `fashion`（不带 `category1=998` 挑 1 款 DLC 或 Soundtrack），再从 `mature` 或 `tags` 搜索里（或用年龄门标记检查）挑 1 款带成人/年龄提示作。
  - **6 款构成与成立条件**：
    1. 免费时尚/换装作：`appdetails.is_free == true` 且 `type == "game"`；
    2. 年龄门/成人标记作：`appdetails.content_descriptors.ids` 非空或 `required_age >= 17`，且无 Cookie 请求商店页时观察是否跳 `/agecheck/` 或含年龄门表单；
    3. DLC 负例：`appdetails.type == "dlc"`；
    4. 非游戏负例：`appdetails.type` 为 `"music"` / `"demo"` / `"software"` / `"video"` 之一（若 1 次未命中则退回只留 DLC 负例并补 1 款普通时尚作，总计仍 6 款）；
    5. 普通时尚相关本体作 A、B：`type == "game"` 且 `is_free == false`，优先挑支持简中（`supported_languages` 含 Simplified Chinese）的 2 款顺带做简中 `appdetails` 对照。
- **探针 3（5 款评论样本）筛选方式**：
  1. **免费换装作**：直接复用探针 2 的样本 1（前提为有英文评论）。
  2. **多激活码独立作**：从时尚/模拟/休闲独立作候选中抽查 3–6 款，分别调旧 `/appreviews/{appid}?json=1&language=english&num_per_page=0` 的 `purchase_type=all` 与 `purchase_type=steam`。**成立条件**：`total_reviews(all) > total_reviews(steam)`（优先差值 ≥ 20 或占比 ≥ 10%），用实测差值客观证明存在非 Steam 激活码评论；若抽查 6 款全无差值，则记 `缺口` 并以差值最大者替代。
  3. **英文评论 99 侧临界作（`< 100`）**：在 `fashion` / `boutique` / `tailor` / `Shop Keeper` 搜索结果的中后段抽查最多 15 款本体，调 `num_per_page=0` 查英文评论数，优先选 **95–99**（理想恰好 99）；15 次内未命中 95–99 则选 `< 100` 中最接近 99 者（如 80–94）并在记录注明「未检得恰好 99，以最近可得值替代」。
  4. **英文评论 100 侧临界作（`>= 100`）**：同批抽查，优先选 **100–105**（理想恰好 100）；未命中则选 `>= 100` 中最接近 100 者（如 106–130）并记缺口。
  5. **高评论或年龄门作**：优先复用探针 2 的年龄门样本（若有英文评论），或选 1 款英文评论 ≥ 1,000 的时尚/生活模拟代表作。
- **探针 4（3–5 款正文深处已知游戏）筛选方式**：
  - 先用探针 2 已拉到的本体详情与前 20 `a.app_tag` 筛查；不足 3 款时，从 `Shop Keeper`、`Life Sim`、`Cozy`、`Otome` 宽标签首页再补抽 8–12 款本体拉 `appdetails` 与商店页 `a.app_tag`。
  - 预设 2–3 个英文探针词：1–2 个低噪声行业词（如 `boutique`、`tailor`、`runway`、`makeup` 中能命中正文者）+ 1 个高噪声词（`dress` 或 `modeling`，对照 [Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L32)）。
  - **程序化成立条件**（对每个 `(appid, word)` 校验并落盘）：
    - 条件 A：`re.search(rf"\b{word}\b", title, re.I)` 为假；
    - 条件 B：前 20 个 `a.app_tag`（小写化后）均不含 `word`；
    - 条件 C：`re.search(rf"\b{word}\b", about_the_game + " " + detailed_description, re.I)` 为真（优先仅在长描述而非 `short_description` 命中，并标注命中发生在 `short_description` 还是仅在长描述）。
  - 若补抽 12 款后仍凑不足 3 款，立刻停止继续扩抽，如实记录实际凑齐款数、已检样本总数与缺口原因。

---

### 二、探针脚本结构与取证方式

#### 1. 脚本与证据目录结构（全部位于 `_scratch\Step0\`）

```text
_scratch\Step0\
├─ common.py                  # HTTP 客户端(urllib)、Cookie/年龄门、限速退避、API Key 读取与双层脱敏、lxml XPath 封装
├─ run_step0.py               # 总入口（支持 --only s1..s7 分步重跑与总时长守卫）
├─ probe_1_tags.py            # 探针 1：tagdata/populartags/english
├─ probe_2_details.py         # 探针 2：样本发现(s2) + appdetails + 商店页 a.app_tag + 年龄门对照
├─ probe_3_reviews.py         # 探针 3：5 样本四通道对账 + 慢到快限流与冷却恢复
├─ probe_4_search.py          # 探针 4：正文深处搜索深度 + 节点结构 + mature Cookie 差集
├─ probe_5_tag_paging.py      # 探针 5：6 宽标签前 2 页 + 最大标签连续翻页截断
├─ probe_6_snapshot.py        # 探针 6：torpadeka/steam-games-dataset 元数据限时摸底
├─ p1_tags.json ... p6_snapshot.json   # 各探针结构化汇总 JSON
├─ evidence_manifest.json     # 原始证据与汇总文件的相对路径、字节数、SHA-256、采集 UTC/本地时间
└─ raw\                       # 原始响应节选（JSON 原文截断至 ≤ 32KB、HTML 仅存相关片段/前 8KB + 解析样本，严禁存评论正文与 Key）
```

#### 2. 原始响应节选与汇总规范

- **不存评论正文**：评论接口默认带 `num_per_page=0`（若新接口不支持 0 或仍返回少量 `reviews` 数组，落盘前代码强制剥离 `reviews` 正文字段，只留 `query_summary`、顶层元数据与 `reviews_returned_count = len(reviews)`，遵守 [Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L12)、[L18](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L18)）。
- **每条请求留痕**：每次请求在汇总 JSON 记 `url_redacted`、`http_status`、`elapsed_ms`、`final_url_redacted`、`response_headers_subset`（`Retry-After`、`X-RateLimit-*`、`Content-Type`、`Location` 等）、`error_state`（`ok` / `http_error` / `timeout` / `network_error` / `parse_error`，失败单独成态，**绝不填 0**）。
- **年龄门 Cookie 参考旧代码**：复用 [Steam_data_collector_0611.py](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L581-L587) 已用键名 `birthtime=536457600; lastagecheckage=1-January-1987; wants_mature_content=1; mature_content=1`；不带 Cookie 对照组使用干净无 Cookie 请求头。商店页 `a.app_tag` 提取按 [L601-L674](file:///C:/Agent/UR/Searchlight%20Division/Reference%20Tools/Steam_data_collector_0611.py#L601-L674) 的 6 层回退逻辑改写为 `lxml.html` XPath，并记录每款实际命中的层级编号。

#### 3. 请求限速、退避与总时长守卫

- 单次请求 `timeout=15` 秒（探针 6 为 `10` 秒）。
- **常规探针（探针 1/2/4/5）**：默认请求间隔 `0.6–1.0` 秒；遇网络超时或 5xx 最多重试 1 次（退避 3 秒）；**连续两次失败**或**遇 429/403** 立即停止该子探针并记录卡点（[Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L36)、[L44](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L44)）。
- **探针 3 限流节奏（严格控时）**：每个可用通道先完成 5 款对账（间隔 1.0 秒），随后按梯度提速（最多 30 次）：
  - 第 1–10 次：间隔 `1.0s`（~60 次/分）
  - 第 11–20 次：间隔 `0.5s`（~120 次/分）
  - 第 21–30 次：间隔 `0.2s`（~300 次/分）
  - 遇首个 `429` 或 `403` 立刻停发，记录触发序号、当前速率与响应头（含 `Retry-After`）；随后按 `5s → 15s → 30s` 最多试 3 次冷却恢复探测（累计等待 ≤ 50s，若 `Retry-After` 给出数值且 ≤ 45s 则优先按其等待），仍未恢复则记「50s 内未恢复」结束该通道。若 30 次均未触发限流，记「30 次（最高 ~300 次/分梯度）未触发限流」。
- **全局时间预算守卫**：`run_step0.py` 记录启动时间戳，进入每步前检查已耗时；若已达 660 秒（11 分钟），跳过剩余耗时网络步骤（在实测记录标「因总时长上限未实测」），优先确保落盘 `evidence_manifest.json` 与实测记录成稿。

#### 4. 新评论接口参数变化的受控探测

`IUserReviewsService/GetAppReviews/v1/` 的具体查询参数形态与枚举值在实测前属 `〔待核〕`（[astra独立咨询意见.md](file:///C:/Agent/UR/Searchlight%20Division/Project%20Background/%23%20Steam%20PC%20游戏题材挖掘管线｜astra独立咨询意见.md#L322)）。脚本按以下受控顺序探测（单 AppID，最多 3 次请求）：
1. 试标准扁平查询参数：`https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?appid=<id>&language=english&purchase_type=all&review_type=all&num_per_page=0`（无 Key / 带 Key 各测）；
2. 若返回 HTTP 400/404 或非预期结构，再试 Steam Service 常见的 `input_json` 形态：`?input_json={"appid":<id>,"language":"english","purchase_type":"all","review_type":"all","num_per_page":0}`（以及按 400 错误提示调整后的参数名或整数枚举，最多再试 1 次）；
3. 若连续 2–3 次仍 400/403/404 或超时，立即停测新接口，把完整脱敏 URL、状态码与响应体前 500 字符写入 `raw\p3_new_api_probe.json`，在实测记录中将新接口记为「参数/访问受阻（详见实测响应）」，不猜不编。

#### 5. API Key 安全读取与零泄露机制

- `common.py` 提供 `load_steam_api_key()`：只从 `Reference Tools\Steam API Key.txt` 读取并 `.strip()` 存在局部变量中，**不写入环境变量、不存进全局 config JSON、不打印长度以外的任何字符**。
- 所有日志、异常摘要、保存的 URL、响应节选在写盘和 stdout 打印前，强制经过 `redact(text, secret)`：
  1. 替换完整 `secret`（含大小写形式）为 `[REDACTED]`；
  2. 正则替换 `(?i)([?&]key=)[^&\s"']+` 为 `\1[REDACTED]`；
  3. 捕获 `urllib.error.HTTPError` / `URLError` 时，只取 `e.code`、`e.reason` 与经 `redact()` 清洗后的 `url` 与响应片段，禁止直接 `traceback.print_exc()` 落盘原始异常。

---

### 三、实测记录结构与判读映射

任务产物固定路径：`C:\Agent\UR\Searchlight Division\过程记录\Step0_接口与数据源探针实测_20261216.md`。

#### 1. 必须包含的章节与表头字段

1. **文首元数据**：实测日期与本地时间段、执行环境（Python 版本、已用库）、基线提交 `cec6c42`、总请求数、总耗时、口径声明（仅作 Step 0 接口与数据源探针，不涉及生产代码与商业归因；无 API Key 值）。
2. **一、探针总览与结论摘要**：一页总表（探针 0–6 状态：完成／部分完成／受阻／已取消；核心读数；对应原始证据路径）。
3. **二、探针 0：本地存量清点（已取消）**：一句话记明用户 2026-12-16 确认旧 `steam_data.csv` 与 `processed_games.json` 不存在，本项取消。
4. **三、探针 1：标签表基线**：
   - HTTP 状态、本次标签总数、与 Astra 历史读数 429 的对照；
   - 表 1-1：7 个目标宽标签（`标签名`｜`是否存在`｜`tagid`｜`本次计数`｜`是否进入探针 5`）；
   - 表 1-2：5 个直接时尚词（`Fashion`、`Makeup`、`Salon`、`Dress Up`、`Idol`）是否在表。
5. **四、探针 2：详情字段与商店页标签**：
   - 表 2-1（样本清单与来源）：`AppID`｜`名称`｜`样本角色`｜`筛选来源`｜`appdetails success`｜`type`｜`is_free`｜`release_date`｜`content_descriptors`；
   - 表 2-2（字段与标签核查）：`AppID`｜`核心文本/图字段齐备度（short/about/detailed/header/前4截图）`｜`genres数`｜`categories数`｜`a.app_tag数(≤20?)`｜`命中XPath层`｜`与categories是否分离`｜`简中详情结果`；
   - 年龄门对照小节：带 Cookie 与不带 Cookie 的 HTTP 状态、最终 URL（是否跳 `/agecheck/`）与 `a.app_tag` 差异。
6. **五、探针 3：评论口径对账与限流**：
   - 样本清单与缺口说明（注明 99/100 临界与多激活码实测差值）；
   - 基准口径说明：商店页静态 HTML 实际 URL、解析位置与页面明示的购买来源/语言口径（如静态页无法独立切到「English + 全部购买来源」，明确列出差异，不混同）；
   - 表 3-1（5 样本 × 多通道对账）：`AppID`｜`角色`｜`网页静态摘要(注口径)`｜`旧接口 en+all`｜`旧接口 all+all`｜`旧接口 en+steam(差值)`｜`新接口匿名`｜`新接口带Key`｜`一致判定与差异归因`；
   - 字段定义核实：逐项写清实测返回的 `query_summary.total_reviews`、`total_matching`、`num_reviews`（或新接口对应键名）确切含义，证明未把当前页条数当总数；
   - 表 3-2（限流与冷却）：`通道`｜`总试次`｜`首遇 429/403 位置`｜`触发前最高稳定速率(次/分)`｜`关键响应头`｜`冷却恢复结果`｜`单Key是否放宽`。
7. **六、探针 4：关键词搜索深度、年龄偏好与节点结构**：
   - 表 4-1（正文深处已知样本三条件核验与命中）：`AppID`｜`名称`｜`样本来源`｜`探针词`｜`词型(低噪/高噪)`｜`标题/前20标签均无(是/否)`｜`命中位置(short/长正文)`｜`搜索是否命中`｜`出现名次`｜`该词可见总数`；
   - 节点与过滤验证：每页行数、翻页与排序生效参数、`data-ds-appid` / `data-ds-tagids` 可用率、`category1=998` 是否滤除 DLC/非游戏；
   - 表 4-2（年龄偏好 Cookie 差集）：`查询词`｜`不带Cookie条数`｜`带wants_mature_content=1条数`｜`差集AppID数与示例`｜`成熟内容是否仅带Cookie可见`。
8. **七、探针 5：宽标签翻页、重复、截断与规模**：
   - 表 5-1（6 宽标签前 2 页）：`标签名`｜`tagid`｜`标签表计数`｜`生效翻页参数与每页条数(count=100生效?)`｜`首页唯一AppID`｜`前两页唯一AppID`｜`跨页重复数`｜`是否混入非游戏/DLC`；
   - 表 5-2（最大 1 个标签深度翻页）：`标签名`｜`实际翻页数`｜`停止原因(空页/重复页/60页上限/限流)`｜`累计行与唯一AppID`｜`首次出现跨页重复的页码`｜`最大可达唯一AppID vs 标签表计数`｜`截断点判断`。
9. **八、探针 6：公开元数据快照摸底**：
   - 表 6-1：`仓库`｜`可访问性`｜`最后更新月份`｜`距 2026-12-16 滞后月数`｜`许可`｜`关键字段(AppID/short/long/tags)`｜`行数与体积`｜`成人或分区裁剪说明`｜`结论(采用/不采用/无法访问)`。
10. **九、首期采集路线建议（供用户拍板）**：见下节判读映射。
11. **十、未验证项、样本缺口与原始证据索引**：逐条列出未验证/受阻项，并附 `_scratch\Step0\` 下所有证据文件相对路径清单。

#### 2. 路线建议的判读规则映射（严格按 [Step0_接口与数据源探针_方案_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针_方案_20261216.md#L38-L44)）

| 决策项 | 实测读数条件 | 推导出的一期路线建议 |
|---|---|---|
| 评论计数默认通道 | 新旧均与基准口径一致且稳定 | 优先选限流下吞吐更稳者作默认，计数封装于单一函数并保留双开关（若带 Key 明显放宽则默认带单 Key，否则默认匿名/旧接口中更稳者） |
| 评论通道单侧不可用 | 新接口不可用或带 Key 报错 | 明确标该通道「未验证/受阻」，暂用已验通且口径一致的通道，不猜未测通道的吞吐 |
| 关键词搜索正文匹配 | 找回率 `>= 4/5`（或样本不足 5 时按比例 ≥80%） | 按「正文可搜」处理，首期以英文词族搜索为主力之一 |
| 关键词搜索正文匹配 | 找回率 `<= 2/5`（或 ≤40%） | 按「主要停在标题与标签层」处理，首期改靠宽标签 + 高热度单品一跳相似推荐补搜 |
| 关键词搜索正文匹配 | 找回率 `3/5`（边界） | 记「边界」，建议阶段一前追加少量词再定 |
| 宽标签规模策略 | 可达上限明显小于标签表计数或单标签规模 > 3,000 | 逐个列出哪些宽标签可全量过百评门槛（新增预期可控）、哪些必须采用标签交集、排序分段或抽样 |
| 公开元数据快照 | 滞后 > 6 个月、许可不清、缺关键描述字段或清洗成本高 | 结论「不采用」，留第二期，首期走商店搜索 + 宽标签 + 反向扩搜主线 |
| 公开元数据快照 | GitHub 不可达或超时 | 结论「无法访问」，首期走商店搜索主线 |

#### 3. 只能标「未验证／未实测」的情形

- 任一通道因 403/429/参数不兼容/网络阻断未能跑通对账或限流（例如新接口带 Key 未通时，不得宣称「带 Key 放宽限流」）；
- 未凑齐严格 99 与 100 两侧临界样本时的「精确临界行为」；
- 纯 HTTP 抓取若无法独立模拟浏览器交互筛选后的商店网页评论总数，须把「浏览器交互筛选态基准」标为「未实测（无浏览器环境）」，只认静态 HTML 实际读数；
- 探针 5 若因限流提前中止或撞 60 页/6000 行硬上限，不得外推「全量无截断」；
- 探针 6 若 GitHub 不可达或超 150 秒限时，只写「无法访问／限时未完成」，不代判其时效与质量；
- 一切生产管线吞吐、全词族最终候选规模与模型提炼效果均属「未实测」。

---

### 四、冻结验收检查草案（供 `checks_run` 原样重跑）

为避免 E 槽「自写校验脚本自验」，建议由 DSH（宿主）在派 E 槽前，将只读校验脚本预置到项目内 `C:\Agent\UR\Searchlight Division\_tmp\verify_step0.py`。`_tmp/` 已被 [.gitignore](file:///C:/Agent/UR/Searchlight%20Division/.gitignore#L2) 忽略、不污染 git 仓库，且不在 E 槽允许写入路径内（E 槽只能写实测记录与 `_scratch\Step0\`，[request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md#L24-L26)）。

下面 3 条核心检查 + 1 条产物指纹取证均可在 `C:\Agent\UR\Searchlight Division` 原样执行：

#### 检查 1：仓库写界与唯一新增跟踪产物检查

- **命令**：
  ```powershell
  git -c core.quotepath=false status --porcelain=v1 -uall
  ```
- **预期退出码**：`0`
- **预期 stdout 摘要**：有且仅有唯一一行 `?? 过程记录/Step0_接口与数据源探针实测_20261216.md`（无任何 `M`/`D`/`A`/其他 `??` 行，证明未改治理文件、`Reference Tools\` 与其他项目文件）。
- **evidence_ref**：`过程记录/Step0_接口与数据源探针实测_20261216.md`

#### 检查 2：实测记录完整性、探针覆盖与路线建议检查（宿主预置脚本）

- **命令**：
  ```powershell
  C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe _tmp\verify_step0.py --mode report
  ```
- **预期退出码**：`0`
- **脚本检查逻辑（`_tmp\verify_step0.py --mode report`）**：
  1. 确认 `过程记录\Step0_接口与数据源探针实测_20261216.md` 存在、UTF-8 无错可读、字节数 ≥ 3,000；
  2. 正则检查必需章节/锚点全部出现：`探针 0`（含「已取消」）、`探针 1`、`探针 2`、`探针 3`、`探针 4`、`探针 5`、`探针 6`、`路线建议`（含 `首期采集路线建议` 或等价标题）、`未验证` 或 `缺口`；
  3. 检查关键技术读数锚点存在：至少含 1 个 AppID 列表、含 `total_reviews` 或 `total_matching`（分清总数字段）、含 `wants_mature_content`、含 `torpadeka/steam-games-dataset` 且带 `采用`／`不采用`／`无法访问` 结论之一；
  4. 检查 0 命中常见未填占位符（`[待填写]`、`TODO`、`TBD`、`FIXME`）；
  5. 提取文档中引用的 `_scratch\Step0\...` 路径（至少 ≥ 6 个），逐一核验文件存在且字节数 > 0。
- **预期固定输出文本（stdout）**：
  ```text
  STEP0_REPORT_CHECK: PASS
  report_bytes=<整数>
  sections_present=0,1,2,3,4,5,6,route,gaps
  placeholders_found=0
  referenced_evidence_files=<整数> (all_exist=true)
  ```
- **evidence_ref**：`过程记录/Step0_接口与数据源探针实测_20261216.md`

#### 检查 3：零凭据泄露与原始证据清单校验（宿主预置脚本）

- **命令**：
  ```powershell
  C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe _tmp\verify_step0.py --mode secrets-and-evidence
  ```
- **预期退出码**：`0`
- **脚本检查逻辑（`_tmp\verify_step0.py --mode secrets-and-evidence`）**：
  1. 读取 `Reference Tools\Steam API Key.txt` 进内存变量 `secret = text.strip()`（若文件缺失则报错退 1；**脚本全过程严禁打印 `secret` 或其任何子串**）；
  2. 递归扫描 `过程记录\Step0_接口与数据源探针实测_20261216.md` 及 `_scratch\Step0\` 下所有文件（按 UTF-8 `errors="ignore"` 读文本），核查：(a) `secret`（含大小写不敏感匹配）出现次数 == 0；(b) 正则 `(?i)[?&]key=[0-9a-f]{16,}` 出现次数 == 0；
  3. 读取 `_scratch\Step0\evidence_manifest.json`，校验合法 JSON、含 `files` 非空列表（至少涵盖 `p1_tags.json` 至 `p6_snapshot.json` 与 `raw\` 下节选），逐条重算每项 `sha256` 与 `bytes` 确认全部匹配、无缺失文件。
- **预期固定输出文本（stdout）**：
  ```text
  STEP0_SECRETS_EVIDENCE_CHECK: PASS
  scanned_files=<整数>
  secret_hits=0
  raw_key_param_hits=0
  manifest_files=<整数>
  manifest_sha256_mismatches=0
  ```
- **evidence_ref**：`_scratch/Step0/evidence_manifest.json`

#### 检查 4（取证）：任务产物 SHA-256 计算

- **命令**：
  ```powershell
  C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe -c "import hashlib,pathlib; p=pathlib.Path(r'过程记录\Step0_接口与数据源探针实测_20261216.md'); b=p.read_bytes(); print('ARTIFACT_SHA256='+hashlib.sha256(b).hexdigest()); print('ARTIFACT_BYTES='+str(len(b)))"
  ```
- **预期退出码**：`0`
- **预期 stdout 摘要**：两行固定键值对 `ARTIFACT_SHA256=<64位小写hex>` 与 `ARTIFACT_BYTES=<字节数>`。
- **evidence_ref**：`过程记录/Step0_接口与数据源探针实测_20261216.md`

---

### 五、风险与止损矩阵

| 风险类别 | 典型诱因 | 硬停手条件 | 止损与记录动作 |
|---|---|---|---|
| **越界写入** | 误写 `AGENTS.md`、`_TODO.md`、`CURRENT_STATE.md`、根目录 `.py` 或改动 `Reference Tools\` | 写入任何允许范围外路径即属越界 | 冻结单明列白名单（仅 1 个报告 + `_scratch\Step0\*`）；结束前必跑检查 1 |
| **凭据泄露** | `urllib` 异常栈打印完整带 `key=` 的 URL，或原始响应/调试日志落盘 `key` | 任一输出含密钥原文或未脱敏 `key=` | 统一走 `common.py` 的 `redact()`；收尾必跑检查 3，命中 > 0 立即清理重跑 |
| **网络失败／限流／登录墙** | Steam 返回持续 429/403、代理或本地网络不通、GitHub 不可达、商店页触发登录墙 | 限流测试遇首个 429/403 即停该通道；其他通道连续 2 次失败即停 | 停止该通道，不再反复重试；保留实际 HTTP 状态码、响应头与脱敏 URL，按「受阻／无法访问」写进实测记录 |
| **样本条件不成立** | 无旧 CSV 时找不到恰好 99/100 评、找不到多激活码差值、或凑不足 3 款正文深处样本 | 达到各步预设抽查上限（临界 15 款、多激活码 6 款、正文补抽 12 款） | 立即停抽，选用最近可得样本并在实测记录单列「样本缺口」，不编造、不篡改口径 |
| **900 秒超时** | 探针 3 冷却等待过长、探针 5 串行过慢、或探针 6 死等 GitHub | `run_step0.py` 累计耗时达到 660 秒（探针 6 单独达到 150 秒） | 中止未跑完的网络探针，跳过并标「因时长上限未实测」，用已落盘 JSON 立即生成实测记录与清单 |
| **Windows 编码与 HTML 解析异常** | PowerShell 默认 GBK 报错、Steam HTML 改版导致 XPath 返回空、`lxml.cssselect` 缺失 | 遇到编码异常或 XPath 全 6 层为空 | 所有读写强制 UTF-8；一律用原生 XPath 不用 `cssselect`；解析为空时存原始 HTML 前 8KB 供排查，记录 `parse_error` 而不当 0 |

---

### 六、回滚点与回滚方式

- **基线回滚点**：仓库 `C:\Agent\UR\Searchlight Division` 提交 `cec6c42`（初始工作树干净，[request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md#L13)）。
- **允许的定点回滚方式**（仅针对本任务新增的未跟踪产物）：
  1. 回退主产物：若需撤销或重做，仅删除未跟踪文件 `过程记录\Step0_接口与数据源探针实测_20261216.md`（例如 PowerShell `Remove-Item -LiteralPath '过程记录\Step0_接口与数据源探针实测_20261216.md'`）；
  2. 清理本轮临时探针：仅清理 `_scratch\Step0\` 下本轮脚本与临时件（仅在确认不留证据时操作）；
  3. 验证回滚干净：运行 `git -c core.quotepath=false status --porcelain=v1 -uall` 返回空，且 `git rev-parse --short HEAD` 仍为 `cec6c42`。
- **明确禁止**：禁止使用 `git clean -fdx`、`git clean -fX` 或 `git reset --hard` 之类会误删 `_tmp\`、`_scratch\` 或 `.gitignore` 中 `Reference Tools/Steam API Key.txt` 的命令。

---

### 七、交给 R 槽的交接要点

E 槽完成后，DSH 组装交给 R 槽的复核包须包含以下 5 项齐备材料：

1. **规范产物路径与指纹**：任务表 `artifact` 列、侧车路径键与 R 槽 `reviewed_artifacts` 统一使用相对 `C:\Agent\UR` 的正斜杠路径 `Searchlight Division/过程记录/Step0_接口与数据源探针实测_20261216.md`（[request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md#L14)），并附检查 4 算出的 64 位 `SHA-256` 与精确字节数。
2. **原始证据清单**：附上 `_scratch\Step0\evidence_manifest.json` 的路径及汇总条数，确保 R 槽能按路径直接抽核 `p1_tags.json`–`p6_snapshot.json` 与 `raw\` 下的脱敏响应节选（含评论正文剥离证明）。
3. **冻结检查原始读数**：附上检查 1、2、3、4 的完整命令、退出码与完整 stdout 摘要（证明零越界变更、零占位符、零凭据泄露、清单 SHA-256 全匹配）。
4. **残留缺口与未验证项清单**：显式摘出本轮所有未测通通道、未能凑齐严格边界的样本替代说明、无浏览器条件下的网页基准口径差异，以及受限时或网络阻断影响的探针项，供 R 槽核对实测记录是否如实标注、未越界外推。
5. **路线建议与读数一致性对照指针**：指出实测记录第九节每条路线建议分别对应哪几个探针表与判读规则，方便 R 槽只读抽检「读数 → 判读 → 建议」三段链条是否闭合。

---

### 八、拿不准与待实测项汇总（`〔待核〕`）

以下 5 点在当前只读规划阶段无法提前断定，需在冻结单中明示或在 E 槽实跑时落地核实：

1. **`IUserReviewsService/GetAppReviews/v1/` 实际请求形态与枚举编码〔待核〕**：究竟接受扁平参数还是 `input_json`，以及 `purchase_type` / `review_type` 是字符串还是整数枚举，需由 E 槽按第二节第 4 点做最多 3 次受控探测核实。
2. **商店页静态 HTML 评论摘要与「English + 全部购买来源」的一致性〔待核〕**：无浏览器环境下，直接抓 `store.steampowered.com/app/{appid}/?l=english` 拿到的评价数字可能默认绑定「仅 Steam 购买」或「全语种」，需 E 槽实测记录页面文字标注，防止循环对账。
3. **`search/results/` 的翻页参数与 `count=100` 上限〔待核〕**：`infinite=1&start=0&count=100`（JSON 含 `results_html`）与传统 `page=N` 哪个稳定、服务端是否把 `count=100` 压回 50 或 25，需探针 4/5 实跑确认。
4. **`lxml.cssselect` 是否安装与本地出口访问 Steam / GitHub 的连通性〔待核〕**：规划已规避 `cssselect` 改用原生 XPath；但执行环境的 Steam Web API / 商店页 / GitHub 连通性与代理环境无法在只读阶段验证，需依靠第五节连续两次失败即停规则兜底。
5. **宿主预置校验脚本 `_tmp\verify_step0.py` 的落位时机〔待核〕**：按第四节建议，该脚本应由 DSH 在冻结施工单并派发 E 槽前先写入 `_tmp\verify_step0.py` 并自测语法；若 DSH 希望不新增 `_tmp\` 文件而改由纯命令行内联，可将检查 2/3 改为内联 `python.exe -c`，但脚本预置版更易审计且复用性更高，由 DSH 冻结时拍板。
