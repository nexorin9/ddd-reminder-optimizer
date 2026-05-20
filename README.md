# DDDReminderOptimizer

抗菌药物提醒疲劳优化系统 — 分析 HIS 抗菌药物医嘱数据，量化各科室/药品的提醒密度与 DDD 实际消耗的相关性，输出「提醒有效性评分」和「降频优化建议」，让临床药师从「被动接收海量提醒」转为「主动优化提醒策略」。

## 核心功能

- **提醒有效性分析**：计算每个科室/药品组合的提醒频率与 DDD 消耗的 Pearson 相关系数
- **低效提醒检测**：基于有效性评分识别「低效提醒组合」（高提醒频率 + 低 DDD 消耗）
- **降频建议生成**：为每个低效组合生成可操作的降频建议和预期效果估算
- **多格式报告**：支持 CLI 彩色表格、JSON、CSV、Excel、HTML 可视化报告

## 技术栈

- Python 3.10+（规则引擎 + 数据分析）
- Rich（CLI 彩色输出）
- Pandas（数据处理）
- NumPy（相关系数计算）
- PyYAML（配置管理）
- OpenPyXL（Excel 导出）

## 目录结构

```
ddd-reminder-optimizer/
├── data_adapter/          # 数据适配层
│   ├── config.py          # 配置管理
│   ├── models.py          # 数据模型
│   ├── csv_reader.py      # CSV 读取器
│   ├── validators.py      # 数据验证器
│   ├── normalizer.py      # 数据标准化器
│   └── adapter.py          # 适配器整合
├── analysis_engine/       # 分析引擎
│   ├── frequency_aggregator.py   # 提醒频率聚合
│   ├── consumption_aggregator.py # DDD 消耗聚合
│   ├── correlation_calculator.py # 相关系数计算
│   ├── effectiveness_scorer.py   # 有效性评分
│   ├── inefficiency_detector.py  # 低效检测
│   └── engine.py           # 引擎整合
├── report_generator/      # 报告生成器
│   ├── cli_reporter.py     # CLI 彩色表格
│   ├── suggestion_generator.py # 降频建议
│   ├── exporter.py         # 多格式导出
│   ├── html_chart_generator.py # 图表生成
│   └── html_reporter.py    # HTML 报告
├── templates/             # 报告模板
│   └── report_template.html
├── data/                  # 数据目录
├── scripts/               # 脚本
└── tests/                 # 测试
```

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 分析命令

```bash
python main.py analyze --ddd data/sample_ddd_consumption.csv --reminder data/sample_reminder_log.csv
```

### 导出命令

```bash
python main.py export --input results.json --format csv
```

### 配置查看

```bash
python main.py config-show
```

## 配置说明

编辑 `config.yaml` 配置数据路径和分析参数：

- `ddd_csv_path`: DDD 消耗数据路径
- `reminder_csv_path`: 提醒日志路径
- `dept_mapping_path`: 科室映射表路径
- `ewma_alpha`: EWMA 平滑参数
- `low_efficiency_threshold`: 低效阈值（默认 40）

## 输出示例

系统输出包含：
- **提醒有效性评分表**（科室、药品、提醒次数、DDD 消耗、相关系数、有效性评分）
- **低效提醒清单**（优先级、科室、药品、当前提醒次数、建议频率）
- **摘要统计**（总提醒次数、总 DDD 消耗、平均有效性评分）

### CLI 输出示例

```
╭──────────────────────────────────────────────────────────────╮
│           抗菌药物提醒有效性分析报告                          │
├──────────────────────────────────────────────────────────────┤
│  总提醒次数: 1,234  │ 总DDD消耗: 5,678  │ 平均有效性评分: 72.5 │
╰──────────────────────────────────────────────────────────────╯

低效提醒组合（需要优化）:
  1. [高优先级] 内科 - 阿莫西林胶囊
     当前: 45次/日 → 建议: 15次/日 (预期DDD变化: -5%)
```

## 常见问题

**Q: 提示「CSV 文件不存在」？**
A: 请检查 `--ddd` 和 `--reminder` 参数指定的文件路径是否正确，或在 `config.yaml` 中配置默认路径。

**Q: 提示「数据不足，无法计算相关系数」？**
A: 当前版本要求每个科室/药品组合至少 5 条记录才能计算 Pearson 相关系数。建议检查数据时间范围是否足够。

**Q: 如何理解有效性评分？**
A: 评分范围 0-100 分，综合考虑相关系数（40%）、提醒密度（30%）、DDD 消耗（30%）。评分越高表示提醒越有效。

**Q: 支持哪些数据格式？**
A: 当前支持 CSV 格式。DDD 消耗数据需包含：日期、科室、药品编码、DDD 值、消耗量。提醒日志需包含：日期、科室、药品编码、提醒次数。

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |