#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据血缘分析工具
自动分析表级和字段级血缘关系
支持 ETL 作业解析、SQL 依赖分析

用法:
    python lineage_analyzer.py --db metadata.db --output lineage_report.md
"""

import argparse
import sqlite3
import pandas as pd
import re
from datetime import datetime
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class LineageNode:
    """血缘节点"""
    node_id: str
    node_type: str  # table, column, job, api
    name: str
    database: Optional[str] = None
    schema: Optional[str] = None
    description: Optional[str] = None
    owner: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class LineageEdge:
    """血缘边"""
    source_id: str
    target_id: str
    edge_type: str  # transform, load, derive, reference
    transformation: Optional[str] = None
    job_name: Optional[str] = None
    schedule: Optional[str] = None
    confidence: float = 1.0


class LineageAnalyzer:
    """血缘分析器"""
    
    def __init__(self, db_connection: sqlite3.Connection):
        self.conn = db_connection
        self.nodes: Dict[str, LineageNode] = {}
        self.edges: List[LineageEdge] = []
        self.table_columns: Dict[str, List[str]] = {}
    
    def extract_tables_from_sql(self, sql: str) -> Tuple[Set[str], Set[str]]:
        """从 SQL 中提取源表和目标表"""
        sql_upper = sql.upper()
        
        # 提取目标表（INSERT/CREATE/UPDATE 的表）
        target_tables = set()
        
        # INSERT INTO table_name
        insert_match = re.search(r'INSERT\s+INTO\s+(\w+)', sql_upper)
        if insert_match:
            target_tables.add(insert_match.group(1).lower())
        
        # CREATE TABLE table_name
        create_match = re.search(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)', sql_upper)
        if create_match:
            target_tables.add(create_match.group(1).lower())
        
        # UPDATE table_name
        update_match = re.search(r'UPDATE\s+(\w+)', sql_upper)
        if update_match:
            target_tables.add(update_match.group(1).lower())
        
        # 提取源表（FROM 和 JOIN 的表）
        source_tables = set()
        
        # FROM table_name
        from_matches = re.findall(r'FROM\s+(\w+)', sql_upper)
        for match in from_matches:
            if match not in ['SELECT', 'WHERE', 'GROUP', 'ORDER', 'HAVING']:
                source_tables.add(match.lower())
        
        # JOIN table_name
        join_matches = re.findall(r'JOIN\s+(\w+)', sql_upper)
        for match in join_matches:
            source_tables.add(match.lower())
        
        return source_tables, target_tables
    
    def extract_column_dependencies(self, sql: str) -> List[Tuple[str, str, str]]:
        """提取字段级依赖关系"""
        dependencies = []
        
        # 简单模式：SELECT col1, col2 INTO target_col FROM source
        # 这里做简化处理，实际场景需要更复杂的 SQL 解析
        
        # 提取 SELECT 字段
        select_match = re.search(r'SELECT\s+(.*?)\s+FROM', sql, re.IGNORECASE | re.DOTALL)
        if select_match:
            select_clause = select_match.group(1)
            
            # 提取 INSERT 目标字段
            insert_match = re.search(r'INSERT\s+INTO\s+\w+\s*\((.*?)\)', sql, re.IGNORECASE)
            if insert_match:
                target_cols = [c.strip() for c in insert_match.group(1).split(',')]
                
                # 简单假设：SELECT 字段按顺序对应 INSERT 字段
                select_cols = [c.strip().split('.')[-1].split(' AS ')[-1].strip() 
                              for c in select_clause.split(',')]
                
                for i, target_col in enumerate(target_cols):
                    if i < len(select_cols):
                        source_col = select_cols[i]
                        dependencies.append((source_col, target_col, 'direct'))
        
        return dependencies
    
    def load_metadata(self):
        """加载元数据"""
        print("加载元数据...")
        
        # 获取所有表
        tables_query = """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
        """
        tables_df = pd.read_sql(tables_query, self.conn)
        
        for _, row in tables_df.iterrows():
            table_name = row['name']
            
            # 创建表节点
            node_id = f"table:{table_name}"
            self.nodes[node_id] = LineageNode(
                node_id=node_id,
                node_type='table',
                name=table_name
            )
            
            # 获取表字段
            schema_query = f"PRAGMA table_info({table_name})"
            schema_df = pd.read_sql(schema_query, self.conn)
            
            columns = schema_df['name'].tolist()
            self.table_columns[table_name] = columns
            
            # 创建字段节点
            for col in columns:
                col_node_id = f"column:{table_name}.{col}"
                self.nodes[col_node_id] = LineageNode(
                    node_id=col_node_id,
                    node_type='column',
                    name=col,
                    metadata={'table': table_name}
                )
        
        print(f"发现 {len(tables_df)} 个表，{sum(len(cols) for cols in self.table_columns.values())} 个字段")
    
    def analyze_etl_jobs(self):
        """分析 ETL 作业血缘"""
        print("\n分析 ETL 作业血缘...")
        
        # 尝试从 meta_lineage 表加载（如果存在）
        try:
            lineage_query = "SELECT * FROM meta_lineage"
            lineage_df = pd.read_sql(lineage_query, self.conn)
            
            for _, row in lineage_df.iterrows():
                source_type = row.get('source_type', 'TABLE')
                source_id = row.get('source_id', '')
                target_type = row.get('target_type', 'TABLE')
                target_id = row.get('target_id', '')
                
                # 创建边
                edge = LineageEdge(
                    source_id=f"{source_type.lower()}:{source_id}",
                    target_id=f"{target_type.lower()}:{target_id}",
                    edge_type='transform',
                    transformation=row.get('transformation'),
                    job_name=row.get('job_name'),
                    schedule=row.get('schedule')
                )
                self.edges.append(edge)
            
            print(f"从元数据表加载 {len(lineage_df)} 条血缘关系")
        
        except Exception as e:
            print(f"元数据表不存在，跳过：{e}")
    
    def analyze_sql_logs(self):
        """分析 SQL 日志推断血缘"""
        print("\n分析 SQL 日志...")
        
        # 尝试从操作日志表加载（如果存在）
        try:
            logs_query = """
                SELECT sql_text, executed_at 
                FROM meta_change_log 
                WHERE entity_type = 'TABLE'
                LIMIT 100
            """
            logs_df = pd.read_sql(logs_query, self.conn)
            
            inferred_count = 0
            for _, row in logs_df.iterrows():
                sql = row.get('sql_text', '')
                if not sql:
                    continue
                
                source_tables, target_tables = self.extract_tables_from_sql(sql)
                
                # 创建血缘边
                for source in source_tables:
                    for target in target_tables:
                        source_id = f"table:{source}"
                        target_id = f"table:{target}"
                        
                        if source_id in self.nodes and target_id in self.nodes:
                            edge = LineageEdge(
                                source_id=source_id,
                                target_id=target_id,
                                edge_type='transform',
                                confidence=0.8  # 推断的置信度较低
                            )
                            self.edges.append(edge)
                            inferred_count += 1
            
            print(f"从 SQL 日志推断 {inferring_count} 条血缘关系")
        
        except Exception as e:
            print(f"SQL 日志表不存在，跳过：{e}")
    
    def build_lineage_graph(self):
        """构建血缘图"""
        self.load_metadata()
        self.analyze_etl_jobs()
        self.analyze_sql_logs()
        
        print(f"\n血缘图构建完成:")
        print(f"  节点数：{len(self.nodes)}")
        print(f"  边数：{len(self.edges)}")
    
    def get_upstream(self, node_id: str, depth: int = 3) -> List[LineageEdge]:
        """获取上游血缘"""
        upstream = []
        visited = set()
        queue = [(node_id, 0)]
        
        while queue:
            current_id, current_depth = queue.pop(0)
            
            if current_depth > depth or current_id in visited:
                continue
            
            visited.add(current_id)
            
            for edge in self.edges:
                if edge.target_id == current_id:
                    upstream.append(edge)
                    queue.append((edge.source_id, current_depth + 1))
        
        return upstream
    
    def get_downstream(self, node_id: str, depth: int = 3) -> List[LineageEdge]:
        """获取下游血缘"""
        downstream = []
        visited = set()
        queue = [(node_id, 0)]
        
        while queue:
            current_id, current_depth = queue.pop(0)
            
            if current_depth > depth or current_id in visited:
                continue
            
            visited.add(current_id)
            
            for edge in self.edges:
                if edge.source_id == current_id:
                    downstream.append(edge)
                    queue.append((edge.target_id, current_depth + 1))
        
        return downstream
    
    def generate_report(self, output_path: str):
        """生成血缘分析报告"""
        
        report = f"""# 数据血缘分析报告

