# 求援件：SD-PIPE-20261217-B0 槽位 E 执行（A 路线，Step 0 评论接口参数补证 B0）

## 身份与授权

- 任务：`SD-PIPE-20261217-B0`；修订：1；批次：2026-12-17 B0 评论接口参数补证；槽位：E（执行）。
- 授权施工单（只读，不得修改）：`C:\Agent\UR\Searchlight Division\外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\authorization\authorization_SD-PIPE-20261217-B0.md`，SHA-256 `095E30D74ED0426D08F8B2A35879757334D3704AA48DF813C5AC9DEBE84E0ACC`。
- 本次为 Codex 沙箱放行 HTTPS 后的重跑：首次 EXEC_BLOCKED（本地网络权限错误）原件已归档到 `外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_E\blocked_attempt_1\`，`_scratch\B0` 已清空，请按同一授权规格从头完整执行 B0，不要复用首次失败的读数为结果。
- 你的当前工作目录（cwd）就是执行工作区（项目根）：`C:\Agent\UR\Searchlight Division`。
- 规划回执（只读参考）：`外审\20261217_B0评论参数补证\SD-PIPE-20261217-B0\slot_P\receipt_P_neon.md`；授权施工单已固化全部执行要求，冲突时以授权施工单为准。

## 允许写入范围（严格）

- 仅允许写入：
  1. `过程记录\B0_评论接口参数补证_20261217.md`（UTF-8 无 BOM，主产物）；
  2. `_scratch\B0\` 目录下的脚本、汇总 JSON、`raw\` 脱敏节选与 `evidence_manifest.json`。
- 其他文件一律只读：不得写 `AGENTS.md`、`CURRENT_STATE.md`、`_TODO.md`、`.gitignore`、`Project Background\`、`Reference Tools\`（`Reference Tools\Steam API Key.txt` 只在内存读取）、`过程记录\` 其他文件、`外审\`、`_tmp\`、`_scratch\Step0\`；不得改或导入 `_scratch\Step0\` 脚本；不得修改 `_tmp\verify_b0.py`；不得做 git 提交/reset/clean；不得派子代理；不得访问授权外的网络路径。
- 运行环境：使用 `C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe`（Python 3.15.2，已安装 `lxml 6.2.1`、`PyYAML 6.0.5`、`openpyxl 3.1.5`）；所有文件与输出 UTF-8；所有脚本放 `_scratch\B0\`。

## 任务内容（按授权施工单第二节与 P 回执执行）

按阶段 0→1→2（可选）→3→4→5 执行，预计只读请求 38–50 次、总耗时 ≤350 秒，硬停线约 550–600 秒。

1. **阶段 0**：在报告文首记 Python 3.15.2 路径与精确版本、`lxml`/`yaml`/`openpyxl` 可导入版本、基线 `5e24413`、当日实测日期与本地时段；写明 3.12.14 仅作对照无需安装。
2. **阶段 1 前置枚举探测**：对免费样本 `3721180` 匿名依次用 `input_json` 发 `languages=["all"]`, `purchase_type=0/1/2`, `num_per_page=1`, `filter_offtopic_activity=true` 三次（间隔 0.8s），以 `query_summary.total_reviews` 相对商店静态 `All Reviews 127` 的实测表现锁定 `PT_ALL`（明显 >0 者）与 `PT_STEAM`（0 者）；出现歧义/400 时按 P 回执兜底最多追加 2 次（总上限 5 次）；满 5 次仍全 400/异常或全 0 即停主矩阵并判「受阻」（仍可做阶段 4 轻量核查）。
3. **阶段 2 可选 80–120 补样（≤9 次请求）**：仅锁定 `PT_ALL` 后，发 1 次 `https://store.steampowered.com/search/results/?term=fashion&category1=998&l=english&cc=us&start=50&count=100&infinite=1`，从返回行依次抽最多 6 款用 `languages=["english"], purchase_type=PT_ALL, num_per_page=1` 查 `total_reviews`，命中 80–120 收最多 2 款（最好含 1 低 1 高），对命中者最多 2 次 `appdetails?appids=<id>&l=english&cc=us` 确认 `type=="game"` 且未发售不为 true；未命中或 429 即停记缺口，不追加翻页。
4. **阶段 3 主矩阵（约 25–33 次请求）**：主样本 6 款 `3721180、2347910、2876240、400220、463220、1222670`（外加阶段 2 命中者）：
   - 匿名三组合（每款，间隔 0.8s）：`en_all_purchase`（`languages=["english"], purchase_type=PT_ALL, num_per_page=1, filter_offtopic_activity=true`）、`all_all_purchase`（`languages=["all"], purchase_type=PT_ALL, ...`）、`en_steam_only`（`languages=["english"], purchase_type=PT_STEAM, ...`）；`3721180` 阶段 1 已跑的 `all+PT_ALL` 可复用并在表中标注。
   - 每款同步抓当日商店静态页 `https://store.steampowered.com/app/{appid}/?l=english&cc=us`（无 Cookie，间隔 1.5s）：沿用 Step 0 规则排除 `Recent Reviews`，精确记录 `All Reviews` 或 `English Reviews` 原文与数字；遇登录墙/429 记异常可标注回退昨日基准。
   - 带单 Key 精简对照 4 次：仅 `3721180` 与 `1222670`，各跑 `en_all_purchase` 与 `all_all_purchase`，`key` 放 `input_json` 外层查询串，记录匿名=带Key 一致性与 `Cache-Control` 变化。
   - 语义微测 3 次：仅 `1222670` 匿名补测 `filter=1`、`filter_offtopic_activity=false`、`review_type=0`。
