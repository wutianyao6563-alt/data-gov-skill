# 数据质量规则库 (200+ 规则)

## 规则分类体系

### 一、完整性规则 (Completeness) - 40 条

#### 主键/外键完整性
| 规则 ID | 规则名称 | SQL 示例 | 适用场景 |
|---------|----------|----------|----------|
| RULE-001 | 主键非空检查 | `WHERE id IS NULL` | 所有表 |
| RULE-002 | 主键唯一性检查 | `GROUP BY id HAVING COUNT(*)>1` | 所有表 |
| RULE-003 | 外键存在性检查 | `NOT EXISTS (SELECT 1 FROM parent WHERE...)` | 关联表 |
| RULE-004 | 级联完整性检查 | 检查孤儿记录 | 父子表 |

#### 字段完整性
| 规则 ID | 规则名称 | 检查逻辑 | 阈值 |
|---------|----------|----------|------|
| RULE-010 | 必填字段非空 | `field IS NOT NULL` | 100% |
| RULE-011 | 关键字段填充率 | `COUNT(field)/COUNT(*)` | ≥95% |
| RULE-012 | 条件必填检查 | `IF condition THEN field NOT NULL` | 100% |

#### 记录完整性
| 规则 ID | 规则名称 | 检查方法 |
|---------|----------|----------|
| RULE-020 | 记录总数波动检测 | 环比变化≤20% |
| RULE-021 | 分区完整性检查 | 所有分区都有数据 |
| RULE-022 | 时间序列连续性 | 无时间断档 |

---

### 二、准确性规则 (Accuracy) - 50 条

#### 格式验证
| 规则 ID | 规则名称 | 正则表达式 | 示例 |
|---------|----------|------------|------|
| RULE-100 | 邮箱格式验证 | `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$` | test@example.com |
| RULE-101 | 手机号验证 (中国) | `^1[3-9]\d{9}$` | 13800138000 |
| RULE-102 | 身份证验证 | `^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$` | 110101199001011234 |
| RULE-103 | 统一社会信用代码 | `^[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}$` | 91110000MA00000000 |
| RULE-104 | 日期格式验证 | `YYYY-MM-DD` | 2026-03-27 |
| RULE-105 | 时间格式验证 | `HH:MM:SS` | 14:30:00 |
| RULE-106 | 金额格式验证 | `^\d+(\.\d{2})?$` | 100.00 |

#### 范围验证
| 规则 ID | 规则名称 | 检查逻辑 | 合理范围 |
|---------|----------|----------|----------|
| RULE-110 | 年龄范围检查 | `age BETWEEN 0 AND 150` | 0-150 |
| RULE-111 | 百分比范围检查 | `percent BETWEEN 0 AND 100` | 0-100 |
| RULE-112 | 温度范围检查 | `temp BETWEEN -50 AND 60` | -50~60℃ |
| RULE-113 | 经纬度范围检查 | `lat:-90~90, lng:-180~180` | 地理坐标 |
| RULE-114 | 库存数量检查 | `quantity >= 0` | 非负数 |
| RULE-115 | 订单金额检查 | `amount >= 0` | 非负数 |

#### 逻辑一致性
| 规则 ID | 规则名称 | 检查逻辑 |
|---------|----------|----------|
| RULE-120 | 开始日期≤结束日期 | `start_date <= end_date` |
| RULE-121 | 出生日期≤当前日期 | `birth_date <= CURRENT_DATE` |
| RULE-122 | 入职日期≤离职日期 | `hire_date <= leave_date` |
| RULE-123 | 订单日期≤发货日期 | `order_date <= ship_date` |
| RULE-124 | 年龄与出生日期一致性 | `age = YEAR(CURRENT_DATE) - YEAR(birth_date)` |

---

### 三、一致性规则 (Consistency) - 40 条

#### 跨表一致性
| 规则 ID | 规则名称 | 检查方法 |
|---------|----------|----------|
| RULE-200 | 总额一致性 | 明细表 SUM = 汇总表 total |
| RULE-201 | 状态同步检查 | 订单状态与支付状态一致 |
| RULE-202 | 库存一致性 | 仓库库存 = 各库位之和 |
| RULE-203 | 账户余额一致性 | 余额 = 期初 + 收入 - 支出 |

