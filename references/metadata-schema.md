# 元数据管理模型

## 一、元数据分类（3 类）

### 1. 技术元数据 (Technical Metadata)

**定义**：描述数据技术特征，供 IT 人员使用

**内容**：
- 数据库：表名、字段名、数据类型、长度、约束
- ETL：作业名称、调度时间、依赖关系、执行日志
- API：接口名称、URL、请求参数、响应格式
- 数据模型：ER 图、主外键关系、索引

**示例**：
```yaml
table: users
columns:
  - name: id
    type: BIGINT
    nullable: false
    primary_key: true
    comment: 用户 ID
  - name: username
    type: VARCHAR(50)
    nullable: false
    unique: true
    comment: 用户名
  - name: email
    type: VARCHAR(100)
    nullable: true
    comment: 邮箱
indexes:
  - name: idx_email
    columns: [email]
    type: BTREE
```

---

### 2. 业务元数据 (Business Metadata)

**定义**：描述数据业务含义，供业务人员使用

**内容**：
- 业务定义：术语解释、计算口径
- 业务规则：验证规则、处理逻辑
- 数据所有者：业务负责人、数据管家
- 数据质量：质量指标、SLA 要求
- 数据血缘：数据来源、下游使用

**示例**：
```yaml
term: GMV (成交总额)
definition: 用户下单支付的总金额，包含已付款和未付款订单
formula: SUM(order_amount) WHERE order_status IN ('PAID', 'PENDING')
owner: 营销中心 - 张三
sla: T+1 上午 8 点前更新
quality_rules:
  - 完整性：订单金额非空率≥99.9%
  - 准确性：与财务系统差异≤0.1%
```

---

### 3. 操作元数据 (Operational Metadata)

**定义**：描述数据处理过程，供运维人员使用

**内容**：
- 执行日志：开始时间、结束时间、状态、记录数
- 性能指标：处理时长、吞吐量、资源消耗
- 数据谱系：数据版本、变更历史
- 访问日志：谁、何时、访问了什么

**示例**：
```yaml
job: etl_daily_orders
execution:
  run_id: 20260327001
  start_time: 2026-03-27 02:00:00
  end_time: 2026-03-27 02:35:22
  status: SUCCESS
  records_read: 1500000
  records_written: 1498500
  records_failed: 1500
performance:
  throughput: 714 records/sec
  cpu_usage: 45%
  memory_usage: 2.1GB
```

---

## 二、元数据模型设计

### 核心实体关系图

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Database  │────▶│    Table    │────▶│   Column    │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                   │
                           ▼                   ▼
                    ┌─────────────┐     ┌─────────────┐
                    │  Business   │     │   Quality   │
                    │    Term     │     │    Rule     │
                    └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Data      │
                    │   Steward   │
                    └─────────────┘
```

### 数据库表设计

```sql
-- 数据库元数据
CREATE TABLE meta_database (
    id BIGINT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50), -- MySQL, PostgreSQL, Oracle, etc.
    host VARCHAR(200),
    port INT,
    environment VARCHAR(50), -- PROD, TEST, DEV
    owner VARCHAR(100),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 表元数据
CREATE TABLE meta_table (
    id BIGINT PRIMARY KEY,
    database_id BIGINT,
    name VARCHAR(200) NOT NULL,
    schema_name VARCHAR(100),
    table_type VARCHAR(50), -- TABLE, VIEW, MATERIALIZED_VIEW
    description TEXT,
    row_count BIGINT,
    data_size_bytes BIGINT,
    partition_info TEXT,
    lifecycle_days INT, -- 数据保留天数
    sensitivity_level VARCHAR(10), -- L1-L5
    owner VARCHAR(100), -- 业务负责人
    steward VARCHAR(100), -- 数据管家
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    FOREIGN KEY (database_id) REFERENCES meta_database(id)
);