5. **阶段 4 顺手轻量核查（固定 5 次，间隔 1.5s）**：
   - S1：`search/results/?tags=10235,91114&category1=998&l=english&cc=us&start=0&count=100&infinite=1`
   - S2：同 S1 加 `&filter=topsellers`
   - S3：`tags=97376,4747&filter=topsellers&category1=998&l=english&cc=us&start=0&count=100&infinite=1`
   - S4：`search/results/?term=汉服&category1=998&l=schinese&cc=cn&start=0&count=100&infinite=1`
   - S5：同 S4 改 `l=english&cc=us`
   记录 HTTP 状态、`total_count`、返回行数、`data-ds-appid`/`data-ds-tagids`、双标签 AND 命中率、前 5–10 行 AppID/标题与重合度；某项 429/异常即停阶段 4 如实记，不阻塞主结论。
6. **阶段 5 落盘**：
   - `_scratch\B0\b0_common.py`、`_scratch\B0\run_b0_probe.py`（或等效独立脚本，不碰 `_scratch\Step0\`）；`b0_summary.json`；`raw\b0_shape_probe.json`、`raw\b0_reviews_excerpts.json`、`raw\b0_web_baselines.json`、`raw\b0_search_checks.json`；`evidence_manifest.json`（列出 `_scratch\B0\` 下除清单本身外的全部文件，含脚本与 raw，每项 `path` 相对项目根正斜杠如 `_scratch/B0/raw/b0_shape_probe.json`、`bytes`、`sha256`，必须覆盖上述 5 个 JSON 与全部脚本/raw，且无未登记文件）。
   - 报告 `过程记录\B0_评论接口参数补证_20261217.md` 必须 UTF-8 无 BOM、≥2500 字节，按授权施工单第三节 3 的 8 节结构写全：文首元数据、一、B0 结论摘要（明确「可用」／「需降级或人工核验」／「受阻」并回答四问）、二、前置枚举与请求形态探测、三、样本清单与临界补样、四、参数对照矩阵与逐款对账表、五、字段语义核实与限流/错误状态、六、顺手轻量核查结果、七、对阶段一规格的落地建议、八、未验证项、样本缺口与原始证据索引。
   - 报告必须出现锚点：`5e24413`、`3.15.2`、`lxml`、`PyYAML`、`openpyxl`、`input_json`、`languages`、`purchase_type`、`total_reviews`、六个 AppID、`topsellers`、`汉服`、三档结论词之一；至少 4 个真实存在的 `_scratch\B0\...` 引用路径；零 `[待填写]`／`TODO`／`TBD`／`FIXME`。
   - B0 结论按授权施工单第二节 4 的三档量化规则判定：偏差门槛与单调性规则、匿名/带Key 一致性、`reviews_returned_count <= 1`；不得把未验证或偏差包装成完全一致，缺口如实列。

## 安全硬规则

- `reviews` 数组只驻留局部变量，永不写入任何 JSON、日志、报错或报告；用白名单只提取 `query_summary` 标量与 `reviews_returned_count`、`total_matching`、`day_range_used` 等元数据。
- Key 原文只在带 Key 函数内存读取，不打印、不写盘、不进异常；`redact()` 覆盖 secret 原文、`?key=`、`key%3D`、JSON `"key"` 字段四类；所有写盘与 stdout 脱敏。
- 遇 429/403 不硬撞，立即停该子段并记录响应头；商店页/搜索间隔 1.5s，评论 API 间隔 0.8s；超时/5xx 最多重试 1 次退避 3s；连续两次失败或越界/疑似泄露立即停手并如实回报。
- 环境已装好，不要执行 pip 安装或改环境；不要读写工作区外路径。

## 冻结验收检查（4 项；E 必须逐项原样实跑并在 `checks_run` 回报，工作目录 `C:\Agent\UR\Searchlight Division`）

1. `SD-PIPE-20261217-B0-CHK-01`：`git -c core.quotepath=false status --porcelain=v1 -uall`，预期退出码 0，stdout 有且仅有 `?? 过程记录/B0_评论接口参数补证_20261217.md`。
2. `SD-PIPE-20261217-B0-CHK-02`：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe _tmp\verify_b0.py --mode report`，预期退出码 0，stdout 含 `B0_REPORT_CHECK: PASS`（锚点、字节、无 BOM、零占位、引用 `_scratch/B0` 文件 ≥4 均存在）。
3. `SD-PIPE-20261217-B0-CHK-03`：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe _tmp\verify_b0.py --mode secrets-and-evidence`，预期退出码 0，stdout 含 `B0_SECRETS_EVIDENCE_CHECK: PASS`（零 Key/未脱敏 key 模式、JSON 无 `reviews` 非空数组与评论字段、证据清单匹配且无未登记文件）。
4. `SD-PIPE-20261217-B0-CHK-04`：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe -c "import hashlib,pathlib; p=pathlib.Path(r'过程记录\B0_评论接口参数补证_20261217.md'); b=p.read_bytes(); print('ARTIFACT_SHA256='+hashlib.sha256(b).hexdigest()); print('ARTIFACT_BYTES='+str(len(b)))"`，预期退出码 0，stdout 含 `ARTIFACT_SHA256=` 与 `ARTIFACT_BYTES=`。

