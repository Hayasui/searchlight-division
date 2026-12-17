# 授权施工单：SD-PIPE-20261217-B0（Step 0 评论接口参数补证 B0，DSH 冻结）

- 授权人：DSH（管家小助理按用户 2026-12-17 指令「请用路径A（新会话）执行B0」执行并冻结）
- 签发依据：用户 2026-12-17 指令；`_工作台/说明/佩斯利公园_受控路线操作单.md`；`_工作台/交接/_handoff_20261216d.md`；`_工作台/脚本/paisley/routes.json` 当前 `default_route=A`、`enabled_routes=["A","legacy"]`、`emergency_stop=false`
- 冻结时间：2026-12-17T10:04:04+0800
- 任务 / 修订：`SD-PIPE-20261217-B0` / 1（侧车修订 P=1、E=2、R=3；账本任务 rev 由 `task_fsm.py` 维护）
- 路线 / 版本：A 路线（Neon 规划 / Astra 执行 / Neon 复核）；route_version `paisley-routes/v1`；policy_version `1.1.0`
- 风险等级：high（涉及真实外部网络请求、本地 API Key 使用、仓库新增跟踪产物与账本写入，按高风险跨平台独立复核）

## 一、槽位身份与范围

| 槽位 | 用途 | 实际执行方 | 模型与档位 | 沙箱 |
|---|---|---|---|---|
| P | plan（只读规划） | Antigravity | `gemini-4-neon-high`（neon / high） | read-only |
| E | execute（执行 B0 补证并写报告） | Codex | `gpt-6.3-astra`，reasoning=`medium`（`--deep`） | workspace-write |
| R | review（跨平台独立只读复核） | Antigravity | `gemini-4-neon-high`（neon / high） | read-only |

