#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分级分类自动扫描器
基于字段名、数据模式、内容分析进行智能分类
依据：《数据安全法》《个人信息保护法》GB/T 35273-2020

用法:
    python classification_scanner.py --db data.db --output classification_report.md
"""

import argparse
import sqlite3
import pandas as pd
import re
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class ColumnClassification:
    """字段分类结果"""
    table_name: str
    column_name: str
    data_type: str
    sensitivity_level: str  # L1, L2, L3, L4, L5
    data_type_inferred: str  # id_card, mobile, email, etc.
    identification_method: str  # keyword, pattern, content
    confidence: float  # 0-1
    reason: str
    protection_suggestions: List[str]


class DataClassifier:
    """数据分级分类器"""
    
    # 敏感字段关键词（中文 + 英文）
    SENSITIVE_KEYWORDS = {
        'L4': [
            '身份证', 'id_card', 'identity', 'identity_card', 'citizen_id',
            '银行卡', 'bank_card', 'credit_card', 'debit_card', 'account_no',
            '密码', 'password', 'passwd', 'pwd', 'secret',
            '薪资', 'salary', 'income', 'wage', 'bonus',
            '生物识别', 'biometric', 'fingerprint', 'face_id', 'iris',
            '健康', 'health', 'medical', '疾病', '病历',
            '宗教', 'religion', '信仰',
            '性取向', 'sexual',
            '犯罪', 'crime', 'criminal',
            '征信', 'credit_score', 'credit_report',
            '财产', 'property', 'asset', '存款', '理财'
        ],
        'L3': [
            '手机', 'mobile', 'phone', 'telephone', 'tel',
            '邮箱', 'email', 'mail', 'e-mail',
            '地址', 'address', '住址', '居住地',
            '姓名', 'name', 'username', 'real_name',
            '生日', 'birth', 'birthday', 'birth_date',
            '年龄', 'age',
            '性别', 'gender', 'sex',
            '国籍', 'nationality',
            '婚姻', 'marriage', 'marital',
            '教育', 'education', '学历',
            '职业', 'occupation', 'job', 'position',
            '订单', 'order', 'purchase',
            '交易', 'transaction', 'trade',
            '合同', 'contract', 'agreement',
            '客户', 'customer', 'client',
            '用户', 'user', 'account'
        ]
    }
    
    # 数据模式识别（正则表达式）
    PATTERNS = {
        'id_card': {
            'pattern': r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$',
            'level': 'L4',
            'name': '身份证号'
        },
        'mobile': {
            'pattern': r'^1[3-9]\d{9}$',
            'level': 'L3',
            'name': '手机号'
        },
        'email': {
            'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'level': 'L3',
            'name': '邮箱'
        },
        'bank_card': {
            'pattern': r'^[3-6]\d{12,18}$',
            'level': 'L4',
            'name': '银行卡号'
        },
        'uscc': {
            'pattern': r'^[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}$',
            'level': 'L4',
            'name': '统一社会信用代码'
        },
        'passport': {
            'pattern': r'^[A-Z0-9]{6,10}$',
            'level': 'L4',
            'name': '护照号'
        },
        'date_of_birth': {
            'pattern': r'^(18|19|20)\d{2}[-/](0[1-9]|1[0-2])[-/](0[1-9]|[12]\d|3[01])$',
            'level': 'L3',
            'name': '出生日期'
        }
    }
    
    # 数据保护建议
    PROTECTION_SUGGESTIONS = {
        'L1': ['无需特殊保护', '确保内容准确性'],
        'L2': ['员工访问控制', '内部网络传输', '基础日志审计'],
        'L3': ['严格访问控制（RBAC）', '传输加密（TLS）', '存储加密', '操作审计', '脱敏展示'],
        'L4': ['最小权限原则', '端到端加密', '数据脱敏/匿名化', '完整审计追踪', 'DLP 防泄漏', '水印溯源'],
        'L5': ['物理隔离', '多人控制（双人原则）', '硬件加密模块', '完整生命周期管控', '定期安全审计']
    }
    
    def __init__(self, db_connection: sqlite3.Connection):
        self.conn = db_connection
        self.classifications: List[ColumnClassification] = []
    
    def classify_by_keyword(self, column_name: str) -> Optional[Tuple[str, str]]:
        """通过关键词匹配分类"""
        column_lower = column_name.lower()
        
        for level, keywords in self.SENSITIVE_KEYWORDS.items():
            for kw in keywords:
                if kw.lower() in column_lower:
                    return level, f'关键词匹配：{kw}'
        
        return None
    
    def classify_by_pattern(self, sample_values: List[str]) -> Optional[Tuple[str, str, str]]:
        """通过数据模式匹配分类"""
        for pattern_name, pattern_info in self.PATTERNS.items():
            regex = re.compile(pattern_info['pattern'])
            match_count = sum(1 for v in sample_values if regex.match(str(v).strip()))
            
            if match_count > len(sample_values) * 0.8:  # 80% 匹配
                return pattern_info['level'], pattern_name, f'模式匹配：{pattern_info["name"]}'
        
        return None
    
    def classify_by_content(self, sample_values: List[str]) -> Optional[Tuple[str, str]]:
        """通过内容分析分类"""
        # 检查是否为数字且长度 18（可能是身份证）
        numeric_values = [v for v in sample_values if str(v).isdigit() and len(str(v)) == 18]
        if len(numeric_values) > len(sample_values) * 0.5:
            return 'L4', '内容特征：18 位数字（可能为身份证号）'
        
        # 检查是否为 11 位数字（可能是手机号）
        mobile_values = [v for v in sample_values if str(v).isdigit() and len(str(v)) == 11 and str(v).startswith('1')]
        if len(mobile_values) > len(sample_values) * 0.5:
            return 'L3', '内容特征：11 位手机号'
        
        return None
    
    def classify_column(self, table_name: str, column_name: str, data_type: str, 
                       sample_values: List[str]) -> ColumnClassification:
        """对单个字段进行分类"""
        
        # 默认级别
        level = 'L2'
        inferred_type = 'general'
        method = 'default'
        reason = '默认分类（内部级）'
        
        # 1. 关键词匹配
        keyword_result = self.classify_by_keyword(column_name)
        if keyword_result:
            level, reason = keyword_result
            inferred_type = 'sensitive_keyword'
            method = 'keyword'
        
        # 2. 数据模式匹配
        pattern_result = self.classify_by_pattern(sample_values)
        if pattern_result:
            level, inferred_type, reason = pattern_result
            method = 'pattern'
        
        # 3. 内容分析（仅当前面未匹配到时）
        if method == 'default':
            content_result = self.classify_by_content(sample_values)
            if content_result:
                level, reason = content_result
                inferred_type = 'content_analysis'
                method = 'content'
        
        # 获取保护建议
        suggestions = self.PROTECTION_SUGGESTIONS.get(level, [])
        
        # 计算置信度
        confidence = 0.9 if method in ['keyword', 'pattern'] else 0.7 if method == 'content' else 0.5
        
        return ColumnClassification(
            table_name=table_name,
            column_name=column_name,
            data_type=data_type,
            sensitivity_level=level,
            data_type_inferred=inferred_type,
            identification_method=method,
            confidence=confidence,
            reason=reason,
            protection_suggestions=suggestions
        )
    
    def scan_database(self) -> List[ColumnClassification]:
        """扫描整个数据库"""
        print("\n开始扫描数据库...")
        
        # 获取所有表
        tables_query = "SELECT name FROM sqlite_master WHERE type='table'"
        tables_df = pd.read_sql(tables_query, self.conn)
        tables = tables_df['name'].tolist()
        
        print(f"发现 {len(tables)} 个表\n")
        
        for table_name in tables:
            if table_name.startswith('sqlite_'):  # 跳过系统表
                continue
            
            print(f"扫描表：{table_name}")
            
            # 获取表结构
            schema_query = f"PRAGMA table_info({table_name})"
            schema_df = pd.read_sql(schema_query, self.conn)
            
            # 获取样本数据
            sample_query = f"SELECT * FROM {table_name} LIMIT 100"
            sample_df = pd.read_sql(sample_query, self.conn)
            
            for _, row in schema_df.iterrows():
                column_name = row['name']
                data_type = row['type']
                
                # 获取样本值
                if column_name in sample_df.columns:
                    sample_values = sample_df[column_name].dropna().head(50).astype(str).tolist()
                else:
                    sample_values = []
                
                # 分类
                classification = self.classify_column(
                    table_name, column_name, data_type, sample_values
                )
                self.classifications.append(classification)
        
        print(f"\n✅ 扫描完成，共分类 {len(self.classifications)} 个字段")
        return self.classifications
    
    def generate_report(self, output_path: str):
        """生成分类报告"""
        
        # 按级别统计
        level_stats = {}
        for c in self.classifications:
            level = c.sensitivity_level
            level_stats[level] = level_stats.get(level, 0) + 1
        
        # 按表统计
        table_stats = {}
        for c in self.classifications:
            table = c.table_name
            if table not in table_stats:
                table_stats[table] = {'L3': 0, 'L4': 0, 'L5': 0, 'total': 0}
            table_stats[table]['total'] += 1
            if c.sensitivity_level in ['L3', 'L4', 'L5']:
                table_stats[table][c.sensitivity_level] += 1
        
        report = f"""# 数据分级分类报告