硬规则：`checks_run` 只放 `frozen_checks.json` 与授权件里冻结的检查，逐条用冻结的 `check_id`、`command` 原样回报退出码与输出摘要，不漏项、不重复。其余探针、哈希核对、自检读数一律写入 `summary`，不得写进 `checks_run`，也不得用 `python -B -c "..."` 这类占位命令。授权件、冻结检查与白名单外文件不得改。

## 结果回报格式（按 execute_v1，只回 JSON 对象本身）

- `schema_version`: `codex-execute-result/v1`
- `outcome`: `completed`（若受阻按实际 blocked 并写明 blockers）
- `summary`: 一句话总结 B0 结论档位、关键读数、请求数与耗时、4 项检查通过情况，并附 `ARTIFACT_SHA256=...`、`ARTIFACT_BYTES=...` 与 manifest 文件数；不要在这里重复拼 `checks_run` 里没有的冻结检查命令。
- `artifacts_written`: 列主产物报告（`action: "created"`）及 `_scratch/B0/` 下主要文件（脚本、`b0_summary.json`、`evidence_manifest.json` 等，均用相对工作区根的路径；路径分隔可用 `/`）。确保所有列出的文件非空存在。
- `checks_run`: 恰好 4 条，按 CHK-01 至 CHK-04 顺序；每条 `command` 逐字包含冻结清单中的完整命令，`exit_code` 填实际退出码，`expected_exit_code` 填 `0`，`output_summary` 填该命令标准输出原文摘要（含预期固定文本）。
- `blockers`: `[]`；`deviations`: `[]`（确有偏差用一句话记入）；任何一项检查退出码非 0 或输出不符，停止，不循环重试，按实际读数回报。