**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**分析工具**: lineage_analyzer.py v2.0

---

## 血缘图概览

- **节点总数**: {len(self.nodes)}
  - 表节点：{sum(1 for n in self.nodes.values() if n.node_type == 'table')}
  - 字段节点：{sum(1 for n in self.nodes.values() if n.node_type == 'column')}
- **血缘关系数**: {len(self.edges)}
- **平均下游数**: {len(self.edges) / len(self.nodes) if self.nodes else 0:.2f}

---

## 核心数据表血缘

"""
        
        # 找出下游最多的表（核心表）
        table_downstream_count = defaultdict(int)
        for edge in self.edges:
            if edge.source_id.startswith('table:'):
                table_downstream_count[edge.source_id] += 1
        
        core_tables = sorted(table_downstream_count.items(), key=lambda x: x[1], reverse=True)[:10]
        
        if core_tables:
            report += "| 表名 | 下游数量 | 影响范围 |\n"
            report += "|------|----------|----------|\n"
            
            for table_id, count in core_tables:
                table_name = table_id.replace('table:', '')
                impact = '高' if count >= 5 else '中' if count >= 2 else '低'
                report += f"| {table_name} | {count} | {impact} |\n"
        else:
            report += "*未发现血缘关系*\n"
        
        report += f"""
