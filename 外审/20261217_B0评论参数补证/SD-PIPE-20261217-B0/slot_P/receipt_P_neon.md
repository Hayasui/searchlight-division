## 总体结论（结论先行）

本回执为 `SD-PIPE-20261217-B0` 槽位 P 只读规划建议，供 DSH 审阅并冻结为路线 A 授权施工单，不构成施工授权，不含结案判词。

结合 [request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/request_P.md#L17-L41)、[Step0_接口与数据源探针实测_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L98-L136)、[probe_3_reviews.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_reviews.py#L77-L92) 及本轮对 Steamworks 文档的复核，B0 补证目标清晰、体量可控，预计只读请求 **38–50 次**、总耗时 **≤ 350 秒**（低于 450 秒预计与 900 秒 E 槽上限）。

动手前有 **3 处直接影响施工准确性的关键发现**，须写进冻结施工单：

1. **`purchase_type` 整数枚举在公开二手资料中存在 `0`/`1` 互换冲突〔拿不准，必先实证〕**：Steamworks 文档说明 `purchase_type` 默认值为 `k_EUserReviewsPurchaseType_Steam`（Protobuf 默认枚举值通常为 `0`，因此上轮回执 [receipt_Neon_管线搭建需求_20261217.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261217_管线搭建规划_Neon/receipt_Neon_管线搭建需求_20261217.md#L113) 记为 `0=Steam, 1=All, 2=NonSteam`），但部分社区封装与示例文档写成 `0=All, 1=Steam, 2=NonSteam`。B0 **不可直接硬写死 `purchase_type=1` 跑主矩阵**，必须先用免费样本 `3721180`（Step 0 静态页 `All Reviews 127`，旧扁平参数报 `0`，见 [Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L98)）做 **3 次（上限 5 次）受控枚举探测**，实测 `0`/`1`/`2` 哪个让读数从 `0` 跃升至近 `127`，锁定 `PT_ALL` 与 `PT_STEAM` 后再展开主矩阵。
2. **Step 0 早期预检与正式脚本的错配位置已核实**：[probe_3_reviews.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_reviews.py#L77-L92) 与 [L503-L513](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_reviews.py#L503-L513) 全部以扁平查询串传 `language`（单数）和字符串 `purchase_type="all"`、[p3_new_api_probe.json](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/raw/p3_new_api_probe.json#L1) 仅录了扁平探针；即便早期预检试过 `input_json`（[Step0 实测](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L136)），传入的也是错配字段名，才会全员退回默认值。同时为排除跨日新增评论干扰，B0 应顺手重抓一次 6 款主样本的当日商店静态摘要作为同日对照。
3. **脚本须与 `_scratch/Step0/` 物理隔离并加固脱敏**：[common.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/common.py#L16) 硬编码输出路径指向 `_scratch/Step0`，且 [L50-L56](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/common.py#L50-L56) 的 `key%3D` 脱敏只匹配十六进制且未覆盖 JSON 内 `"key"` 字段。B0 应在 `_scratch/B0/` 下新建独立脚本，不导入不改动 `_scratch/Step0/`，并在内存层采用**白名单字段提取**确保 `reviews` 数组永不落盘。

---

## 一、精确请求构造与执行顺序

### 1.1 通用 HTTP 与运行环境约束

- **Python 解释器**：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe`（3.15.2，与 [request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/request_P.md#L15) 一致）；网络与解析仅用标准库 `urllib.request`、`urllib.parse`、`json` 与 `lxml.html`，强制 UTF-8 无 BOM 写盘。
- **请求头与超时**：
  - `User-Agent`: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36`
  - `Accept-Language`: `en-US,en;q=0.9`（仅中文对照核查 `l=schinese&cc=cn` 时可改为 `zh-CN,zh;q=0.9,en;q=0.8`）
  - `Accept`: 评论 API 用 `application/json, */*`；商店页与搜索页用 `text/html,application/json,*/*`
  - 单次 `timeout=15.0` 秒；仅对 `timeout` 或 HTTP `5xx` 退避 3 秒重试最多 1 次；**遇 HTTP `429`/`403` 绝不硬撞**，立即停止该子段并记响应头。
- **节流间隔**：评论 API 每次间隔 **0.8 秒**；商店静态页与搜索接口每次间隔 **1.5 秒**。

### 1.2 新评论接口 `input_json` 精确构造

- **基础端点**：`https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/`
- **编码方式**：
  1. 构造载荷字典 `payload`（紧凑序列化：`json.dumps(payload, separators=(",", ":"), ensure_ascii=True)`）；
  2. 用 `urllib.parse.urlencode({"input_json": payload_str})` 编码进查询串；
  3. 带单 Key 通道时，把 `key` 放在 `input_json` **外层**查询参数（`?key=<SECRET>&input_json=...`，不放进 `input_json` 内部），请求后记录 URL 时经脱敏替换为 `key=[REDACTED]`。
- **字段名、类型与初始枚举**：

| 字段名 | JSON 类型 | 计划取值 | 说明与待核点 |
|---|---|---|---|
| `appid` | `int`（uint32） | 如 `3721180` | 必填，整数非字符串 |
| `languages` | `list[str]` | `["english"]` 或 `["all"]` | 复数数组，非旧版 `language` |
| `purchase_type` | `int`（int32） | 先由前置探测实证 `0`/`1`/`2` 映射到 `PT_ALL` 与 `PT_STEAM` | **〔拿不准〕** 公开资料对 `0`/`1` 归属矛盾，前置探测直接用 `3721180` 物理锁定 |
| `review_type` | `int`（int32）或省略 | 主矩阵省略（默认 `All`）；语义微测加测 `0` 验证是否与缺省一致 | **〔拿不准〕** 文档称默认 `k_EUserReviewsReviewType_All` 且仅首页 `All` 返回 `total_reviews` |
| `filter` | `int`（int32）或省略 | 主矩阵省略（默认 `0=Helpful`）；语义微测抽 1 款对照 `1`（Recent） | 核实 `total_reviews` 是否与排序无关而 `total_matching` 随之变化 |
| `filter_offtopic_activity` | `bool` | 默认 `true`；语义微测抽 1 款对照 `false` | **〔拿不准〕** 若报 400 则在探测兜底改试整数 `1` 或省略 |
| `num_per_page` | `int`（uint32） | 固定 `1` | 压小响应体，同时验证 `reviews_returned_count <= 1`（对比 Step 0 传 `0` 退回 20） |

### 1.3 分阶段执行顺序与预算控制

按以下 6 步串行执行，预计总请求 **38–50 次**，网络墙钟 **≤ 120 秒**：

1. **阶段 0：运行环境核验（0 次请求，本地）**
   - 用 3.15.2 解释器读取 `sys.version`、`sys.executable`，分别导入并读取 `lxml.__version__`、`yaml.__version__`、`openpyxl.__version__`（按 [request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/request_P.md#L30)），写入汇总 JSON 与报告文首。
2. **阶段 1：前置受控枚举/形状探测（计划 3 次，硬上限 5 次）**
   - 选免费样本 `3721180`（匿名）依次发 3 次请求：
     - `P1`：`{"appid":3721180,"languages":["all"],"purchase_type":0,"num_per_page":1,"filter_offtopic_activity":true}`
     - `P2`：`{"appid":3721180,"languages":["all"],"purchase_type":1,"num_per_page":1,"filter_offtopic_activity":true}`
     - `P3`：`{"appid":3721180,"languages":["all"],"purchase_type":2,"num_per_page":1,"filter_offtopic_activity":true}`
   - **判读与锁定**：比较 `P1`/`P2`/`P3` 的 `query_summary.total_reviews`：
     - 数值接近商店静态 `All Reviews 127`（明显 > 0）者锁定为 `PT_ALL`；
     - 数值为 `0`（与 Step 0 默认退回行为一致）者锁定为 `PT_STEAM`；
     - 第三个枚举值记为 `PT_NONSTEAM`（若 `P1`–`P3` 中出现两组相同值，追加 1 次用 `2347910` 在两个候选值间区分，计入 5 次上限）。
   - **受阻兜底（仅当 P1–P3 出现 HTTP 400 或三者全为 `0` 时触发，最多追加 2 次，总计 ≤ 5 次）**：
     - `P4`：移除 `filter_offtopic_activity`，发 `{"appid":3721180,"languages":["all"],"purchase_type":1,"num_per_page":1}`（排查布尔字段兼容性）；
     - `P5`：试整数 `filter_offtopic_activity: 1` 或字符串枚举 `purchase_type: "all"`（若 P4 仍 400 或为 0）。
   - **停止线**：满 5 次仍全部 400/异常或 `total_reviews` 仍全为 `0`，立即停止探测，**跳过阶段 2 与阶段 3 中依赖 `PT_ALL` 的批量对账**（仍执行阶段 5 轻量核查），把脱敏响应与状态写入报告并判 B0 为「受阻」。
3. **阶段 2：80–120 区间临界补样（可选，预算上限 9 次请求）**
   - 详见第二节，最多搜 1 页 + 抽检 6 款 + 命中者最多 2 款 `appdetails` 验型；未命中即停记缺口。
4. **阶段 3：主矩阵对账 + 语义微测 + 带 Key 对照（约 25–33 次请求）**
   - 对 6 款主样本 + 补样命中样本（合计 6–8 款）：
     - **匿名 3 组合**（每款 3 次，注：`3721180` 在阶段 1 已跑过的 `all+PT_ALL` 可复用或重跑标注，合计 18–24 次）：
       1. `en_all_purchase`：`languages=["english"], purchase_type=PT_ALL, num_per_page=1, filter_offtopic_activity=true`
       2. `all_all_purchase`：`languages=["all"], purchase_type=PT_ALL, num_per_page=1, filter_offtopic_activity=true`
       3. `en_steam_only`：`languages=["english"], purchase_type=PT_STEAM, num_per_page=1, filter_offtopic_activity=true`
     - **当日商店静态基准同步**（6–8 次，每款 1 次，间隔 1.5s）：`GET https://store.steampowered.com/app/{appid}/?l=english&cc=us`（无 Cookie），沿用 [probe_3_supplement.py](file:///C:/Agent/UR/Searchlight%20Division/_scratch/Step0/probe_3_supplement.py#L20-L35) 规则排除 `Recent Reviews`，精确记录 `All Reviews` 或 `English Reviews` 原文与数字。若遇登录墙或 429 则记异常并回退标注 Step 0 昨日基准。
     - **带单 Key 精简对照**（4 次）：仅选 2 款代表样本——`3721180`（免费作）与 `1222670`（高评英文基准），各跑 `en_all_purchase` 与 `all_all_purchase`（`?key=<SECRET>&input_json=...`），验证带 Key 是否与匿名读数一致、缓存头是否由 `public` 变 `private`。
     - **字段语义微测**（3 次）：仅对 `1222670`（匿名）补测：
       1. `en_all_purchase` + `filter=1`（Recent）——验证 `total_reviews` 是否不变、`total_matching` 与 `day_range_used` 如何变化；
       2. `en_all_purchase` + `filter_offtopic_activity=false`——验证异常评价过滤对 `total_reviews` 是否有差值；
       3. `en_all_purchase` + `review_type=0`——验证显式传 `0` 是否与缺省行为一致。
5. **阶段 4：顺手轻量核查（固定 5 次请求，严控在 4–8 次内，间隔 1.5s）**
   - `S1`（双标签交集 A）：`https://store.steampowered.com/search/results/?tags=10235,91114&category1=998&l=english&cc=us&start=0&count=100&infinite=1`（Life Sim `10235` + Shop Keeper `91114`）。验证：`total_count` 是否明显小于 `min(8007, 2479)=2479`，且解析返回行 `data-ds-tagids`，统计同时包含 `10235` 和 `91114` 的比例（证实 AND 逻辑）。
   - `S2`（双标签交集 + `filter=topsellers`）：在 `S1` 基础上加 `&filter=topsellers`。验证：是否返回 HTTP 200 与有效行、`total_count` 是否合理、返回行 `data-ds-tagids` 是否仍同时含 `10235` 与 `91114`（确保 `topsellers` 没有忽略 `tags`）、前 10 行顺序相对 `S1` 是否发生变化。
   - `S3`（第二组双标签 + `filter=topsellers`）：`tags=97376,4747&filter=topsellers&category1=998&l=english&cc=us&start=0&count=100&infinite=1`（Cozy `97376` + Character Customization `4747`），确认兼容性非单标签偶发。
   - `S4`（中文词简中区）：`term=汉服`（URL 编码为 `%E6%B1%89%E6%9C%8D`）+ `&category1=998&l=schinese&cc=cn&start=0&count=100&infinite=1`，记 `total_count`、返回行数、前 5 行 AppID 与标题。
   - `S5`（中文词英文区对照）：同 `S4` 但改 `l=english&cc=us`，对比两区对同一中文词的命中量与重合度。
   - 若其中某次遇 429/异常，立即停阶段 4 并如实记录，不阻塞 B0 主结论。
6. **阶段 5：证据清单落盘、报告成稿与自检**
   - 写 `_scratch/B0/evidence_manifest.json`，撰写 `过程记录/B0_评论接口参数补证_20261217.md`，并执行 4 条冻结验收检查。

---

## 二、样本清单与 80–120 区间补样规则

### 2.1 六款必测主样本（全部对照 Step 0 历史基准）

依据 [request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/request_P.md#L23) 与 [Step0_接口与数据源探针实测_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L98-L123)：

| AppID | 名称 | 角色与是否免费 | Step 0 商店静态基准（2026-12-16） | Step 0 旧扁平新接口读数 | 本轮核心验证问题 |
|---|---|---|---|---|---|
| `3721180` | Dress-Up With Helene: Deluxe! | 免费换装作（`is_free=true`） | `All Reviews: 127`（[L98](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L98)） | `0`（[L98](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L98)） | **枚举探测主探针**：正确 `PT_ALL` 是否从 `0` 恢复至近 `127` |
| `2347910` | Seal: WHAT the FUN | 免费换装作（`is_free=true`） | `All Reviews: 513`（[L118](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L118)） | `80`（[L118](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L118)） | `all+PT_ALL` 是否吻合 `513`；`en+PT_ALL` vs `en+PT_STEAM` 差值 |
| `2876240` | DIY Fashion Star | 低评付费时尚作（`is_free=false`） | `All Reviews: 9`（[L119](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L119)） | `5`（[L119](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L119)） | 差值 4 是非英文评论还是非 Steam 激活码 |
| `400220` | Bass Blocks | 99 侧替代（`is_free=false`） | `All Reviews: 11`（[L120](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L120)） | `10`（[L120](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L120)） | `all+PT_ALL` 是否对上 `11` |
| `463220` | Dungeon of Zolthan | 100 侧替代（`is_free=false`） | `All Reviews: 389`（[L121](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L121)） | `170`（[L121](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L121)） | 219 差值由 `PT_ALL`（外部激活码）还是 `languages=["all"]` 解释 |
| `1222670` | The Sims™ 4 | 高评免费作（`is_free=true`） | `English Reviews: 108,849`（[L122](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L122)） | `46,531`（[L122](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_接口与数据源探针实测_20261216.md#L122)） | **唯一权威英文基准**：`en+PT_ALL` 是否吻合 `108,849` |

### 2.2 可选 80–120 区间临界补样规则

- **筛选入口**：仅在阶段 1 锁定 `PT_ALL` 后触发；发 **1 次**公开搜索 `search/results/?term=fashion&category1=998&l=english&cc=us&start=50&count=100&infinite=1`，剔除上述 6 款主样本。
- **抽查与停止上限**：从返回行中依次抽取最多 **6 款**（优先页面 HTML 中评论提示含 `Positive`/`Mixed` 且非空白者，无提示则按顺序取），用 `languages=["english"], purchase_type=PT_ALL, num_per_page=1` 查询 `total_reviews`；若命中 `80 <= total_reviews <= 120` 即收入候选池（最好含 1 款 `80–99` 与 1 款 `100–120`，总计最多收 **2 款**，收满 2 款即停抽）。
- **验型**：仅对收入的 1–2 款调用 `appdetails?appids=<id>&l=english&cc=us` 确认 `type == "game"` 与 `coming_soon != True`，随后补跑 `all+PT_ALL`、`en+PT_STEAM` 与当日商店静态页。
- **缺口记录**：若抽满 6 款仍无命中或遇 429，立刻停补样并在报告「未验证项与样本缺口」中如实写明已抽查的 AppID、读数与未命中原因，不追加翻页。

---

## 三、脚本、证据落点与双防线安全机制

### 3.1 文件落点清单（严格限定在允许写界内）

- **主报告**（唯一未跟踪进仓库文档目录的文件）：`过程记录/B0_评论接口参数补证_20261217.md`（UTF-8 无 BOM）。
- **脚本与证据**（全部放 `_scratch/B0/`，已被 `.gitignore` 忽略，不碰 `_scratch/Step0/`）：
  - `_scratch/B0/b0_common.py`：HTTP 请求器（含重定向链、状态与耗时统计）、三层脱敏函数 `redact()`、白名单评论剥离函数、UTF-8 读写与 `sha256` 工具。
  - `_scratch/B0/run_b0_probe.py`：完整执行入口，支持单次跑完阶段 0–5 并输出脱敏运行摘要。
  - `_scratch/B0/b0_summary.json`：全量结构化读数，包含 `meta`（日期、解释器与三包版本、基线 `5e24413`、总请求数、总耗时 `elapsed_sec`）、`shape_probe`、`locked_enums`、`critical_supplement`、`reconciliation[]`、`semantic_checks`、`key_comparison`、`lightweight_search_checks`、`verdict_inputs`、`gaps[]`、`requests[]`（每条含 `label`、`phase`、`url_redacted`、`http_status`、`elapsed_ms`、`error_state`、`response_headers_subset`）。
  - `_scratch/B0/raw/b0_shape_probe.json`：阶段 1 探测 3–5 次的白名单脱敏响应。
  - `_scratch/B0/raw/b0_reviews_excerpts.json`：阶段 3 主矩阵、带 Key 对照与语义微测的白名单脱敏响应。
  - `_scratch/B0/raw/b0_web_baselines.json`：6–8 款样本当日商店静态页摘要文本、`data-tooltip-html` 与摘要前后 1.5KB 节选（不存整页 HTML）。
  - `_scratch/B0/raw/b0_search_checks.json`：阶段 4 五次轻量搜索核查的 `total_count`、返回行数、前 10 行 `appid`/`title`/`data-ds-tagids` 及交集命中率统计。
  - `_scratch/B0/evidence_manifest.json`：格式沿用 Step 0（[Step0_子代理施工单_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_子代理施工单_20261216.md#L42)），`files` 数组列出 `_scratch/B0/` 下除本清单外全部文件，每项含相对项目根的正斜杠 `path`、`bytes`、`sha256`（64 位小写 hex）。

### 3.2 评论正文剥离与凭据脱敏硬措施

1. **零评论正文（白名单提取，不用黑名单）**：
   - 解析 `GetAppReviews` 返回 JSON 后，立刻通过专用函数 `extract_review_meta(js)` 只提取：
     - `top_level_keys`: `list(js.keys())`
     - `response_keys`: `list(resp.keys())`
     - `query_summary`: 仅保留标量键值（`num_reviews`, `review_score`, `review_score_desc`, `total_positive`, `total_negative`, `total_reviews`）
     - `total_matching`, `day_range_used`, `success`
     - `cursor_present`: `bool(resp.get("cursor"))`（或仅留长度，避免冗余）
     - `reviews_returned_count`: `len(resp["reviews"]) if isinstance(resp.get("reviews"), list) else None`
   - 原始响应字符串 `r["text"]` 与 `resp["reviews"]` 数组**只驻留局部变量，永不写入任何 JSON、日志或报错摘要**（解析失败时仅落盘 `parse_error` 类型与不含评论体的前 120 字节错误头）。
2. **零凭据泄露（三层防线）**：
   - `Reference Tools\Steam API Key.txt` 仅在带 Key 通道函数内读取为局部 `secret`，绝不打印到 stdout/stderr、绝不拼入异常文本。
   - 升级版 `redact(text, secret)` 同时执行 4 条替换：① `re.sub(re.escape(secret), "[REDACTED]", s, flags=re.I)`；② `(?i)([?&]key=)[^&\s"'<>]+` → `\1[REDACTED]`；③ `(?i)(key%3D)[^&\s"'<>]+` → `\1[REDACTED]`；④ `(?i)("key"\s*:\s*")[^"]+(")` → `\1[REDACTED]\2`。
   - 所有文件写入入口强制经过 `redact()`，且脚本结束前自扫 `_scratch/B0/` 全部文件与报告。

---

## 四、实测记录章节、表头与 B0 结论量化判读规则

### 4.1 报告章节与必需表头

`过程记录/B0_评论接口参数补证_20261217.md` 按以下 8 节编排，中文、结论先行：

- **文首元数据**：实测日期与本地时段、Python 3.15.2 路径与精确版本、`lxml`/`PyYAML`/`openpyxl` 可导入版本（并明注本机 3.12.14 仅作对照无需安装）、基线提交 `5e24413`、总请求数、总耗时、无 Key 值与无评论正文口径声明。
- **一、B0 结论摘要**：开篇一句给出明确档位判定（「可用」／「需降级或人工核验」／「受阻」），逐一给出四问答案（默认主源、`purchase_type` 差异、双源开关去留、过滤顺序）。
- **二、前置枚举与请求形态探测**：表列 `探测编号 | AppID | input_json 载荷 | HTTP 状态 | total_reviews | total_matching | reviews_returned_count | 枚举判读`，明示实证锁定的 `PT_ALL` 与 `PT_STEAM` 整数值。
- **三、样本清单与临界补样**：表列 6 款主样本角色与 Step 0 对照，另列 80–120 区间补样抽查清单与命中/缺口结果。
- **四、参数对照矩阵与逐款对账表**（核心表）：
  - 表头：`AppID | 名称 | 免费 | Step 0 静态基准(口径) | 当日静态基准(口径) | Step 0 旧读数 | 本次 en+PT_ALL | 本次 all+PT_ALL | 本次 en+PT_STEAM | 匿名=带Key | 与当日基准差值与归因`
  - 另附 `en+PT_ALL` 相对 `en+PT_STEAM` 差值分析（区分免费作与付费作）。
- **五、字段语义核实与限流/错误状态**：核实 `total_reviews`、`total_positive + total_negative`、`num_reviews`、`total_matching`、`day_range_used`、`reviews_returned_count`、`filter=0 vs 1`、`filter_offtopic_activity=true vs false`、`review_type=0 vs 缺省`；汇总 HTTP 状态分布、`Cache-Control`（匿名 vs 带 Key）与是否遇 429/403/重试。
- **六、顺手轻量核查结果**：表列 `编号 | 查询参数摘要 | HTTP 状态 | total_count | 返回行数 | 双标签 AND 命中率 / 与默认排序差异 | 结论`，覆盖 `tags=10235,91114`、`+filter=topsellers`、`tags=97376,4747+filter=topsellers` 与 `汉服`（`l=schinese&cc=cn` vs `l=english&cc=us`）。
- **七、对阶段一规格的落地建议**：明确 `steam_client.py` 评论接口锁定参数、过滤顺序建议、是否保留异常/抽核双源开关、`recall.py` 宽标签交集与热销/中文对照配置建议。
- **八、未验证项、样本缺口与原始证据索引**：如实列全部未实测项、缺口与 `_scratch/B0/` 全量文件列表。

### 4.2 B0 结论三档量化判读规则

| 判定档位 | 触发条件（全部实测数据说话，不拍脑袋） | 对阶段一规格的对应决策 |
|---|---|---|
| **可用（锁定为主源）** | 同时满足：① 阶段 1 锁定有效 `PT_ALL`，`3721180` 与 `2347910` 的 `all+PT_ALL` 均不再报 0/腰斩，与当日商店 `All Reviews` 偏差 ≤ 10%（或绝对差 ≤ 5）；② 唯一英文基准 `1222670` 的 `en+PT_ALL` 与当日商店 `English Reviews` 偏差 ≤ 5%（或剩余微差可由 `filter_offtopic_activity` 解释）；③ 其余 4 款的 `all+PT_ALL` 与当日商店 `All Reviews` 偏差均 ≤ 10%（或 ≤ 5 条），且各款满足单调性 `en+PT_STEAM <= en+PT_ALL <= all+PT_ALL`（容许并发 1–2 条实时抖动）；④ 匿名与带 Key 读数一致（容许 ±2 条实时抖动），`num_per_page=1` 时 `reviews_returned_count <= 1`。 | 锁定 `IUserReviewsService/GetAppReviews/v1/`（`input_json`、`languages=["english"]`、`purchase_type=PT_ALL`、`filter_offtopic_activity=true`、`num_per_page=1`、默认匿名）为主源；采用「先评论门槛后 `appdetails`」；保留单函数适配层与异常抽核开关。 |
| **需降级或人工核验** | 未触发「受阻」，但存在以下任一情形：① 免费作或 `1222670` 在正确参数下仍与对应口径商店基准偏差 > 10% 且无法由 `filter_offtopic_activity`/时差解释；② 仅带 Key 准确而匿名不生效；③ 出现不可忽视的单调性违背或部分参数偶发异常。 | 不得单源一刀切拒收；阶段一规格退回「新接口 + 商店静态摘要双源记录，对灰区（如新接口 50–99 或两源冲突）标 `ambiguous_needs_check` 交人工/浏览器复核」，并请用户拍板是否保持先评论后详情。 |
| **受阻** | 满足任一情形：① 前置探测 5 次上限内全部 400/异常，或 `languages`/`purchase_type` 仍全不生效（`3721180` 仍 0、`1222670` 仍停在 ~46,531）；② 全通道持续 429/403 或网络故障导致主矩阵核心 6 款未完成对账。 | 暂停锁定新接口，保留脱敏错误证据，上报用户另定替代方案。 |

---

## 五、冻结验收检查草案（4 条可原样复跑检查）

工作目录统一为 `C:\Agent\UR\Searchlight Division`。建议沿用 Step 0 成熟做法（[Step0_子代理施工单_20261216.md](file:///C:/Agent/UR/Searchlight%20Division/过程记录/Step0_子代理施工单_20261216.md#L48-L53)），由 DSH 宿主在冻结施工单前预置只读校验脚本 `_tmp\verify_b0.py`（`_tmp\` 已被 `.gitignore` 忽略，E 槽仅可运行、禁止修改）：

| 编号 | 命令（原样可复跑） | 预期退出码 | 预期 stdout 摘要 | `evidence_ref` |
|---|---|---|---|---|
| **C1** 仓库写界 | `git -c core.quotepath=false status --porcelain=v1 -uall` | `0` | 有且仅有 1 行：`?? 过程记录/B0_评论接口参数补证_20261217.md`（证明未动任何已跟踪文件、治理文件、`Step0` 证据或外部目录） | 仓库工作树状态 |
| **C2** 报告完整与锚点 | `C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe _tmp\verify_b0.py --mode report` | `0` | 含 `B0_REPORT_CHECK: PASS` 与字节数/锚点计数摘要 | `过程记录/B0_评论接口参数补证_20261217.md` |
| **C3** 零泄露、零正文与清单哈希 | `C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe _tmp\verify_b0.py --mode secrets-and-evidence` | `0` | 含 `B0_SECRETS_EVIDENCE_CHECK: PASS` 与已验文件数 | `_scratch/B0/evidence_manifest.json` 及 `_scratch/B0/**` |
| **C4** 主产物指纹 | `C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe -c "import hashlib,pathlib; p=pathlib.Path(r'过程记录\B0_评论接口参数补证_20261217.md'); b=p.read_bytes(); print('ARTIFACT_SHA256='+hashlib.sha256(b).hexdigest()); print('ARTIFACT_BYTES='+str(len(b)))"` | `0` | 含 `ARTIFACT_SHA256=<64位hex>` 与 `ARTIFACT_BYTES=<整数>` | `过程记录/B0_评论接口参数补证_20261217.md` |

### 宿主预置只读脚本 `_tmp\verify_b0.py` 规格

- **`--mode report`**（只读）：
  1. 校验 `过程记录/B0_评论接口参数补证_20261217.md` 存在、UTF-8 可解码、**无 BOM**（前 3 字节 != `\xef\xbb\xbf`）、字节数 `>= 2500`；
  2. 必需锚点全命中：`5e24413`、`3.15.2`、`lxml`、`PyYAML`、`openpyxl`、`input_json`、`languages`、`purchase_type`、`total_reviews`、6 个主样本 AppID（`3721180`、`2347910`、`2876240`、`400220`、`463220`、`1222670`）、轻量核查锚点（`topsellers`、`汉服`），以及三档结论词之一（`可用` / `需降级` / `受阻`）；
  3. 禁止占位词零命中（字面/词边界）：`[待填写]`、`TODO`、`TBD`、`FIXME`；
  4. 文中至少引用 4 个 `_scratch/B0/...` 路径，且这些引用路径在盘上全部真实存在；
  5. 全部通过打印 `B0_REPORT_CHECK: PASS (bytes=<N>, refs=<M>)` 并退 `0`，否则打印具体失败项并退 `1`。
- **`--mode secrets-and-evidence`**（只读）：
  1. 内存读取 `Reference Tools\Steam API Key.txt`（绝不输出原文），遍历主报告与 `_scratch/B0/` 下全部文件：
     - 断言零命中 Key 原文（忽略大小写）；
     - 断言零命中未脱敏凭据模式：`(?i)[?&]key=(?!\[REDACTED\])[^&\s"'<>]+`、`(?i)key%3D(?!\[REDACTED\])[^&\s"'<>]+`、`(?i)"key"\s*:\s*"(?!\[REDACTED\])[^"]+"`；
  2. 评论正文禁令扫描：遍历 `_scratch/B0/` 下所有 `.json` 文件并递归检查对象——断言不存在非空列表值的键 `"reviews"`，也不存在评论条目特有键 `"recommendationid"`、`"voted_up"` 或字典型 `"author"`；
  3. 证据清单核验：解析 `_scratch/B0/evidence_manifest.json`，校验 `files` 非空且至少覆盖 `b0_summary.json`、`raw/b0_shape_probe.json`、`raw/b0_reviews_excerpts.json`、`raw/b0_web_baselines.json`、`raw/b0_search_checks.json`；逐项校验 `path` 严格位于 `_scratch/B0/` 下、存在、`bytes` 精确一致、`sha256` 精确一致，且 `_scratch/B0/` 下除 `evidence_manifest.json` 和 `__pycache__` 外没有未登记的遗漏文件；
  4. 全部通过打印 `B0_SECRETS_EVIDENCE_CHECK: PASS (files=<N>)` 并退 `0`，否则打印失败原因并退 `1`。

---

## 六、风险、停止条件、回滚方式与 R 槽交接要点

### 6.1 风险与停止条件

| 风险 | 应对与硬停止条件 |
|---|---|
| `purchase_type` 枚举 `0`/`1` 误判或 `filter_offtopic_activity` 类型报 400 | 阶段 1 先用 `3721180` 物理实证 `0`/`1`/`2`；探测硬上限 **5 次**，满 5 次仍全 400 或全 0 即停探测、判「受阻」。 |
| 商店搜索/商店页触发 429/403（Step 0 搜索在 ~30 次后遇 429） | 商店静态页与搜索间隔 1.5s，轻量核查控在 5 次；任一通道遇持续 429/403 或连续 2 次网络超时/失败，立即停该子段并保留已有数据。 |
| 临界补样耗时失控 | 抽查上限 **6 款**，收满 2 款或满 6 款即停，未命中如实记缺口。 |
| E 槽耗时逼近 900 秒硬上限 | 预计 ≤ 350 秒；**550–600 秒硬停线**：若累计到 550 秒仍有未完网络请求，立即停剩余网络步，优先写盘汇总 JSON、生成清单、以已得数据成稿并跑 4 项验收。 |
| 越界修改或 Key 疑似泄露 | 发现写入允许范围外文件或 Key 原文进入输出，立即停手上报，绝不私自 `git reset`/`git clean`。 |

### 6.2 回滚方式

- 基线提交：`5e24413`（见 [request_P.md](file:///C:/Agent/UR/Searchlight%20Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/request_P.md#L14)）。
- B0 不修改任何已跟踪文件、不执行任何 git 写操作；如需回滚，人工删除 `过程记录\B0_评论接口参数补证_20261217.md` 与 `_scratch\B0\`（以及宿主预置的 `_tmp\verify_b0.py`）即恢复干净基线 `5e24413`。
- **严禁执行 `git clean -fdx`、`git clean -fX`、`git reset --hard`**，防止误删被 `.gitignore` 保护的 `Reference Tools\Steam API Key.txt` 与 `_scratch\Step0\` 历史证据。

### 6.3 交给 R 槽复核的交接要点

E 槽完工交付 R 槽时，应随单提供以下核验材料：
1. **主产物标识**：路径 `Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md` 及 C4 产出的 `ARTIFACT_SHA256`、`ARTIFACT_BYTES`（对应路线 A `reviewed_artifacts`）。
2. **证据清单**：`_scratch/B0/evidence_manifest.json` 路径及登记文件总数。
3. **4 项冻结检查实跑读数**：C1–C4 的命令、退出码与关键 stdout 摘要。
4. **R 槽重点抽核项**：
   - 核对报告第四节表内数字与 `_scratch/B0/b0_summary.json`、`raw/b0_reviews_excerpts.json`、`raw/b0_web_baselines.json` 逐款一致，无抄错或美化；
   - 核对前置探测 `PT_ALL`/`PT_STEAM` 锁定逻辑与实测读数自洽；
   - 核对报告结论档位（「可用 / 需降级 / 受阻」）严格服从第四节 4.2 量化规则，且没有把未实测或偏差包装成「完全一致」；
   - 核对全部缺口（如 80–120 临界是否命中、轻量核查结果、环境版本）如实披露，且零凭据、零评论正文、仓库写界干净。

---

## 七、拿不准项清单（待 B0 实测确认）

1. **`purchase_type` 的 `0` 与 `1` 哪个是 `All`、哪个是 `Steam`**：Steamworks 文档称默认 `k_EUserReviewsPurchaseType_Steam`（推测 `0=Steam, 1=All`），但部分社区封装写 `0=All, 1=Steam`。已由阶段 1 的 `3721180` 三值实测直接裁决。
2. **`review_type` 的整数枚举值与 `filter_offtopic_activity` 的序列化形式**：社区总结多记 `review_type: 0=All`、`filter_offtopic_activity: true`（JSON 布尔），但不同 Steam Web API Service 对布尔值有时同时接受 `true/false` 或 `1/0`。主矩阵先用省略 `review_type` + `filter_offtopic_activity: true`，并在阶段 1 留好兜底、在阶段 3 语义微测核验 `review_type=0` 与 `filter_offtopic_activity=false`。
3. **`tags=A,B` 与 `filter=topsellers` 联用是否兼容，以及 `l=schinese&cc=cn` 搜中文词 `汉服` 的命中质量**：未在 Step 0 实测，已纳入阶段 4 轻量核查（5 次请求）直接验明。
4. **6 款抽查内能否命中严格 80–120 区间临界样本**：存在未命中可能，已约定抽满 6 款即停记缺口，不拖慢 B0 主任务。