**扫描时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**扫描工具**: classification_scanner.py v2.0
**依据标准**: 《数据安全法》《个人信息保护法》GB/T 35273-2020

---

## 分级统计

| 级别 | 名称 | 字段数 | 占比 |
|------|------|--------|------|
"""
        
        level_names = {
            'L1': '公开级',
            'L2': '内部级',
            'L3': '敏感级',
            'L4': '机密级',
            'L5': '绝密级'
        }
        
        total_fields = len(self.classifications)
        for level in ['L1', 'L2', 'L3', 'L4', 'L5']:
            count = level_stats.get(level, 0)
            percentage = count / total_fields * 100 if total_fields > 0 else 0
            name = level_names.get(level, '')
            report += f"| {level} | {name} | {count} | {percentage:.1f}% |\n"
        
        report += f"""
**敏感字段合计 (L3+)**: {level_stats.get('L3', 0) + level_stats.get('L4', 0) + level_stats.get('L5', 0)} 个 ({(level_stats.get('L3', 0) + level_stats.get('L4', 0) + level_stats.get('L5', 0)) / total_fields * 100 if total_fields > 0 else 0:.1f}%)

---

## 按表统计（敏感字段）

| 表名 | 总字段 | L3 敏感 | L4 机密 | L5 绝密 |
|------|--------|---------|---------|---------|
"""
        
        for table, stats in sorted(table_stats.items(), key=lambda x: x[1]['L4'] + x[1]['L3'], reverse=True):
            if stats['L3'] > 0 or stats['L4'] > 0 or stats['L5'] > 0:
                report += f"| {table} | {stats['total']} | {stats['L3']} | {stats['L4']} | {stats['L5']} |\n"
        
        report += f"""
