# 📊 data-gov 数据治理专家技能包

**版本**：v2.0.0  
**发布日期**：2026-03-27  
**作者**：OPC - 吴风鹏  
**知识体系**：DAMA-DMBOK 2.0 + 中国数据安全法规

---

## 📖 简介

data-gov 是企业级数据治理专家技能包，基于 DAMA-DMBOK 2.0 国际标准和《数据安全法》《个人信息保护法》等中国法规设计。

适用于：
- 企业数据治理体系建设
- 数据质量评估与改进
- 数据安全合规审计
- 元数据管理与血缘分析

---

## 📦 安装与使用

### 方式一：OpenClaw 技能包

```bash
# 解压到 OpenClaw 技能目录
unzip data-gov-v2.0.0.zip -d ~/.openclaw/workspace/

# 或在 OpenClaw 中加载
openclaw skills load ./data-gov-v2.0.0.zip
```

### 方式二：直接使用

```bash
# 解压
unzip data-gov-v2.0.0.zip -d data-gov/

# 查看主文档
cat data-gov/SKILL.md
```

---

## 📁 目录结构

```
data-gov/
├── README.md                     # 本文件
├── manifest.json                 # 技能包元数据
├── SKILL.md                      # 主入口文档
├── frameworks/
│   └── dama-dmbok-2.0.md         # DAMA 知识体系
├── references/
│   ├── quality-rules.md          # 200+ 质量规则
│   ├── security-classification.md # 安全分级分类
│   ├── metadata-schema.md        # 元数据模型
│   ├── compliance-checklist.md   # 合规检查清单
│   └── data-standards.md         # 数据标准模板
├── scripts/
│   ├── quality_assessment.py     # 质量自动评估
│   ├── classification_scanner.py # 分级分类扫描
│   └── lineage_analyzer.py       # 血缘分析工具
├── templates/
│   ├── data-dictionary-template.md    # 数据字典模板
│   ├── quality-report-template.md     # 质量报告模板
│   └── governance-policy-template.md  # 治理制度模板
└── examples/
    ├── financial-data-governance.md   # 金融行业案例
    ├── healthcare-compliance.md       # 医疗健康合规
    └── retail-master-data.md          # 零售主数据
```

---

## 🛠️ 脚本使用

### 环境要求

- Python 3.8+
- pandas

```bash
pip install pandas
```

### 数据质量评估

```bash
cd scripts

python quality_assessment.py \
  --db ../data/sample.db \
  --config quality_config.json \
  --output ../reports/quality_report.md
```

### 数据分级分类扫描

```bash
cd scripts

python classification_scanner.py \
  --db ../data/sample.db \
  --output ../reports/classification_report.md
```

### 数据血缘分析

```bash
cd scripts

python lineage_analyzer.py \
  --db ../data/metadata.db \
  --output ../reports/lineage_report.md
```

---

## 💼 服务产品

| 服务 | 价格 | 交付周期 | 核心交付物 |
|------|------|----------|------------|
| 数据治理咨询 | ¥10,000 起 | 5-7 天 | 治理框架、制度文档、实施路线 |
| 数据质量评估 | ¥8,000 起 | 3-5 天 | 质量报告、问题清单、整改方案 |
| 数据安全合规 | ¥15,000 起 | 5-10 天 | 分级分类、合规审计、整改路线 |
| 元数据管理 | ¥12,000 起 | 5-7 天 | 元数据模型、血缘图谱、资产目录 |

---

## 📚 行业案例

### 金融行业
- **客户**：某城商行（资产 5000 亿）
- **项目金额**：¥120 万
- **周期**：6 个月
- **成果**：数据质量从 78% 提升至 96%

### 医疗行业
- **客户**：某三甲医院（床位 2000 张）
- **项目金额**：¥98 万
- **周期**：5 个月
- **成果**：通过个保法合规审计

### 零售行业
- **客户**：某连锁零售（500+ 门店）
- **项目金额**：¥85 万
- **周期**：6 个月
- **成果**：新品上架从 7 天降至 2 天

---

## 📞 联系支持

- **官网**：https://clawhub.com/skills/data-gov
- **邮箱**：data-gov@opc.ai
- **微信**：opc-data-gov

---

## 📄 许可证

商业许可 - 未经授权不得用于商业目的

---

## 🔄 版本历史

### v2.0.0 (2026-03-27)
- ✅ 基于 DAMA-DMBOK 2.0 完整重构
- ✅ 新增 200+ 数据质量规则库
- ✅ 新增 3 个自动化 Python 脚本
- ✅ 新增 3 个行业案例
- ✅ 新增 3 个实用模板

### v1.0.0 (2026-03-05)
- ✅ 初始版本发布

---

*最后更新：2026-03-27*