---

## 血缘关系详情

"""
        
        if self.edges:
            report += "| 源节点 | 目标节点 | 类型 | 转换逻辑 | 作业名称 | 调度频率 |\n"
            report += "|--------|----------|------|----------|----------|----------|\n"
            
            for edge in self.edges[:50]:  # 只显示前 50 条
                source = edge.source_id.replace('table:', '').replace('column:', '')
                target = edge.target_id.replace('table:', '').replace('column:', '')
                report += f"| {source} | {target} | {edge.edge_type} | {edge.transformation or '-'} | {edge.job_name or '-'} | {edge.schedule or '-'} |\n"
        else:
            report += "*未发现血缘关系*\n"
        
        report += f"""
---

## 影响分析示例

### 场景：修改表结构

假设需要修改以下表结构，影响分析如下：

"""
        
        # 选择一个有下游的表作为示例
        if core_tables:
            example_table = core_tables[0][0].replace('table:', '')
            report += f"**修改表**: `{example_table}`\n\n"
            
            # 获取下游
            downstream = self.get_downstream(f"table:{example_table}")
            
            if downstream:
                report += f"**直接影响** ({len(downstream)} 个):\n\n"
                for edge in downstream[:10]:
                    target = edge.target_id.replace('table:', '').replace('column:', '')
                    report += f"- {target}\n"
                
                report += f"\n**建议**:\n"
                report += f"1. 通知下游系统负责人\n"
                report += f"2. 评估兼容性影响\n"
                report += f"3. 制定迁移方案\n"
                report += f"4. 安排变更窗口\n"
            else:
                report += f"*{example_table} 无下游依赖*\n"
        else:
            report += "*无示例数据*\n"
        
        report += f"""