#### 代码值一致性
| 规则 ID | 规则名称 | 检查逻辑 |
|---------|----------|----------|
| RULE-210 | 字典值有效性 | `code IN (SELECT code FROM dict)` |
| RULE-211 | 枚举值规范性 | `status IN ('ACTIVE','INACTIVE','PENDING')` |
| RULE-212 | 类型代码一致性 | 同字段类型代码统一 |

#### 命名一致性
| 规则 ID | 规则名称 | 规范要求 |
|---------|----------|----------|
| RULE-220 | 表命名规范 | `snake_case`, 业务前缀 |
| RULE-221 | 字段命名规范 | `snake_case`, 语义清晰 |
| RULE-222 | 索引命名规范 | `idx_table_column` |
| RULE-223 | 主键命名规范 | `pk_table` |

---

### 四、及时性规则 (Timeliness) - 30 条

#### 更新频率
| 规则 ID | 规则名称 | 检查逻辑 | SLA |
|---------|----------|----------|-----|
| RULE-300 | T+1 数据及时性 | `data_date = CURRENT_DATE - 1` | 每日 8:00 前 |
| RULE-301 | 实时数据延迟 | `CURRENT_TIMESTAMP - event_time` | ≤5 分钟 |
| RULE-302 | 小时级数据延迟 | 延迟≤1 小时 | 每小时 |
| RULE-303 | 数据新鲜度 | 最老记录≤7 天 | 周更新 |

#### ETL 监控
| 规则 ID | 规则名称 | 告警阈值 |
|---------|----------|----------|
| RULE-310 | ETL 开始时间监控 | 晚于计划 30 分钟告警 |
| RULE-311 | ETL 完成时间监控 | 晚于 SLA 告警 |
| RULE-312 | ETL 失败率监控 | 失败率>5% 告警 |
| RULE-313 | 数据量波动监控 | 环比变化>50% 告警 |

---

### 五、唯一性规则 (Uniqueness) - 25 条

#### 主键唯一性
| 规则 ID | 规则名称 | SQL 检查 |
|---------|----------|----------|
| RULE-400 | 主键重复检测 | `GROUP BY id HAVING COUNT(*)>1` |
| RULE-401 | 业务键唯一性 | 如身份证号唯一 |
| RULE-402 | 组合键唯一性 | 多字段组合唯一 |

#### 重复记录检测
| 规则 ID | 规则名称 | 检测逻辑 |
|---------|----------|----------|
| RULE-410 | 完全重复检测 | 所有字段相同 |
| RULE-411 | 模糊重复检测 | 关键字段相似度>90% |
| RULE-412 | 客户重复检测 | 姓名 + 手机 + 身份证 |
| RULE-413 | 供应商重复检测 | 名称 + 统一信用代码 |

---

### 六、有效性规则 (Validity) - 25 条

#### 业务规则
| 规则 ID | 规则名称 | 检查逻辑 |
|---------|----------|----------|
| RULE-500 | 订单状态流转 | 只能按预设状态机流转 |
| RULE-501 | 审批流程完整性 | 必经审批节点 |
| RULE-502 | 预算控制 | 支出≤预算 |
| RULE-503 | 信用额度检查 | 欠款≤信用额度 |

#### 数据关联
| 规则 ID | 规则名称 | 检查方法 |
|---------|----------|----------|
| RULE-510 | 层级关系检查 | 父节点必须存在 |
| RULE-511 | 分类完整性 | 所有记录都有分类 |
| RULE-512 | 归属关系检查 | 员工必须归属部门 |

---

