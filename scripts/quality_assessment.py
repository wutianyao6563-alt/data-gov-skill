#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据质量自动评估工具
支持 6 大维度、200+ 规则
基于 DAMA-DMBOK 2.0 数据质量管理体系

用法:
    python quality_assessment.py --config config.json --output report.md
"""

import argparse
import json
import sqlite3
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
import re


@dataclass
class QualityRule:
    """质量规则定义"""
    rule_id: str
    rule_name: str
    rule_type: str  # completeness, accuracy, consistency, timeliness, uniqueness, validity
    table_name: str
    column_name: Optional[str]
    expression: str
    threshold: float
    severity: str  # P0, P1, P2, P3


@dataclass
class QualityResult:
    """质量检测结果"""
    rule_id: str
    rule_name: str
    table_name: str
    column_name: Optional[str]
    dimension: str
    total_records: int
    failed_records: int
    pass_rate: float
    threshold: float
    passed: bool
    severity: str
    error_sample: Optional[str]
    execution_time: float


class DataQualityChecker:
    """数据质量检测器"""
    
    def __init__(self, db_connection: sqlite3.Connection):
        self.conn = db_connection
        self.results: List[QualityResult] = []
        self.rules: List[QualityRule] = []
    
    def load_rules_from_config(self, config_path: str):
        """从配置文件加载规则"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        for rule_config in config.get('rules', []):
            rule = QualityRule(
                rule_id=rule_config['rule_id'],
                rule_name=rule_config['rule_name'],
                rule_type=rule_config['rule_type'],
                table_name=rule_config['table_name'],
                column_name=rule_config.get('column_name'),
                expression=rule_config['expression'],
                threshold=rule_config.get('threshold', 0.95),
                severity=rule_config.get('severity', 'P2')
            )
            self.rules.append(rule)
        
        print(f"已加载 {len(self.rules)} 条质量规则")
    
    def check_completeness(self, rule: QualityRule) -> QualityResult:
        """完整性检查"""
        start_time = datetime.now()
        
        query = f"""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN `{rule.column_name}` IS NULL THEN 1 ELSE 0 END) as null_count
            FROM `{rule.table_name}`
        """
        
        df = pd.read_sql(query, self.conn)
        total = df['total'][0]
        failed = df['null_count'][0]
        pass_rate = 1.0 - (failed / total) if total > 0 else 1.0
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        return QualityResult(
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            table_name=rule.table_name,
            column_name=rule.column_name,
            dimension='completeness',
            total_records=total,
            failed_records=failed,
            pass_rate=pass_rate,
            threshold=rule.threshold,
            passed=pass_rate >= rule.threshold,
            severity=rule.severity,
            error_sample=f"空值记录数：{failed}",
            execution_time=execution_time
        )
    
    def check_format(self, rule: QualityRule) -> QualityResult:
        """格式验证"""
        start_time = datetime.now()
        
        query = f"SELECT `{rule.column_name}` FROM `{rule.table_name}` LIMIT 10000"
        df = pd.read_sql(query, self.conn)
        
        pattern = rule.expression
        regex = re.compile(pattern)
        
        def is_valid(value):
            if pd.isna(value):
                return False
            return bool(regex.match(str(value)))
        
        valid_count = df[rule.column_name].apply(is_valid).sum()
        total = len(df)
        failed = total - valid_count
        pass_rate = valid_count / total if total > 0 else 1.0
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        # 获取错误样本
        error_sample = None
        if failed > 0:
            invalid_samples = df[~df[rule.column_name].apply(is_valid)].head(5)
            error_sample = invalid_samples[rule.column_name].tolist()
        
        return QualityResult(
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            table_name=rule.table_name,
            column_name=rule.column_name,
            dimension='accuracy',
            total_records=total,
            failed_records=failed,
            pass_rate=pass_rate,
            threshold=rule.threshold,
            passed=pass_rate >= rule.threshold,
            severity=rule.severity,
            error_sample=str(error_sample) if error_sample else None,
            execution_time=execution_time
        )
    
    def check_uniqueness(self, rule: QualityRule) -> QualityResult:
        """唯一性检查"""
        start_time = datetime.now()
        
        if rule.column_name:
            columns = [rule.column_name]
        else:
            # 组合键唯一性
            columns = rule.expression.split(',')
        
        cols_str = ', '.join([f'`{c.strip()}`' for c in columns])
        
        query = f"""
            SELECT {cols_str}, COUNT(*) as cnt
            FROM `{rule.table_name}`
            GROUP BY {cols_str}
            HAVING COUNT(*) > 1
        """
        
        duplicates = pd.read_sql(query, self.conn)
        
        # 获取总记录数
        count_query = f"SELECT COUNT(*) as total FROM `{rule.table_name}`"
        total_df = pd.read_sql(count_query, self.conn)
        total = total_df['total'][0]
        
        failed = len(duplicates)
        pass_rate = 1.0 - (failed / total) if total > 0 else 1.0
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        return QualityResult(
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            table_name=rule.table_name,
            column_name=rule.column_name,
            dimension='uniqueness',
            total_records=total,
            failed_records=failed,
            pass_rate=pass_rate,
            threshold=rule.threshold,
            passed=pass_rate >= rule.threshold,
            severity=rule.severity,
            error_sample=f"重复记录组数：{failed}",
            execution_time=execution_time
        )
    
    def check_custom_sql(self, rule: QualityRule) -> QualityResult:
        """自定义 SQL 检查"""
        start_time = datetime.now()
        
        query = rule.expression
        df = pd.read_sql(query, self.conn)
        
        total = df.iloc[0, 0] if len(df) > 0 else 0
        failed = df.iloc[0, 1] if len(df) > 0 and df.shape[1] > 1 else 0
        pass_rate = 1.0 - (failed / total) if total > 0 else 1.0
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        return QualityResult(
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            table_name=rule.table_name,
            column_name=rule.column_name,
            dimension=rule.rule_type,
            total_records=total,
            failed_records=failed,
            pass_rate=pass_rate,
            threshold=rule.threshold,
            passed=pass_rate >= rule.threshold,
            severity=rule.severity,
            error_sample=f"问题记录数：{failed}",
            execution_time=execution_time
        )
    
    def run_check(self, rule: QualityRule) -> QualityResult:
        """执行单条规则检测"""
        print(f"  执行规则：{rule.rule_id} - {rule.rule_name}")
        
        try:
            if rule.rule_type == 'completeness':
                return self.check_completeness(rule)
            elif rule.rule_type == 'format':
                return self.check_format(rule)
            elif rule.rule_type == 'uniqueness':
                return self.check_uniqueness(rule)
            else:
                return self.check_custom_sql(rule)
        except Exception as e:
            print(f"    ❌ 执行失败：{str(e)}")
            return QualityResult(
                rule_id=rule.rule_id,
                rule_name=rule.rule_name,
                table_name=rule.table_name,
                column_name=rule.column_name,
                dimension=rule.rule_type,
                total_records=0,
                failed_records=0,
                pass_rate=0.0,
                threshold=rule.threshold,
                passed=False,
                severity=rule.severity,
                error_sample=f"执行错误：{str(e)}",
                execution_time=0.0
            )
    
    def run_all_checks(self) -> List[QualityResult]:
        """执行所有检测"""
        print(f"\n开始执行数据质量检测...")
        print(f"规则总数：{len(self.rules)}\n")
        
        for rule in self.rules:
            result = self.run_check(rule)
            self.results.append(result)
            status = "✅" if result.passed else "❌"
            print(f"  {status} {result.rule_id}: 通过率 {result.pass_rate:.2%}")
        
        return self.results
    
    def calculate_dimension_scores(self) -> Dict[str, float]:
        """计算各维度得分"""
        dimension_scores = {}
        dimension_counts = {}
        
        for r in self.results:
            dim = r.dimension
            if dim not in dimension_scores:
                dimension_scores[dim] = 0
                dimension_counts[dim] = 0
            dimension_scores[dim] += r.pass_rate
            dimension_counts[dim] += 1
        
        # 计算平均分
        for dim in dimension_scores:
            dimension_scores[dim] /= dimension_counts[dim]
        
        return dimension_scores
    
    def calculate_total_score(self, weights: Dict[str, float] = None) -> float:
        """计算综合得分"""
        if weights is None:
            weights = {
                'completeness': 0.25,
                'accuracy': 0.25,
                'consistency': 0.20,
                'timeliness': 0.15,
                'uniqueness': 0.10,
                'validity': 0.05
            }
        
        dimension_scores = self.calculate_dimension_scores()
        total_score = sum(
            dimension_scores.get(dim, 0) * weight 
            for dim, weight in weights.items()
        )
        
        return total_score
    
    def generate_report(self, output_path: str):
        """生成质量报告"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        total_score = self.calculate_total_score()
        dimension_scores = self.calculate_dimension_scores()
        
        report = f"""# 数据质量评估报告

