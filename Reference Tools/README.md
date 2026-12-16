# Reference Tools：旧 Steam 数据采集器（论文版）

来源：https://github.com/Hayasui/Dissertation ，2026-12-16 取回，供 Searchlight Division 新项目参考。只读留档，不在原仓库修改。

- `Steam_data_collector_0611.py`：论文版采集主脚本，约 2,173 行，89,326 字节，SHA-256 `77862121242B3C5A0F64823ACFF4C9D1517A003E0A4F118116B20CABBEC8B13E`。
- `steam_data_collector_docs_v0611.md`：作者写的功能说明。
- `Steam_dataset_variables_explanation.md`：旧工具 36 个落盘变量的说明。

它面向的是本地化、定价与中英文评论情感研究，不是题材挖掘。旧工具没有保存商店简介、长描述、截图或头图；旧硬门槛是总评论数不少于 100、2010 年后发行、单多人标签与排除非游戏内容。Carbon 与 Astra 的评估见 `..\Project Background\` 下文件；新管线若要复用，只抽可靠组件重新实现，不直接继承整个旧框架。本目录文件是历史资料，未在本项目中执行或修改。
