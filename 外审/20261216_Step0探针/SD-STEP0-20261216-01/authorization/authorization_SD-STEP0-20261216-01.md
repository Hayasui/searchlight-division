# 授权施工单：SD-STEP0-20261216-01（Searchlight Division Step 0 接口与数据源探针，DSH 冻结）

- 授权人：DSH（管家小助理按用户 2026-12-16 指令「现在佩斯利公园的A路径正式开通了，可使用这条路，不用你亲自执行或者派子代理」执行并冻结）
- 签发依据：用户 2026-12-16 指令与输入告知；`_工作台/说明/佩斯利公园_受控路线操作单.md`；`_工作台/交接/_handoff_20261216c.md`；`_工作台/说明/佩斯利公园_路由与恢复.md`；`_工作台/脚本/paisley/routes.json` 当前 `default_route=A`、`enabled_routes=["A","legacy"]`、`emergency_stop=false`
- 冻结时间：2026-12-16T21:45:13+0800
- 任务 / 修订：`SD-STEP0-20261216-01` / 1（侧车修订 P=1、E=2、R=3；账本任务 rev 另行由 `task_fsm.py` 维护）
- 路线 / 版本：A 路线（Neon 规划 / Astra 执行 / Neon 复核）；route_version `paisley-routes/v1`；policy_version `1.1.0`
- 风险等级：high（涉及真实外部网络请求、本地 API Key 使用、仓库新增跟踪产物与账本写入，按高风险跨平台独立复核）

## 一、槽位身份与范围

| 槽位 | 用途 | 实际执行方 | 模型与档位 | 沙箱 |
|---|---|---|---|---|
| P | plan（只读规划） | Antigravity | `gemini-4-neon-high`（neon / high） | read-only |
| E | execute（执行探针并写实测记录） | Codex | `gpt-6.3-astra`，`--deep` 时 reasoning=`medium`（默认 low；以实际信封为准） | workspace-write |
| R | review（跨平台独立只读复核） | Antigravity | `gemini-4-neon-high`（neon / high） | read-only |

