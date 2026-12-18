# 四大安全顶会研究地图 · 数据说明

[打开全量仪表盘](../dashboard/security-research-full.html) · [逐篇 CSV](../data/papers_full.csv) · [来源和采集时间](../data/full_sources.csv) · [标题分类规则](../data/topic_rules.json)

下载 HTML 后用浏览器打开即可。全部数据嵌入文件，统计、检索和 CSV 导出可离线运行，访问论文页需要联网。快照采集于 2026 年 12 月 18 日。旧版仪表盘、样例和历史汇总保持原样，以下数字仅对应全量版。

## 覆盖范围

按会议举办年份汇总官方研究论文清单，不含独立 workshop、海报或演讲。点击每届的篇数可访问相应来源。

| 会议 | 2025 | 2026 | 合计 |
| --- | ---: | ---: | ---: |
| ACM CCS | [316](https://www.sigsac.org/ccs/CCS2025/accepted-papers/) | [486](https://www.sigsac.org/ccs/CCS2026/program/accepted-papers.html) | 802 |
| NDSS | [211](https://www.ndss-symposium.org/ndss2025/accepted-papers/) | [265](https://www.ndss-symposium.org/ndss2026/accepted-papers/) | 476 |
| IEEE S&P | [255](https://www.sp2025.ieee-security.org/accepted-papers.html) | [254](https://sp2026.ieee-security.org/accepted-papers.html) | 509 |
| USENIX Security | [438](https://www.usenix.org/sites/default/files/sec25_contents.pdf) | [362](https://www.usenix.org/sites/default/files/sec26_contents.pdf) | 800 |
| **全部** | **1,220** | **1,367** | **2,587** |

- CCS 2025 使用官网页面加载的 [JSON](https://www.sigsac.org/ccs/CCS2025/assets/accepted-papers.json)。CCS 2026 提取两个轮次的表格，排除表头。
- NDSS 取各届官方录用列表中的论文页链接，现场报告数量可能不同。
- IEEE S&P 2026 的 254 篇含第一轮 118 篇、第二轮 135 篇及页面另列的 “Accepted Cycle 1 2025” 论文 1 篇。该论文未在 2025 届列表重复出现。
- USENIX Security 从 [2025 技术日程](https://www.usenix.org/conference/usenixsecurity25/technical-sessions) 和 [2026 技术日程](https://www.usenix.org/conference/usenixsecurity26/technical-sessions) 提取研究论文，排除 Enigma 和获奖讨论。按两年论文集目录核对起始页条目数及归一化标题。旧版采用 [2025 主席说明](https://www.usenix.org/sites/default/files/sec25_message.pdf) 的当届投稿录用数 407，新版按论文集收录数 438 统计。不宜用本表反推投稿录用率。

## 从趋势回到论文

1. 先看“哪些方向的占比在变”，按升幅、降幅或篇数排序。年度占比的分母是当前筛选范围内该年所有题录。变化按未舍入的百分比相减，保留两位小数。某年无数据时不计算变化。
2. 选择一个专题查看命中标题。比如 Agent 匹配独立词 agent、agents、agentic，2025 年 9 篇（0.74%），2026 年 36 篇（2.63%）。名称可能包含非大模型语境，建议逐篇检查摘要。换到单个会议，可检查增长是否集中在特定会议。
3. 点击标题展开作者和相关方向。论文页可直接跳转，官网清单链接对浏览器支持和页面轮次有依赖，定位失败时切换到对应轮次后搜索标题。导出 CSV 包含当前筛选的全部匹配项，跨页有效。

## 标注与边界

- 每行含快照内编号、会议、年份、标题、官网作者署名、轮次或分会场（如有）、链接及类型、来源、主方向、其他匹配方向和专题。编号来自官网顺序，更新时可能变化。署名保留来源中的机构信息，不能直接用于统计独立作者数。
- 对标题执行 Unicode NFKC、英文小写与连字符归一化。按规则顺序首次匹配得到 16 个主方向之一，其余命中写入 related。213 篇归入“其他或待判断”。热力图按主方向计数，会内占比的分母为同一列的总篇数。
- 专题词云按 51 组表达式独立匹配，1,276 篇至少命中一组。每篇在同一组中只计一次，各组可重叠。标题高频词视图另行扫描全部入选标题，取含字母且长度至少为 2 的英文或字母数字组合，去除通用词，按包含该词的论文数列出前 50 名。停用词见 [页面源码](../scripts/atlas/DashboardContent.jsx)。
- 所有题录的编号、标题、作者和来源均有值。将标题标准化后去除标点及非 ASCII 字母数字，未发现同名重复。该检查不能识别改名版本。未逐篇阅读全文，也未人工验证所有分类。两届数据只用于定位复核线索，不能据此推断选题创新性或未来趋势。

## 复现

从仓库根目录运行。已有逐篇 CSV 时仅需 Python 3 标准库重新生成数据快照。

```powershell
python -X utf8 scripts/build_full.py
```

从官网重新采集需 Python 的 requests、beautifulsoup4、lxml 及 Poppler 或其他提供 pdftotext 的工具，执行后会更新全量 CSV 和来源记录。官网结构或届次清单变化时须复核计数和方法说明。

```powershell
python -X utf8 scripts/fetch_lists.py
foreach ($year in 25,26) {
    Invoke-WebRequest "https://www.usenix.org/sites/default/files/sec${year}_contents.pdf" -OutFile "work/lists/us${year}.pdf"
    pdftotext -layout "work/lists/us${year}.pdf" "work/lists/us${year}.toc"
}
python -X utf8 scripts/extract_lists.py
python -X utf8 scripts/build_full.py --fresh
```

重新打包 HTML 需要 Node.js 和 Data Analytics 插件的 HTML 构建工具（本次使用 1.2.3-hosted.2）。把下方参数替换为插件安装目录中的实际路径。生成器在 work/atlas 下准备临时项目，校验并导出 dashboard/security-research-full.html。阅读现成 HTML 无需上述依赖。

```powershell
python -X utf8 scripts/atlas/build.py "<插件目录>/output_formats/html"
```