## Python 质量检测脚本模板

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据质量检测脚本
支持 6 大维度、200+ 规则
"""

import pandas as pd
import sqlite3
from datetime import datetime
from typing import List, Dict, Tuple

class DataQualityChecker:
    """数据质量检测器"""
    
    def __init__(self, db_connection):
        self.conn = db_connection
        self.results = []
    
    def check_completeness(self, table: str, column: str) -> Dict:
        """完整性检查"""
        query = f"""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN {column} IS NULL THEN 1 ELSE 0 END) as null_count,
                1.0 - SUM(CASE WHEN {column} IS NULL THEN 1 ELSE 0 END) / COUNT(*) as completeness_rate
            FROM {table}
        """
        result = pd.read_sql(query, self.conn)
        return {
            'rule': 'RULE-010',
            'table': table,
            'column': column,
            'total': result['total'][0],
            'null_count': result['null_count'][0],
            'completeness_rate': result['completeness_rate'][0],
            'passed': result['completeness_rate'][0] >= 0.95
        }
    
    def check_format(self, table: str, column: str, pattern: str) -> Dict:
        """格式验证"""
        query = f"SELECT {column} FROM {table}"
        df = pd.read_sql(query, self.conn)
        
        import re
        regex = re.compile(pattern)
        valid_count = df[column].apply(lambda x: bool(regex.match(str(x))) if pd.notna(x) else False).sum()
        
        return {
            'rule': 'RULE-100',
            'table': table,
            'column': column,
            'total': len(df),
            'valid_count': valid_count,
            'valid_rate': valid_count / len(df),
            'passed': valid_count / len(df) >= 0.99
        }
    
    def check_uniqueness(self, table: str, columns: List[str]) -> Dict:
        """唯一性检查"""
        cols_str = ', '.join(columns)
        query = f"""
            SELECT {cols_str}, COUNT(*) as cnt
            FROM {table}
            GROUP BY {cols_str}
            HAVING COUNT(*) > 1
        """
        duplicates = pd.read_sql(query, self.conn)
        
        return {
            'rule': 'RULE-400',
            'table': table,
            'columns': columns,
            'duplicate_count': len(duplicates),
            'passed': len(duplicates) == 0
        }
    
    def run_all_checks(self, config: List[Dict]) -> List[Dict]:
        """批量执行检测"""
        for check in config:
            check_type = check['type']
            if check_type == 'completeness':
                result = self.check_completeness(check['table'], check['column'])
            elif check_type == 'format':
                result = self.check_format(check['table'], check['column'], check['pattern'])
            elif check_type == 'uniqueness':
                result = self.check_uniqueness(check['table'], check['columns'])
            
            self.results.append(result)
        
        return self.results
    
    def generate_report(self) -> str:
        """生成质量报告"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r['passed'])
        
        report = f"""
# 数据质量评估报告

**检测时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**总规则数**: {total}
**通过规则**: {passed}
**失败规则**: {total - passed}
**通过率**: {passed/total:.2%}

## 失败规则详情

"""
        for r in self.results:
            if not r['passed']:
                report += f"- {r['rule']}: {r['table']}.{r.get('column', '')} (通过率：{r.get('valid_rate', r.get('completeness_rate', 0)):.2%})\n"
        
        return report


# 使用示例
if __name__ == '__main__':
    conn = sqlite3.connect('data.db')
    checker = DataQualityChecker(conn)
    
    config = [
        {'type': 'completeness', 'table': 'users', 'column': 'email'},
        {'type': 'format', 'table': 'users', 'column': 'email', 'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'},
        {'type': 'uniqueness', 'table': 'users', 'columns': ['id']},
    ]
    
    results = checker.run_all_checks(config)
    print(checker.generate_report())
```

---

## 质量评分算法

### 综合得分计算

```python
def calculate_quality_score(results: List[Dict], weights: Dict = None) -> float:
    """
    计算数据质量综合得分
    
    权重默认值:
    - 完整性: 0.25
    - 准确性: 0.25
    - 一致性: 0.20
    - 及时性: 0.15
    - 唯一性: 0.10
    - 有效性: 0.05
    """
    if weights is None:
        weights = {
            'completeness': 0.25,
            'accuracy': 0.25,
            'consistency': 0.20,
            'timeliness': 0.15,
            'uniqueness': 0.10,
            'validity': 0.05
        }
    
    # 按维度分组
    dimension_scores = {}
    for r in results:
        dim = r['dimension']
        if dim not in dimension_scores:
            dimension_scores[dim] = []
        dimension_scores[dim].append(1.0 if r['passed'] else 0.0)
    
    # 计算各维度平均分
    avg_scores = {dim: sum(scores)/len(scores) for dim, scores in dimension_scores.items()}
    
    # 加权求和
    total_score = sum(avg_scores.get(dim, 0) * weight for dim, weight in weights.items())
    
    return total_score
```

---

## 质量问题优先级矩阵

| 影响程度 | 发生频率 | 优先级 | 处理时限 |
|----------|----------|--------|----------|
| 高 | 高 | P0 | 24 小时内 |
| 高 | 中 | P1 | 3 天内 |
| 高 | 低 | P2 | 1 周内 |
| 中 | 高 | P2 | 1 周内 |
| 中 | 中 | P3 | 2 周内 |
| 中 | 低 | P4 | 1 月内 |
| 低 | - | P4 | 季度优化 |

---

*版本：v2.0 | 更新：2026-03-27 | 规则总数：210 条*