- 执行工作区（项目根／实际改动的仓库根）：`C:\Agent\UR\Searchlight Division`。E 启动前工作树必须干净；初始提交 `cec6c42` 为项目治理与 Step 0 方案基线，规划冻结后 E 启动前会另有一笔规划冻结提交，回滚点写该规划冻结提交号，不写「上一个版本」。
- 任务账本与侧车路径键的工作区根：`C:\Agent\UR`。本任务唯一被 git 跟踪的新增产物（任务表 `artifact` 列与 R 槽 `reviewed_artifacts` 的路径）为 `Searchlight Division/过程记录/Step0_接口与数据源探针实测_20261216.md`。
- 允许写入（allow_write）仅两项，均相对 E 工作区 `C:\Agent\UR\Searchlight Division`：
  1. `过程记录\Step0_接口与数据源探针实测_20261216.md`（任务产物）；
  2. `_scratch\Step0\` 目录及其下全部探针脚本、汇总 JSON、原始响应节选与 `evidence_manifest.json`（已被 `.gitignore` 覆盖，不入 git）。
- 明确禁止写入：`AGENTS.md`、`CURRENT_STATE.md`、`_TODO.md`、`.gitignore`、`Project Background\`、`Reference Tools\`（其中 `Reference Tools\Steam API Key.txt` 只许读入内存，不得改写、移动或复制）、`过程记录\Step0_接口与数据源探针_方案_20261216.md`、`外审\`、`_tmp\` 以及工作区外任何路径。禁止做 git 提交、git reset、git clean。`_tmp\verify_step0.py` 与 `_tmp\<task>_routeA\...` 运行目录属宿主侧，不属 E 写入面。
- 凭据：`Reference Tools\Steam API Key.txt`（32 字节）只在请求新接口带 Key 通道时读入内存使用，值不得打印、不得写入任何文件/日志/异常栈/回执/实测记录。所有输出的 URL、异常摘要须经脱敏（含 `[REDACTED]` 替换与 `(?i)[?&]key=...` 清除）。

## 二、目标产物与执行规格

目标产物：`C:\Agent\UR\Searchlight Division\过程记录\Step0_接口与数据源探针实测_20261216.md`，UTF-8 无 BOM，实测记录必须如实反映本次运行，不得编造读数；未测通或未完成项标「未验证／受阻／未实测／缺口」。

### 1. 采用规划回执的 5 处收紧

1. **时间预算**：E 槽 worker 硬上限 900 秒。全流程网络预算 ≤ 600 秒；探针 6 硬限时 150 秒；总入口 `run_step0.py` 在累计约 660 秒时停止剩余耗时网络步骤，保留已得证据并优先完成 `evidence_manifest.json` 与实测记录。任何未跑项在实测记录标「因总时长上限未实测」。
2. **样本自选**：无旧 CSV、无用户样本，按规划回执第一节第 2 点自选并在 `s2_sample_selection.json` 与实测记录列明 AppID、名称、来源渠道、校验字段与缺口。
3. **商店网页基准**：探针 3 必须抓取商店页静态 HTML 的评价摘要并标注页面明示口径；禁止拿 `/appreviews/` 返回值冒充独立网页基准；无法独立模拟浏览器交互的「English＋全部购买来源」筛选态时，如实标「未实测（纯 HTTP 无浏览器环境）」。
4. **宽标签清单**：探针 1 核查 7 个标签（含 `Animation & Modeling` 仅作同形异义核对）；探针 5 的 6 个宽标签固定为 `Character Customization`、`Life Sim`、`Job Simulator`、`Shop Keeper`、`Cozy`、`Otome`。
5. **环境与编码**：用 `C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`（3.12.14，标准库 `urllib` + `lxml.html` 原生 XPath；无 `requests`/`bs4`，不依赖 `cssselect`）；所有文件读写与终端输出强制 UTF-8；需要 git 输出时加 `-c core.quotepath=false`。

### 2. 执行顺序与脚本落点（全部脚本与中间证据在 `_scratch\Step0\`）

按规划回执第一节执行 `S1 标签表基线 → S2 公开样本发现 → S3 详情字段与商店页标签 → S4 评论口径对账与限流 → S5 关键词搜索深度 → S6 宽标签翻页与截断 → S7 公开元数据快照摸底 → S8 证据清单与实测记录成稿`；探针 0 已因用户确认旧 CSV 不存在而取消，在实测记录保留一行取消注记。

- 汇总 JSON 文件名固定：`_scratch\Step0\p1_tags.json`、`p2_details.json`、`p3_reviews.json`、`p4_search.json`、`p5_tag_paging.json`、`p6_snapshot.json`、`s2_sample_selection.json`、`evidence_manifest.json`；原始节选放 `_scratch\Step0\raw\`，不得保存评论正文（`reviews` 正文字段写盘前强制剥离，只留计数与摘要字段），不得保存 Key 原文或带原文的 URL。
- 探针 3：5 款样本覆盖免费换装作、多激活码独立作（以旧接口 `purchase_type=all` 与 `steam` 的英文评论数差值证明）、英文评论 99 侧临界、100 侧临界、高评论或年龄门作；公开检索与抽查上限按规划（临界各最多 15 款、多激活码最多 6 款），找不到严格值用最近可得者并记缺口。通道包括旧 `/appreviews/{appid}`（`purchase_type=all`，同时测 `language=english` 与 `language=all`，并用 `purchase_type=steam` 对差值取证）、新 `IUserReviewsService/GetAppReviews/v1/` 匿名与带单 Key；新接口参数形态按规划做最多 3 次受控探测，受阻即记为参数/访问受阻并保留脱敏响应，不编造。限流测试每通道：对账后从 1.0s 间隔逐步到 0.5s、0.2s，最多 30 次，遇首个 429/403 立即停，冷却恢复最多 3 次探测累计等待 ≤ 50 秒；分清 `total_reviews`、`total_matching`、`num_reviews` 等字段含义，请求失败独立成态不记 0。
- 探针 4：从探针 2 本体与宽标签首页补抽（最多 12 款）中筛 3–5 款满足「标题与前 20 个 `a.app_tag` 均不含探针词、正文含该词」的已知游戏（优先仅在长描述命中并标注命中位置），配 2–3 个低噪与高噪英文探针词；测 `search/results/?term=…&category1=998&l=english&cc=us` 的命中/名次/总数/每页行数/翻页与排序/`data-ds-appid`/`data-ds-tagids`/是否滤掉非本体，并用年龄门或成熟内容做带与不带 `wants_mature_content=1` 等 Cookie 的差集对照。凑不足 3 款时停止扩抽并如实记录实际款数与缺口。
- 探针 5：6 个宽标签各取前 2 页；选其中集合最大的 1 个连续翻页至空页、连续重复页或 60 页／6000 行上限；记录有效参数、每页条数（测试 `count=100` 是否生效）、唯一 AppID 数、跨页重复数与起点、可达上限与标签表计数差、截断点、非游戏/DLC 混入。
- 探针 6：只查 `torpadeka/steam-games-dataset` 的仓库元数据、README、字段、许可与最新提交/更新月份，不下载数据本体，硬限时 150 秒；给「采用／不采用／无法访问」结论，GitHub 不通记无法访问。
- 全局风险与止损按规划回执第五节：遇持续 429/403、连续两次失败、登录墙、超时、样本条件不成立或接近总时预算即按规则停下记卡点；不反复试。

### 3. 实测记录必须包含的章节与读数

文首元数据（实测日期与本地时间段、Python 版本、已用库、基线提交 `cec6c42` 与规划冻结提交、总请求数、总耗时、无 Key 值的口径声明）；「一、探针总览与结论摘要」；「二、探针 0：本地存量清点（已取消）」；「三、探针 1：标签表基线」；「四、探针 2：详情字段与商店页标签」；「五、探针 3：评论口径对账与限流」；「六、探针 4：关键词搜索深度、年龄偏好与节点结构」；「七、探针 5：宽标签翻页、重复、截断与规模」；「八、探针 6：公开元数据快照摸底」；「九、首期采集路线建议（供用户拍板）」；「十、未验证项、样本缺口与原始证据索引」。

记录中必须出现至少 1 个 AppID 数字、`total_reviews` 或 `total_matching` 字段说明、`wants_mature_content`、`torpadeka/steam-games-dataset` 及采用类结论；不得出现 `[待填写]`、`TODO`、`TBD`、`FIXME` 字样；在第十节以 `_scratch\Step0\...` 形式列出至少 6 个真实存在的证据文件路径。路线建议必须按规划回执第三节第 2 点判读表由读数推出，未测通项只标「未验证／受阻／未实测」并不外推。

### 4. `_scratch\Step0\evidence_manifest.json` 格式

JSON 对象，至少含 `files` 非空数组；每项为 `{ "path": "<相对项目根 C:\\Agent\\UR\\Searchlight Division 的正斜杠路径，如 _scratch/Step0/p1_tags.json>", "bytes": <整数>, "sha256": "<64位小写hex>" }`，必须覆盖 `_scratch/Step0/p1_tags.json` 至 `p6_snapshot.json` 以及 `raw\` 下全部原始节选文件；哈希与字节数与盘上实际一致。

## 三、冻结验收检查（4 项；E 槽逐项原样实跑并在 `checks_run` 回报）

工作目录均为 `C:\Agent\UR\Searchlight Division`：

1. `SD-STEP0-20261216-01-CHK-01`：`git -c core.quotepath=false status --porcelain=v1 -uall`，预期退出码 0，预期 stdout 摘要包含 `?? 过程记录/Step0_接口与数据源探针实测_20261216.md`（有且仅有这一行未跟踪产物，证明未改治理文件与其他项目文件）。
2. `SD-STEP0-20261216-01-CHK-02`：`C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe _tmp\verify_step0.py --mode report`，预期退出码 0，预期 stdout 包含 `STEP0_REPORT_CHECK: PASS`（宿主预置只读校验：产物 ≥3,000 字节、探针 0–6 与路线建议/缺口锚点齐、关键读数锚点在、零占位符、引用证据文件 ≥6 且均存在）。
3. `SD-STEP0-20261216-01-CHK-03`：`C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe _tmp\verify_step0.py --mode secrets-and-evidence`，预期退出码 0，预期 stdout 包含 `STEP0_SECRETS_EVIDENCE_CHECK: PASS`（扫描报告与 `_scratch\Step0\` 全部文件不含 Key 原文与未脱敏 `key=` 参数、证据清单哈希与字节数全匹配）。
4. `SD-STEP0-20261216-01-CHK-04`：`C:\Users\78572\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe -c "import hashlib,pathlib; p=pathlib.Path(r'过程记录\Step0_接口与数据源探针实测_20261216.md'); b=p.read_bytes(); print('ARTIFACT_SHA256='+hashlib.sha256(b).hexdigest()); print('ARTIFACT_BYTES='+str(len(b)))"`，预期退出码 0，stdout 含 `ARTIFACT_SHA256=` 与 `ARTIFACT_BYTES=` 行。

硬规则（原文写入 `request_E.md`）：`checks_run` 只放 `frozen_checks.json` 与授权件里冻结的检查，逐条用冻结的 `check_id`、`command` 原样回报退出码与输出摘要，不漏项、不重复。其余探针、哈希核对、自检读数一律写入 `summary`，不得写进 `checks_run`，也不得用 `python -B -c "..."` 这类占位命令。授权件、冻结检查与白名单外文件不得改。

## 四、规划建议来源（建议不等于授权，由 DSH 审查后冻结本施工单）

- 槽位 P 原件：`Searchlight Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/request_P.md`（SHA-256 `a844eb2ea9dd3e4aa1a514d08f67496c0cf02a461033524021c8ffa58d14f04e`）
- 规划回执：`Searchlight Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/receipt_P_neon.md`（SHA-256 `20e6fa6d4254e538d59ef18d894ad198ca756bf4cde1413aef122782a216ab4e`）
- 线程侧车：`Searchlight Division/外审/20261216_Step0探针/SD-STEP0-20261216-01/slot_P/receipt_P_neon_thread.json`（SHA-256 `62d3c139b25e30c7e0565812b34f2c81be96b2d2669f66bc41f18987e705952b`；thread `sd_step0_20261216_P` round 1，conversation `23bd4fcb-dbf0-4c38-ad20-4a0b1e7b21b4`）
- 宿主预置只读校验脚本：`_tmp/verify_step0.py`（7,632 字节，SHA-256 `05f536add611f65e1debd5178a8d83b24fcecc915b90da229b9cea00d4836843`），位于 `.gitignore` 覆盖的 `_tmp/`，不在 E 写入白名单内；E 只跑不改。
- 采纳要点：采纳 P 回执 5 处收紧（时间预算、样本发现补抽、网页基准不循环对账、6 个宽标签清单、环境与编码）、脚本与证据落点、实测记录章节与判读映射、冻结检查 1–4 与风险止损矩阵；E 槽按 4 项冻结检查原样回报 `checks_run`，并附 `ARTIFACT_SHA256`／`ARTIFACT_BYTES` 于 `summary`。
- 回滚方式：仅删除本任务新增的未跟踪产物 `过程记录\Step0_接口与数据源探针实测_20261216.md` 与 `_scratch\Step0\` 下的临时件；禁止 `git clean -fdx`、`git clean -fX`、`git reset --hard`；越界或凭据异常立即停报 DSH，不自行回滚重跑。

## 五、执行与回报通道

- 槽位 E 由受控调度 `_工作台\脚本\codex_worker.py --purpose execute --route A --task-id SD-STEP0-20261216-01 ...` 启动；执行结果只写入运行目录的 `envelope.json`（`--out-root C:\Agent\UR\Searchlight Division\_tmp\SD-STEP0-20261216-01_routeA\slot_E\runs`），不向 workspace 写任何回执或日志；E 返回后宿主组装 E 侧车。
- 槽位 R 复核实测记录、E 执行信封、E 侧车、授权施工单与冻结检查读数，产出复核回执与侧车；本施工单全程只读。
- 三槽位均不得改动本授权施工单；授权哈希不符即拒绝推进。