---

## 数据溯源示例

### 场景：数据质量问题溯源

假设发现数据质量问题，需要溯源：

"""
        
        if core_tables:
            example_table = core_tables[-1][0].replace('table:', '')  # 选择一个下游表
            report += f"**问题表**: `{example_table}`\n\n"
            
            # 获取上游
            upstream = self.get_upstream(f"table:{example_table}")
            
            if upstream:
                report += f"**上游来源** ({len(upstream)} 个):\n\n"
                for edge in upstream[:10]:
                    source = edge.source_id.replace('table:', '').replace('column:', '')
                    report += f"- {source}\n"
                
                report += f"\n**溯源步骤**:\n"
                report += f"1. 检查上游数据质量\n"
                report += f"2. 检查 ETL 转换逻辑\n"
                report += f"3. 检查调度作业日志\n"
                report += f"4. 定位问题根因\n"
            else:
                report += f"*{example_table} 无上游依赖（可能是源表）*\n"
        else:
            report += "*无示例数据*\n"
        
        report += f"""
---

## 血缘完整性评估

| 评估项 | 状态 | 说明 |
|--------|------|------|
| 表级血缘覆盖率 | {'✅' if len(self.edges) > 0 else '❌'} | {len(self.edges)} 条关系 |
| 字段级血缘覆盖率 | {'✅' if any(e.source_id.startswith('column:') for e in self.edges) else '❌'} | 字段级依赖 |
| ETL 作业关联 | {'✅' if any(e.job_name for e in self.edges) else '❌'} | 作业绑定 |
| 调度信息完整 | {'✅' if any(e.schedule for e in self.edges) else '❌'} | 调度频率 |

---

## 改进建议

### 短期（1 周内）

1. **完善元数据录入**: 手动补充核心表血缘关系
2. **ETL 作业绑定**: 在调度系统中配置血缘信息
3. **SQL 解析增强**: 部署 SQL 解析器自动提取依赖

### 中期（1 月内）

1. **字段级血缘**: 实现字段级依赖自动分析
2. **实时血缘**: 与数据开发平台集成，实时更新
3. **影响分析工具**: 提供可视化影响分析界面

### 长期（季度）

1. **全链路血缘**: 覆盖从源系统到 BI 报表的全链路
2. **智能血缘**: 基于机器学习的血缘推断
3. **血缘质量评分**: 建立血缘完整性评估体系

---

## 附录：完整血缘关系清单

"""
        
        if self.edges:
            report += "| 序号 | 源节点 | 目标节点 | 类型 | 转换逻辑 | 作业名称 |\n"
            report += "|------|--------|----------|------|----------|----------|\n"
            
            for i, edge in enumerate(self.edges, 1):
                source = edge.source_id.replace('table:', '').replace('column:', '')
                target = edge.target_id.replace('table:', '').replace('column:', '')
                report += f"| {i} | {source} | {target} | {edge.edge_type} | {edge.transformation or '-'} | {edge.job_name or '-'} |\n"
        else:
            report += "*无血缘关系*\n"
        
        report += f"\n---\n*报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n✅ 报告已生成：{output_path}")
        return report


def main():
    parser = argparse.ArgumentParser(description='数据血缘分析工具')
    parser.add_argument('--db', type=str, required=True, help='SQLite 数据库路径')
    parser.add_argument('--output', type=str, default='lineage_report.md', help='输出报告路径')
    
    args = parser.parse_args()
    
    # 连接数据库
    conn = sqlite3.connect(args.db)
    
    # 创建分析器
    analyzer = LineageAnalyzer(conn)
    
    # 构建血缘图
    analyzer.build_lineage_graph()
    
    # 生成报告
    analyzer.generate_report(args.output)
    
    conn.close()


if __name__ == '__main__':
    main()