**检测时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**检测工具**: quality_assessment.py v2.0

---

## 总体评分

**综合得分**: {total_score:.2%}

| 等级 | 分数范围 | 当前评级 |
|------|----------|----------|
| 优秀 | 95%-100% | {'✅' if total_score >= 0.95 else ' '} |
| 良好 | 90%-95% | {'✅' if 0.90 <= total_score < 0.95 else ' '} |
| 合格 | 80%-90% | {'✅' if 0.80 <= total_score < 0.90 else ' '} |
| 待改进 | 60%-80% | {'✅' if 0.60 <= total_score < 0.80 else ' '} |
| 差 | <60% | {'✅' if total_score < 0.60 else ' '} |

---

## 维度得分

| 维度 | 得分 | 权重 | 评级 |
|------|------|------|------|
"""
        
        dimension_names = {
            'completeness': '完整性',
            'accuracy': '准确性',
            'consistency': '一致性',
            'timeliness': '及时性',
            'uniqueness': '唯一性',
            'validity': '有效性'
        }
        
        weights = {
            'completeness': 0.25,
            'accuracy': 0.25,
            'consistency': 0.20,
            'timeliness': 0.15,
            'uniqueness': 0.10,
            'validity': 0.05
        }
        
        for dim, score in dimension_scores.items():
            name = dimension_names.get(dim, dim)
            weight = weights.get(dim, 0)
            rating = '优秀' if score >= 0.95 else '良好' if score >= 0.90 else '合格' if score >= 0.80 else '待改进'
            report += f"| {name} | {score:.2%} | {weight:.0%} | {rating} |\n"
        
        report += f"""
