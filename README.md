# 四大安全顶会近两年论文调研

本项目面向导师汇报和后续论文选题，覆盖 2025–2026 年 CCS、NDSS、IEEE S&P、USENIX Security。

## 目录

- `data/conference_summary.csv` 会议级汇总，记录官方来源、数量和置信度
- `data/papers.csv` 当前版本的代表性论文锚点，后续可替换为全量条目
- `data/directions.json` 一级方向、关键词和研究问题
- `dashboard/security-research-dashboard.html` 离线可打开的交互式仪表盘
- `report/research-plan.md` 研究计划、分类规范、质控流程和汇报结构

## 使用方式

直接双击打开 `dashboard/security-research-dashboard.html`。页面不依赖本地服务器，筛选、检索、图表、词云和论文详情均在浏览器本地运行。

更新时优先修改 `data/`，再从项目根目录运行 `python scripts/build_dashboard.py` 把论文表嵌入 HTML。当前页面内置的是“基线快照”，其中已区分正式数量、当前官方页面解析数量和估计数量。

## 重要边界

当前版本已经建立完整的研究框架和展示层，但论文条目仍是“代表性锚点 + 会议级总量”的基线版本。标题信号图只用于发现方向，不等于对全部论文的最终人工编码结果。完成全量采集后，应把 `data/papers.csv` 扩展到每篇论文，并重新运行分类复核。