---

## L3+ 敏感字段详情

"""
        
        sensitive_fields = [c for c in self.classifications if c.sensitivity_level in ['L3', 'L4', 'L5']]
        
        if sensitive_fields:
            report += "| 表名 | 字段名 | 级别 | 推断类型 | 识别方法 | 置信度 | 识别依据 |\n"
            report += "|------|--------|------|----------|----------|--------|----------|\n"
            
            for c in sorted(sensitive_fields, key=lambda x: x.sensitivity_level):
                report += f"| {c.table_name} | {c.column_name} | {c.sensitivity_level} | {c.data_type_inferred} | {c.identification_method} | {c.confidence:.0%} | {c.reason} |\n"
        else:
            report += "*未发现 L3+ 敏感字段*\n"
        
        report += f"""
---

## 保护建议

### L3 敏感级字段保护措施

"""
        
        l3_fields = [c for c in self.classifications if c.sensitivity_level == 'L3']
        if l3_fields:
            for suggestion in self.PROTECTION_SUGGESTIONS['L3']:
                report += f"- {suggestion}\n"
        else:
            report += "*无 L3 字段*\n"
        
        report += f"""
### L4 机密级字段保护措施

"""
        
        l4_fields = [c for c in self.classifications if c.sensitivity_level == 'L4']
        if l4_fields:
            for suggestion in self.PROTECTION_SUGGESTIONS['L4']:
                report += f"- {suggestion}\n"
        else:
            report += "*无 L4 字段*\n"
        
        report += f"""
---

## 合规建议

### 《个人信息保护法》合规要点

1. **告知同意**: 处理 L3+ 个人信息需明示目的并取得同意
2. **最小必要**: 仅收集实现目的所需最少信息
3. **访问控制**: 严格限制敏感信息访问权限
4. **加密存储**: L4 级信息应加密存储
5. **脱敏展示**: 对外展示时应脱敏处理
6. **审计追踪**: 记录敏感信息访问日志

### 《数据安全法》合规要点

1. **分类分级**: 建立数据分类分级制度（✅ 已执行）
2. **重要数据识别**: L4+ 数据纳入重要数据管理
3. **风险评估**: 定期开展数据安全风险评估
4. **出境管理**: L3+ 数据出境需通过安全评估

---

## 附录：完整字段清单

| 表名 | 字段名 | 类型 | 级别 | 推断类型 | 识别依据 |
|------|--------|------|------|----------|----------|
"""
        
        for c in self.classifications:
            report += f"| {c.table_name} | {c.column_name} | {c.data_type} | {c.sensitivity_level} | {c.data_type_inferred} | {c.reason} |\n"
        
        report += f"\n---\n*报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 报告已生成：{output_path}")
        return report


def main():
    parser = argparse.ArgumentParser(description='数据分级分类自动扫描器')
    parser.add_argument('--db', type=str, required=True, help='SQLite 数据库路径')
    parser.add_argument('--output', type=str, default='classification_report.md', help='输出报告路径')
    
    args = parser.parse_args()
    
    # 连接数据库
    conn = sqlite3.connect(args.db)
    
    # 创建分类器
    classifier = DataClassifier(conn)
    
    # 扫描数据库
    classifier.scan_database()
    
    # 生成报告
    classifier.generate_report(args.output)
    
    conn.close()


if __name__ == '__main__':
    main()