- 执行工作区（项目根／实际改动的仓库根）：`C:\Agent\UR\Searchlight Division`。E 启动前工作树必须干净；初始基线 `5e24413` 为上一阶段提交，规划冻结后另有一笔规划冻结提交，回滚点写该规划冻结提交号。
- 任务账本与侧车路径键的工作区根：`C:\Agent\UR`。本任务唯一被 git 跟踪的新增产物（任务表 `artifact` 列与 R 槽 `reviewed_artifacts` 路径）为：`Searchlight Division/过程记录/B0_评论接口参数补证_20261217.md`。
- 允许写入（allow_write，相对 E 工作区 `C:\Agent\UR\Searchlight Division`）仅两项：
  1. `过程记录\B0_评论接口参数补证_20261217.md`（主产物，UTF-8 无 BOM）；
  2. `_scratch\B0\` 目录及其下脚本、汇总 JSON、`raw\` 脱敏节选与 `evidence_manifest.json`（已被 `.gitignore` 覆盖）。
- 禁止写入：`AGENTS.md`、`CURRENT_STATE.md`、`_TODO.md`、`.gitignore`、`Project Background\`、`Reference Tools\`（其中 `Reference Tools\Steam API Key.txt` 只读入内存，不得改写、移动、复制）、`过程记录\` 下其他文件、`外审\`、`_tmp\` 及工作区外任何路径；禁止执行 `_scratch\Step0\` 旧探针脚本或 Reference Tools 旧脚本、不得修改 `_scratch\Step0\` 与 `_tmp\verify_b0.py`；禁止 git 提交/reset/clean。`_tmp\verify_b0.py` 是宿主预置只读校验脚本，只能运行不得修改。

## 二、目标与执行规格

目标产物：`过程记录\B0_评论接口参数补证_20261217.md`，须如实记录本次实测，不编造读数；未能完成项标「未验证／受阻／缺口」。

### 1. 采用 P 槽关键发现与收紧

1. **`purchase_type` 枚举 0/1 有冲突**：不得直接硬写死 `1` 跑主矩阵；先用免费样本 3721180 做阶段 1 受控探测（先 `purchase_type=0/1/2` 三次，上限 5 次），以 `total_reviews` 相对商店静态 `All Reviews 127` 的跃升（明显 >0 者）锁定 `PT_ALL`，为 0 者锁定 `PT_STEAM`；出现两组相同或 400 时按 P 回执兜底与上限处理，5 次仍全 400 或全 0 即停主矩阵并判「受阻」。
2. **Step 0 错配核实**：主矩阵必须用 `input_json` 载体（紧凑 JSON 后 `urlencode({"input_json": ...})`），字段 `appid` 整数、`languages` 数组 `["english"]`/`["all"]`、`purchase_type` 按阶段 1 实测整数、缺省 `review_type`、缺省 `filter`、`filter_offtopic_activity: true`、`num_per_page: 1`；带单 Key 时 `key` 放 `input_json` 外层查询串（请求记录脱敏）。
3. **独立脚本与双层安全**：所有脚本新建在 `_scratch\B0\`（建议 `b0_common.py`、`run_b0_probe.py`），不导入不改 `_scratch\Step0\`；`reviews` 数组只驻留局部变量、永不落盘，用白名单字段提取 `query_summary` 标量与 `reviews_returned_count`；`redact()` 覆盖 `secret` 原文、`?key=`、`key%3D`、JSON `"key"` 字段四类；所有写盘与 stdout 均脱敏。

### 2. 执行阶段与预算（P 回执第一节；总预计 ≤350 秒、38–50 次只读请求）

- **阶段 0**：用 Python 3.15.2（`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe`）读取版本并导入 `lxml`（6.2.1）、`PyYAML`/`yaml`（6.0.5）、`openpyxl`（3.1.5）记版本，写入报告文首与 summary；注明本机 3.12.14 仅作对照无需安装。
- **阶段 1**：3721180 匿名前置枚举探测（3 次计划、上限 5 次；节流 0.8s，超时/5xx 最多重试 1 次退避 3s，遇 429/403 即停该子段），锁定 `PT_ALL` 与 `PT_STEAM`。
- **阶段 2 可选补样（≤9 次请求）**：仅锁定 `PT_ALL` 后，搜 `fashion&category1=998&l=english&cc=us&start=50&count=100&infinite=1` 1 次，依次抽最多 6 款用 `languages=["english"], purchase_type=PT_ALL, num_per_page=1` 查 `total_reviews`，命中 80–120 收最多 2 款（最好 1 低 1 高），对命中者最多 2 次 `appdetails` 验 `type=="game"` 且未发售不为 true；未命中即停记缺口。
- **阶段 3 主矩阵（约 25–33 次请求）**：6 款主样本（3721180、2347910、2876240、400220、463220、1222670）加补样命中者，逐款匿名跑 `en_all_purchase`、`all_all_purchase`、`en_steam_only`（每款 3 次，已跑过可复用并标明）；每款同步抓当日商店静态页 `?l=english&cc=us` 1 次（间隔 1.5s；排除 Recent Reviews，记 All Reviews 或 English Reviews 原文与数字；遇登录墙/429 记异常并可标注回退昨日基准）；带单 Key 精简对照 4 次（3721180、1222670 各跑 `en_all_purchase` 与 `all_all_purchase`，验证与匿名读数一致及 Cache-Control public/private）；`1222670` 匿名语义微测 3 次（`filter=1`、`filter_offtopic_activity=false`、`review_type=0`）。
- **阶段 4 顺手轻量核查（固定 5 次请求，间隔 1.5s）**：S1 `tags=10235,91114`、S2 `tags=10235,91114&filter=topsellers`、S3 `tags=97376,4747&filter=topsellers`（均 `category1=998&l=english&cc=us&start=0&count=100&infinite=1`，记 total_count、行数、`data-ds-tagids` 交集命中率与前 10 行差异）；S4 `term=汉服&category1=998&l=schinese&cc=cn&start=0&count=100&infinite=1`、S5 同词改 `l=english&cc=us`（记 total_count、行数、前 5 行 AppID/标题与重合度）。某一项 429/异常即停阶段 4 如实记，不阻塞 B0 主结论。
- **阶段 5**：落盘 `_scratch\B0\evidence_manifest.json`（列出 `_scratch\B0\` 下除本清单外全部文件，相对项目根正斜杠路径 `_scratch/B0/...`、`bytes`、`sha256`；必须覆盖 `b0_summary.json`、`raw/b0_shape_probe.json`、`raw/b0_reviews_excerpts.json`、`raw/b0_web_baselines.json`、`raw/b0_search_checks.json` 及全部脚本与 raw 文件），完成报告，运行 4 条冻结检查。
- **时间守卫**：预计 ≤350 秒；累计约 550–600 秒仍有未完网络请求时立即停剩余网络步，落盘已有证据、生成清单与报告并跑检查。遇持续 429/403、连续两次网络失败、参数连续受阻、越界或疑似凭据泄露立即停手记录并上报，不私自清理或回滚。

### 3. 报告结构（UTF-8 无 BOM，中文结论先行）

文首元数据（实测日期与本地时段、Python 3.15.2 路径与精确版本、lxml/PyYAML/openpyxl 可导入版本、基线 `5e24413`、总请求数、总耗时、无 Key 值/无评论正文声明）。

一、B0 结论摘要（明确档位「可用」／「需降级或人工核验」／「受阻」，并回答四问：默认主源、`purchase_type` 差异、双源开关去留、过滤顺序建议）；二、前置枚举与请求形态探测（表：探测编号｜AppID｜input_json 载荷｜HTTP 状态｜total_reviews｜total_matching｜reviews_returned_count｜枚举判读）；三、样本清单与临界补样（6 款主样本角色与 Step 0 对照，补样抽查与缺口）；四、参数对照矩阵与逐款对账表（表头：AppID｜名称｜免费｜Step 0 静态基准(口径)｜当日静态基准(口径)｜Step 0 旧读数｜本次 en+PT_ALL｜本次 all+PT_ALL｜本次 en+PT_STEAM｜匿名=带Key｜与当日基准差值与归因；并附 en+PT_ALL 与 en+PT_STEAM 差值分析）；五、字段语义核实与限流/错误状态（total_reviews、正负之和、num_reviews、total_matching、day_range_used、reviews_returned_count、filter=0 vs 1、filter_offtopic_activity true vs false、review_type=0 vs 缺省；HTTP 状态分布、Cache-Control、是否遇 429/403/重试）；六、顺手轻量核查结果（覆盖 topsellers 与 汉服）；七、对阶段一规格的落地建议（评论接口锁定参数、过滤顺序、双源开关、recall 交集/热销/中文对照配置建议）；八、未验证项、样本缺口与原始证据索引（至少 4 个真实存在的 `_scratch/B0/...` 引用路径）。

报告锚点必须含：`5e24413`、`3.15.2`、`lxml`、`PyYAML`、`openpyxl`、`input_json`、`languages`、`purchase_type`、`total_reviews`、六个 AppID（3721180、2347910、2876240、400220、463220、1222670）、`topsellers`、`汉服`及三档结论词之一；不得出现 `[待填写]`、`TODO`、`TBD`、`FIXME`。

### 4. B0 结论三档量化判读规则（P 回执第四节 4.2）

- **可用（锁定为主源）**：同时满足：阶段 1 锁定有效 `PT_ALL`；3721180 与 2347910 的 `all+PT_ALL` 不再报 0/腰斩且与当日商店 All Reviews 偏差 ≤10%（或绝对差 ≤5）；1222670 的 `en+PT_ALL` 与当日商店 English Reviews 偏差 ≤5%（或微差可由 `filter_offtopic_activity` 解释）；其余 4 款 `all+PT_ALL` 与当日 All Reviews 偏差均 ≤10%（或 ≤5 条），各款满足 `en+PT_STEAM <= en+PT_ALL <= all+PT_ALL`（容许 1–2 条实时抖动）；匿名与带 Key 读数一致（±2 条以内），`num_per_page=1` 时 `reviews_returned_count <= 1`。→ 锁定新接口 `input_json`+`languages=["english"]`+`purchase_type=PT_ALL`+`filter_offtopic_activity=true`+`num_per_page=1`+默认匿名为主源；建议先评论门槛后 `appdetails`；保留单函数适配层与异常抽核开关。
- **需降级或人工核验**：未触发「受阻」，但免费作或 1222670 偏差 >10% 且无法由异常过滤/时差解释，或仅带 Key 准确而匿名不生效，或出现不可忽视的单调性违背/参数偶发异常。→ 不单源一刀切拒收，阶段一规格退回新接口+商店静态摘要双源记录，灰区（如新接口 50–99 或两源冲突）标 `ambiguous_needs_check` 交人工/浏览器复核，并请用户拍板是否保持先评论后详情。
- **受阻**：阶段 1 五次上限内全 400/异常，或参数仍全不生效（3721180 仍 0、1222670 仍约 46,531），或持续 429/403/网络故障导致主矩阵核心 6 款未完成对账。→ 暂停锁定新接口，保留脱敏错误证据并上报用户另定替代。

## 三、冻结验收检查（4 项；E 槽逐项原样实跑并在 `checks_run` 回报）

工作目录均为 `C:\Agent\UR\Searchlight Division`：

1. `SD-PIPE-20261217-B0-CHK-01`：`git -c core.quotepath=false status --porcelain=v1 -uall`，预期退出码 0，stdout 有且仅有 `?? 过程记录/B0_评论接口参数补证_20261217.md`。
2. `SD-PIPE-20261217-B0-CHK-02`：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe _tmp\verify_b0.py --mode report`，预期退出码 0，stdout 含 `B0_REPORT_CHECK: PASS`（锚点、字节≥2500、无 BOM、零占位词、引用 `_scratch/B0` 文件 ≥4 且存在）。
3. `SD-PIPE-20261217-B0-CHK-03`：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe _tmp\verify_b0.py --mode secrets-and-evidence`，预期退出码 0，stdout 含 `B0_SECRETS_EVIDENCE_CHECK: PASS`（零 Key 原文/未脱敏 key 模式、JSON 无 reviews 非空数组与评论字段、证据清单覆盖全部文件且哈希字节匹配、无未登记文件）。
4. `SD-PIPE-20261217-B0-CHK-04`：`C:\Users\78572\AppData\Local\Python\pythoncore-3.15-64\python.exe -c "import hashlib,pathlib; p=pathlib.Path(r'过程记录\B0_评论接口参数补证_20261217.md'); b=p.read_bytes(); print('ARTIFACT_SHA256='+hashlib.sha256(b).hexdigest()); print('ARTIFACT_BYTES='+str(len(b)))"`，预期退出码 0，stdout 含 `ARTIFACT_SHA256=` 与 `ARTIFACT_BYTES=`。

硬规则（原文写入 `request_E.md`）：`checks_run` 只放 `frozen_checks.json` 与授权件里冻结的检查，逐条用冻结的 `check_id`、`command` 原样回报退出码与输出摘要，不漏项、不重复。其余探针、哈希核对、自检读数一律写入 `summary`，不得写进 `checks_run`，也不得用 `python -B -c "..."` 这类占位命令。授权件、冻结检查与白名单外文件不得改。

## 四、规划建议来源

- 槽位 P 原件：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/request_P.md`（SHA-256 `e531340feebc393b56719b0a10b044cca5240bdd78beca53a7b376f3346fbb21`）
- 规划回执：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/receipt_P_neon.md`（SHA-256 `3eae212c036d83ec247aaabddfb36f8d04e410b9d0ba4cd902ae84bafce20a9a`）
- 线程侧车：`Searchlight Division/外审/20261217_B0评论参数补证/SD-PIPE-20261217-B0/slot_P/receipt_P_neon_thread.json`（SHA-256 `292d6ea4f12d4f176a3dabefee895a4782f1b6013000de1bb526e7688ee8a0c5`；thread `sd_b0_20261217_P` round 1，conversation `3cb738b0-b1d5-44fd-8271-8e8459461622`）
- 宿主预置只读校验脚本：`_tmp/verify_b0.py`（修订后 8,989 字节，SHA-256 `c7302c726997cc57a510e3516725b7b237b1c9d86faec148ad716a84d0b9eef7`；2026-12-17 13:34 修订：未脱敏 `key=` 模式扫描仅对非 `.py` 生成物执行，避免脱敏正则源码自身误报，真实 Key 值仍全文件扫描、JSON 评论正文与清单校验不变），位于 `.gitignore` 覆盖的 `_tmp/`，不在 E 写入白名单内。
- 采纳要点：采纳 P 回执全部关键发现（阶段 1 枚举物理锁定、修正后请求构造、独立脚本与白名单评论剥离、当日静态基准重抓、8 节报告与量化判读、4 项冻结检查、时间守卫与回滚）。角色口径：用户 2026-12-17 已同意先执行 B0；不把 B0 未检出的规划判断当定论。
- 回滚方式：仅删除本任务新增的未跟踪产物 `过程记录\B0_评论接口参数补证_20261217.md` 与 `_scratch\B0\` 下文件；禁止 `git clean -fdx`、`git clean -fX`、`git reset --hard`；越界或凭据异常立即停报，不自行回滚重跑。

## 五、执行与回报通道

- 槽位 E 由受控调度 `_工作台\脚本\codex_worker.py --purpose execute --route A --deep --task-id SD-PIPE-20261217-B0 ...` 启动；执行结果只写入运行目录（`--out-root C:\Agent\UR\Searchlight Division\_tmp\SD-PIPE-20261217-B0_routeA\slot_E\runs`），不向 workspace 写回执或日志；E 返回后宿主组装 E 侧车。
- 槽位 R 复核主产物、E 执行信封、E 侧车、授权施工单与冻结检查读数，产出复核回执与侧车；本施工单全程只读。
- 三槽位均不得改动本授权施工单；授权哈希不符即拒绝推进。
