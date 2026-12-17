# 当前状态

Current stage: 阶段一规划：需求清单已送反重力 CLI Neon 并收回执（2026-12-17），待用户拍板 B0 补证与 6 项待裁后落阶段一规格
Current objective: 用户审阅 `外审\20261217_管线搭建规划_Neon\receipt_Neon_管线搭建需求_20261217.md` 与 `过程记录\需求清单_Neon_管线搭建_20261217_草稿.md`（送件稿），拍板是否先跑 B0 评论接口参数补证及 Neon 6 项待裁；再按结论起草阶段一规格与固定输入验收样张报签
Last updated: 2026-12-17

> 2026-12-16 建立。三行英文键是工作台项目卡同步读的字段，中文小节只作人读补充，状态以三行为准。过期信息删掉，不堆历史。

## 当前卡点

- 无硬卡点。需求清单已按用户 2026-12-17 指示补入「信息不全或证据不充分时主动使用 web search」要求并送出；反重力 CLI Neon（`gemini-4-neon-high`，thread `sd_pipeline_plan_20261217` round 1，439.37 秒，269,723 tokens）已回执 87,871 字节，存 `外审\20261217_管线搭建规划_Neon\`。
- Neon 用 web search 查到关键新事实（W1–W7）：Step 0 探针 3 新评论接口读数 5/5 偏低疑因参数错配（新接口语言字段应为数组 `languages`、`purchase_type`/`review_type`/`filter` 为 int32 枚举、标准载体 `input_json`、`num_per_page=0` 退回默认 20）；商店静态页仅总评论 >2,000 且单语种 ≥200 才显示 `English Reviews`，低评区间只显全语种 `All Reviews`，不能直接当英文门槛基准。她建议先跑 B0 补证批（5–10 分钟、约 40 次请求）核对正确参数，再签阶段一规格。
- Neon 另指出 5 处工程缺口：先评论门槛后 `appdetails` 验型以降请求量；配置/人审表建议零依赖 TOML+HTML/CSV；`.gitignore` 需补 `cache/` 与 `runs/`；`sort_by=Reviews_DESC` 是好评率排序不能当评论量抽样，Step0 `steam_helpers.py` 第 4–6 层 XPath 需按旧脚本收紧；成人分级隔离、Early Access 去留、同系列 `series_key` 来源、CSV BOM 开关需拍板。
- 当前 Step 0 实测记录仍是原始实测存档，未改写；Neon 回执对 Q1 的根因判断属待 B0 实测验证的规划建议，尚未当作定论。

## 未决（Neon 回执第八节 6 项待裁，均倾向做法甲）

1. B0 评论接口参数补证是否先于阶段一规格签字执行（Neon 倾向先跑 B0；约 35–45 次请求，≤3 分钟，必要时补 1–2 款 80–120 评样本）。
2. 主题配置与人审样表用零依赖 `topics/fashion.toml` + `review.html`/`review.csv`，还是装 `PyYAML`/`openpyxl` 出原规划的 YAML/XLSX。
3. 采集顺序改为「先英文评论门槛→达标与备查候选再拉 `appdetails` 验型与详情」，而非原 COL-01 的先验型后门槛。
4. 成人内容自动隔离边界（倾向隔离 `ids` 含 3 或 4，仅含 5 的普通换装作标 `mature_flagged` 留主池）与 Early Access 默认纳入。
5. CSV 编码：内部与明细 UTF-8 无 BOM，人审首选 HTML，Excel CSV 用显式 `--excel-bom` 开关。
6. 六个宽标签策略（Otome 全量；Shop Keeper/Job Simulator 分段冷却尝试全量；Life Sim/Cozy/Character Customization 用交集+抽样）与中文 6–8 词轻量对照是否按建议开启。
- 首期采集路线建议（记录第九节）中「以商店静态页作当前核对基准」已被 Neon 外部检索指出低评区间口径不成立，待 B0 实测后重定；原路线建议其余部分与需求清单为底稿。
- 阶段一规格、固定输入验收样张与批次划分待上述拍板后起草；外部咨询仅为底稿，「时尚」是试点题材，最终对外表形态保持开放。