-- 字段元数据
CREATE TABLE meta_column (
    id BIGINT PRIMARY KEY,
    table_id BIGINT,
    name VARCHAR(200) NOT NULL,
    data_type VARCHAR(100),
    data_length INT,
    nullable BOOLEAN,
    primary_key BOOLEAN,
    foreign_key BOOLEAN,
    default_value VARCHAR(500),
    description TEXT,
    business_term_id BIGINT, -- 关联业务术语
    sensitivity_level VARCHAR(10),
    encryption_method VARCHAR(50), -- 加密方式
    mask_rule VARCHAR(200), -- 脱敏规则
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    FOREIGN KEY (table_id) REFERENCES meta_table(id)
);

-- 业务术语
CREATE TABLE meta_business_term (
    id BIGINT PRIMARY KEY,
    term_name VARCHAR(200) NOT NULL,
    definition TEXT,
    formula TEXT, -- 计算口径
    domain VARCHAR(100), -- 业务域
    owner VARCHAR(100),
    status VARCHAR(20), -- DRAFT, APPROVED, DEPRECATED
    version VARCHAR(20),
    approved_date DATE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 数据血缘
CREATE TABLE meta_lineage (
    id BIGINT PRIMARY KEY,
    source_type VARCHAR(50), -- TABLE, COLUMN, API, FILE
    source_id BIGINT,
    target_type VARCHAR(50),
    target_id BIGINT,
    transformation TEXT, -- 转换逻辑
    job_name VARCHAR(200), -- ETL 作业名
    schedule VARCHAR(100), -- 调度频率
    created_at TIMESTAMP,
    FOREIGN KEY (source_id) REFERENCES meta_table(id),
    FOREIGN KEY (target_id) REFERENCES meta_table(id)
);

-- 数据质量规则
CREATE TABLE meta_quality_rule (
    id BIGINT PRIMARY KEY,
    rule_code VARCHAR(50) NOT NULL, -- RULE-001
    rule_name VARCHAR(200),
    rule_type VARCHAR(50), -- completeness, accuracy, consistency
    table_id BIGINT,
    column_id BIGINT,
    rule_expression TEXT, -- SQL 或 Python 表达式
    threshold DECIMAL(5,2), -- 阈值
    severity VARCHAR(20), -- P0, P1, P2, P3
    status VARCHAR(20), -- ACTIVE, INACTIVE
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 元数据变更日志
CREATE TABLE meta_change_log (
    id BIGINT PRIMARY KEY,
    entity_type VARCHAR(50), -- TABLE, COLUMN, TERM
    entity_id BIGINT,
    change_type VARCHAR(20), -- CREATE, UPDATE, DELETE
    old_value TEXT,
    new_value TEXT,
    changed_by VARCHAR(100),
    changed_at TIMESTAMP
);
```

---

## 三、元数据采集方案

### 采集方式

| 方式 | 适用场景 | 工具 |
|------|----------|------|
| 数据库直连 | 结构化数据元数据 | JDBC, SQLAlchemy |
| API 调用 | 云平台、SaaS 系统 | REST API, GraphQL |
| 日志解析 | ETL、调度系统 | Logstash, Filebeat |
| 代码扫描 | SQL 脚本、存储过程 | ANTLR, sqlparse |
| 手动录入 | 业务术语、制度文档 | Web 表单 |

### 采集频率

| 元数据类型 | 采集频率 | 说明 |
|------------|----------|------|
| 技术元数据 | 每日/实时 | 表结构变化较少 |
| 业务元数据 | 按需 | 人工维护为主 |
| 操作元数据 | 实时 | 每次执行都记录 |

---

## 四、数据血缘分析

### 血缘层级

```
L1: 系统级血缘 - 系统 A → 系统 B → 系统 C
L2: 表级血缘 - 表 A → 表 B → 表 C
L3: 字段级血缘 - 字段 A → 字段 B → 字段 C
L4: 转换逻辑 - 包含计算逻辑、过滤条件
```

### 血缘图谱示例

```
订单系统 (MySQL)
    │
    ▼
ods_orders (ODS 层)
    │
    ▼
dwd_orders (DWD 层) ──▶ dwd_users ──▶ dws_user_daily
    │                                      │
    ▼                                      ▼
ads_order_stats (ADS 层)            ads_user_behavior
    │
    ▼
BI 报表 (Tableau)
```

### 影响分析

**场景**：修改 `ods_orders` 表的 `amount` 字段

**影响范围**：
1. 下游表：dwd_orders → ads_order_stats
2. ETL 作业：etl_ods_to_dwd, etl_dwd_to_ads
3. BI 报表：订单统计日报、GMV 看板
4. API 服务：订单查询接口

---

## 五、元数据应用场景

### 1. 数据资产目录

**功能**：
-  searchable 数据资产清单
- 按业务域、系统、主题分类
- 数据热度排行
- 数据地图可视化

**示例查询**：
- "查找所有包含客户手机号的数据表"
- "查看 GMV 指标的计算口径"
- "谁负责订单数据的质量"

### 2. 变更影响分析

**场景**：
- 表结构变更前评估影响
- 系统下线前识别依赖
- ETL 作业故障快速定位

### 3. 数据血缘追溯

**场景**：
- 数据质量问题溯源
- 监管报送数据溯源
- 指标异常根因分析

### 4. 合规审计

**场景**：
- 敏感数据分布盘点
- 数据访问权限审计
- 数据出境合规检查

---

## 六、元数据管理工具选型

### 开源工具

| 工具 | 特点 | 适用场景 |
|------|------|----------|
| Apache Atlas | Hadoop 生态、血缘强大 | 大数据平台 |
| DataHub | LinkedIn 开源、实时元数据 | 现代数据栈 |
| Amundsen | Lyft 开源、搜索友好 | 数据发现 |
| OpenMetadata | 一体化、协作功能 | 中小团队 |

### 商业工具

| 工具 | 厂商 | 特点 |
|------|------|------|
| Collibra | Collibra | 治理全面、企业级 |
| Alation | Alation | 数据目录、协作 |
| Informatica Axon | Informatica | 企业治理套件 |
| Azure Purview | Microsoft | 云原生、自动发现 |

---

## 七、元数据管理 SOP

### 日常运营流程

```
1. 新系统上线
   └─▶ 元数据注册（表结构、负责人、SLA）
   └─▶ 质量规则配置
   └─▶ 血缘关系录入

2. 日常变更
   └─▶ 变更申请（描述影响）
   └─▶ 影响分析（自动 + 人工）
   └─▶ 变更执行
   └─▶ 元数据更新

3. 问题处理
   └─▶ 问题报告
   └─▶ 血缘追溯（定位根因）
   └─▶ 问题整改
   └─▶ 经验沉淀（更新元数据）
```

### 质量检查

- [ ] 元数据完整性（必填字段≥95%）
- [ ] 元数据准确性（与实际一致≥99%）
- [ ] 血缘覆盖率（核心链路 100%）
- [ ] 更新及时性（变更后 24 小时内）

---

## 八、元数据 API 设计

### RESTful API

```yaml
# 查询表元数据
GET /api/v1/tables/{table_id}
Response:
  {
    "id": 1001,
    "name": "users",
    "database": "prod_mysql",
    "columns": [...],
    "lineage": {...},
    "quality_score": 0.95
  }

# 搜索元数据
GET /api/v1/search?q=用户&type=table
Response:
  {
    "total": 50,
    "results": [...]
  }

# 获取血缘
GET /api/v1/lineage?table_id=1001&direction=downstream
Response:
  {
    "upstream": [...],
    "downstream": [...]
  }

# 注册元数据
POST /api/v1/tables
Body:
  {
    "name": "new_table",
    "columns": [...],
    "owner": "zhangsan"
  }
```

---

*版本：v2.0 | 更新：2026-03-27*  
*参考：DAMA-DMBOK 2.0, DCAM, DataHub 架构*