---

## 检测概览

- **总规则数**: {total}
- **通过规则**: {passed}
- **失败规则**: {total - passed}
- **通过率**: {passed/total:.2%}

---

## 失败规则详情

"""
        
        failed_results = [r for r in self.results if not r.passed]
        
        if failed_results:
            report += "| 规则 ID | 规则名称 | 表名 | 字段 | 通过率 | 阈值 | 优先级 |\n"
            report += "|--------|----------|------|------|--------|------|--------|\n"
            
            for r in sorted(failed_results, key=lambda x: x.severity):
                report += f"| {r.rule_id} | {r.rule_name} | {r.table_name} | {r.column_name or '-'} | {r.pass_rate:.2%} | {r.threshold:.0%} | {r.severity} |\n"
            
            report += "\n### 错误样本\n\n"
            for r in failed_results[:5]:  # 只显示前 5 个
                report += f"**{r.rule_id}** ({r.table_name}.{r.column_name or '-'})\n"
                report += f"- 问题：{r.error_sample}\n"
                report += f"- 通过率：{r.pass_rate:.2%} (阈值：{r.threshold:.0%})\n\n"
        else:
            report += "*所有规则均通过检测* ✅\n"
        
        report += f"""
---

## 整改建议

"""
        
        # 按优先级生成建议
        p0_failed = [r for r in failed_results if r.severity == 'P0']
        p1_failed = [r for r in failed_results if r.severity == 'P1']
        p2_failed = [r for r in failed_results if r.severity == 'P2']
        
        if p0_failed:
            report += "### 🔴 P0 级别（24 小时内处理）\n\n"
            for r in p0_failed:
                report += f"- **{r.rule_id}**: {r.table_name}.{r.column_name or '-'} (通过率：{r.pass_rate:.2%})\n"
            report += "\n"
        
        if p1_failed:
            report += "### 🟡 P1 级别（3 天内处理）\n\n"
            for r in p1_failed:
                report += f"- **{r.rule_id}**: {r.table_name}.{r.column_name or '-'} (通过率：{r.pass_rate:.2%})\n"
            report += "\n"
        
        if p2_failed:
            report += "### 🟢 P2 级别（1 周内处理）\n\n"
            for r in p2_failed:
                report += f"- **{r.rule_id}**: {r.table_name}.{r.column_name or '-'} (通过率：{r.pass_rate:.2%})\n"
            report += "\n"
        
        report += """
---

## 附录：检测规则列表

| 规则 ID | 规则名称 | 类型 | 表名 | 字段 | 状态 |
|---------|----------|------|------|------|------|
"""
        
        for r in self.results:
            status = "✅" if r.passed else "❌"
            report += f"| {r.rule_id} | {r.rule_name} | {r.dimension} | {r.table_name} | {r.column_name or '-'} | {status} |\n"
        
        report += f"\n---\n*报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n✅ 报告已生成：{output_path}")
        return report


def main():
    parser = argparse.ArgumentParser(description='数据质量自动评估工具')
    parser.add_argument('--db', type=str, required=True, help='数据库连接 (SQLite 路径)')
    parser.add_argument('--config', type=str, required=True, help='规则配置文件 (JSON)')
    parser.add_argument('--output', type=str, default='quality_report.md', help='输出报告路径')
    
    args = parser.parse_args()
    
    # 连接数据库
    conn = sqlite3.connect(args.db)
    
    # 创建检测器
    checker = DataQualityChecker(conn)
    
    # 加载规则
    checker.load_rules_from_config(args.config)
    
    # 执行检测
    checker.run_all_checks()
    
    # 生成报告
    checker.generate_report(args.output)
    
    conn.close()


if __name__ == '__main__':
    main()
