# 数据安全分级分类指南

## 一、分级分类标准依据

- 《数据安全法》(2021)
- 《个人信息保护法》(2021)
- GB/T 35273-2020《信息安全技术 个人信息安全规范》
- GB/T 37988-2019《信息安全技术 数据安全能力成熟度模型》
- JR/T 0197-2020《金融数据安全 数据安全分级指南》

---

## 二、数据分级模型（5 级）

### L1 - 公开级 (Public)

**定义**：可对外公开的数据，泄露不会造成损害

**特征**：
- 企业官网公开信息
- 产品手册、宣传材料
- 公开年报、新闻稿

**保护措施**：
- 无需特殊保护
- 确保内容准确性

**示例**：
- 公司介绍
- 产品公开价格
- 联系方式（公开）

---

### L2 - 内部级 (Internal)

**定义**：仅限内部员工访问，泄露可能造成轻微影响

**特征**：
- 内部管理制度
- 一般业务数据
- 非敏感运营数据

**保护措施**：
- 员工访问控制
- 内部网络传输
- 基础日志审计

**示例**：
- 内部通讯录
- 会议纪要
- 一般报表

---

### L3 - 敏感级 (Sensitive)

**定义**：仅限授权人员访问，泄露可能造成中等损害

**特征**：
- 客户基本信息
- 业务交易数据
- 财务数据

**保护措施**：
- 严格访问控制（RBAC）
- 传输加密（TLS）
- 存储加密
- 操作审计
- 脱敏展示

**示例**：
- 客户姓名 + 手机
- 订单信息
- 合同金额
- 员工薪资

---

### L4 - 机密级 (Confidential)

**定义**：仅限核心人员访问，泄露可能造成严重损害

**特征**：
- 个人敏感信息
- 核心商业机密
- 关键基础设施数据

**保护措施**：
- 最小权限原则
- 端到端加密
- 数据脱敏/匿名化
- 完整审计追踪
- DLP 防泄漏
- 水印溯源

**示例**：
- 身份证号
- 银行卡号
- 生物识别信息
- 核心算法
- 战略规划

---

### L5 - 绝密级 (Top Secret)

**定义**：仅限极少数人员访问，泄露可能造成灾难性损害

**特征**：
- 国家秘密相关
- 核心安全凭证
- 关键系统根密钥

**保护措施**：
- 物理隔离
- 多人控制（双人原则）
- 硬件加密模块
- 完整生命周期管控
- 定期安全审计

**示例**：
- 系统根密码
- 加密主密钥
- 国家安全相关数据

---

## 三、个人信息分类

### 一般个人信息

| 类别 | 字段示例 | 级别 |
|------|----------|------|
| 基本信息 | 姓名、性别、出生日期 | L3 |
| 联系方式 | 手机号、邮箱、地址 | L3 |
| 账户信息 | 用户名、注册时间 | L3 |
| 设备信息 | IP 地址、设备型号 | L3 |

### 个人敏感信息

| 类别 | 字段示例 | 级别 | 法规要求 |
|------|----------|------|----------|
| 身份信息 | 身份证号、护照号 | L4 | 单独同意 |
| 生物识别 | 人脸、指纹、声纹 | L4 | 单独同意 + 必要性 |
| 金融账户 | 银行卡号、支付账号 | L4 | 加密存储 |
| 行踪轨迹 | GPS 定位、住宿记录 | L4 | 单独同意 |
| 健康医疗 | 病历、体检报告 | L4 | 单独同意 |
| 宗教信仰 | 宗教信仰、工会成员 | L4 | 单独同意 |
| 性取向 | 性取向、婚姻状况 | L4 | 单独同意 |
| 未成年人 | 14 岁以下儿童信息 | L4 | 监护人同意 |

---

## 四、企业数据分类

### 财务数据

| 数据项 | 级别 | 说明 |
|--------|------|------|
| 公开财报 | L1 | 已披露 |
| 内部管理报表 | L2 | 预算、成本分析 |
| 详细财务数据 | L3 | 收入、利润明细 |
| 税务数据 | L4 | 纳税申报、发票 |
| 并购重组信息 | L5 | 未公开重大信息 |

### 客户数据

| 数据项 | 级别 | 说明 |
|--------|------|------|
| 客户名称 | L2 | 企业名称 |
| 联系人信息 | L3 | 姓名 + 电话 |
| 交易记录 | L3 | 订单、合同 |
| 信用评估 | L4 | 征信、风控模型 |
| VIP 客户清单 | L4 | 高价值客户 |

### 研发数据

| 数据项 | 级别 | 说明 |
|--------|------|------|
| 产品文档 | L2 | 用户手册 |
| 设计文档 | L3 | 技术方案 |
| 源代码 | L4 | 核心代码 |
| 算法模型 | L4 | AI 模型、专利 |
| 未发布产品 | L5 | 战略产品 |

---

## 五、分级保护技术措施

### 访问控制

| 级别 | 认证要求 | 授权要求 | 审计要求 |
|------|----------|----------|----------|
| L1 | 无 | 公开 | 无 |
| L2 | 员工账号 | 角色授权 | 基础日志 |
| L3 | 双因素 | 细粒度 RBAC | 完整审计 |
| L4 | 多因素 + 生物 | 最小权限 | 实时告警 |
| L5 | 硬件令牌 + 生物 | 多人控制 | 全程录像 |

### 加密要求

| 级别 | 传输加密 | 存储加密 | 密钥管理 |
|------|----------|----------|----------|
| L1 | 可选 | 不要求 | - |
| L2 | TLS 1.2+ | 可选 | - |
| L3 | TLS 1.3 | AES-256 | 定期轮换 |
| L4 | 端到端加密 | 字段级加密 | HSM 管理 |
| L5 | 量子安全 | 多重加密 | 物理隔离 |

### 脱敏规则

| 数据类型 | 脱敏方法 | 示例 |
|----------|----------|------|
| 身份证号 | 保留前 3 后 4 | 110***********1234 |
| 手机号 | 保留前 3 后 4 | 138****5678 |
| 邮箱 | 保留前缀 + 域名 | test****@example.com |
| 银行卡 | 保留前 4 后 4 | 6222****1234 |
| 姓名 | 保留姓氏 | 张* |
| 地址 | 保留到区 | 北京市朝阳区*** |

---

## 六、数据分类扫描规则

### 自动识别规则库

```python
# 身份证号识别
ID_CARD_PATTERN = r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'

# 手机号识别
MOBILE_PATTERN = r'^1[3-9]\d{9}$'

# 银行卡号识别（Luhn 算法）
BANK_CARD_PATTERN = r'^[3-6]\d{12,18}$'

# 邮箱识别
EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

# 统一社会信用代码
USCC_PATTERN = r'^[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}$'
```

### 字段名关键词匹配

| 关键词 | 推断类型 | 建议级别 |
|--------|----------|----------|
| id_card, identity, 身份证 | 身份证号 | L4 |
| mobile, phone, 手机 | 手机号 | L3 |
| bank_card, account_no | 银行卡 | L4 |
| email, 邮箱 | 邮箱 | L3 |
| salary, income, 薪资 | 薪资 | L4 |
| password, pwd, 密码 | 密码 | L5 |
| address, 地址 | 地址 | L3 |
| birth, birthday, 生日 | 出生日期 | L3 |

---

## 七、合规检查清单

### 《个人信息保护法》合规要点

- [ ] 个人信息处理有合法依据
- [ ] 明示处理目的、方式、范围
- [ ] 取得个人同意（敏感信息需单独同意）
- [ ] 提供查阅、复制、更正、删除渠道
- [ ] 建立个人信息保护负责人制度
- [ ] 定期进行合规审计
- [ ] 制定个人信息安全事件应急预案
- [ ] 跨境传输通过安全评估

### 《数据安全法》合规要点

- [ ] 建立数据分类分级制度
- [ ] 重要数据识别和目录管理
- [ ] 数据安全风险监测和处置
- [ ] 数据安全事件报告和应急预案
- [ ] 定期开展数据安全风险评估
- [ ] 重要数据出境安全评估

---

## 八、分级分类实施工具

### Python 自动分类扫描器

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分级分类自动扫描器
基于字段名、数据模式、内容分析进行智能分类
"""

import re
import pandas as pd
from typing import Dict, List, Tuple

class DataClassifier:
    """数据分级分类器"""
    
    # 敏感字段关键词
    SENSITIVE_KEYWORDS = {
        'L4': ['身份证', 'id_card', 'identity', '银行卡', 'bank_card', 
               '密码', 'password', '薪资', 'salary', '生物识别', 'biometric'],
        'L3': ['手机', 'mobile', 'phone', '邮箱', 'email', '地址', 'address',
               '姓名', 'name', '生日', 'birth', '订单', 'order']
    }
    
    # 数据模式识别
    PATTERNS = {
        'id_card': (r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$', 'L4'),
        'mobile': (r'^1[3-9]\d{9}$', 'L3'),
        'email': (r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', 'L3'),
        'bank_card': (r'^[3-6]\d{12,18}$', 'L4'),
        'uscc': (r'^[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}$', 'L4'),
    }
    
    def classify_column(self, column_name: str, sample_values: List[str]) -> Dict:
        """对列进行分类"""
        result = {
            'column': column_name,
            'level': 'L2',  # 默认内部级
            'type': 'general',
            'reason': '默认分类'
        }
        
        # 1. 关键词匹配
        for level, keywords in self.SENSITIVE_KEYWORDS.items():
            for kw in keywords:
                if kw.lower() in column_name.lower():
                    result['level'] = level
                    result['type'] = 'sensitive'
                    result['reason'] = f'关键词匹配：{kw}'
                    return result
        
        # 2. 数据模式匹配
        for pattern_name, (pattern, level) in self.PATTERNS.items():
            regex = re.compile(pattern)
            match_count = sum(1 for v in sample_values if regex.match(str(v)))
            if match_count > len(sample_values) * 0.8:  # 80% 匹配
                result['level'] = level
                result['type'] = pattern_name
                result['reason'] = f'模式匹配：{pattern_name}'
                return result
        
        return result
    
    def scan_table(self, df: pd.DataFrame) -> List[Dict]:
        """扫描整个表"""
        results = []
        for col in df.columns:
            sample = df[col].dropna().head(100).astype(str).tolist()
            result = self.classify_column(col, sample)
            result['sample_count'] = len(sample)
            results.append(result)
        return results
    
    def generate_report(self, results: List[Dict]) -> str:
        """生成分类报告"""
        report = "# 数据分级分类报告\n\n"
        
        # 按级别统计
        level_stats = {}
        for r in results:
            level = r['level']
            level_stats[level] = level_stats.get(level, 0) + 1
        
        report += "## 分级统计\n\n"
        for level in ['L1', 'L2', 'L3', 'L4', 'L5']:
            count = level_stats.get(level, 0)
            report += f"- **{level}**: {count} 个字段\n"
        
        report += "\n## L3+ 敏感字段详情\n\n"
        report += "| 字段名 | 级别 | 类型 | 识别依据 |\n"
        report += "|--------|------|------|----------|\n"
        
        for r in results:
            if r['level'] in ['L3', 'L4', 'L5']:
                report += f"| {r['column']} | {r['level']} | {r['type']} | {r['reason']} |\n"
        
        return report


# 使用示例
if __name__ == '__main__':
    classifier = DataClassifier()
    
    # 模拟数据
    df = pd.DataFrame({
        'user_id': [1, 2, 3],
        'user_name': ['张三', '李四', '王五'],
        'id_card': ['110101199001011234', '110101199001011235', '110101199001011236'],
        'mobile': ['13800138000', '13800138001', '13800138002'],
        'email': ['test@example.com', 'test2@example.com', 'test3@example.com'],
        'order_amount': [100.0, 200.0, 300.0]
    })
    
    results = classifier.scan_table(df)
    print(classifier.generate_report(results))
```

---

## 九、数据出境安全评估

### 需要申报的情形

- 处理 100 万人以上个人信息
- 累计向境外提供 10 万人个人信息
- 累计向境外提供 1 万人敏感个人信息
- 重要数据出境

### 评估材料清单

1. 申报书
2. 数据出境风险自评估报告
3. 法律文件（合同等）
4. 其他相关材料

---

*版本：v2.0 | 更新：2026-03-27*  
*依据法规：《数据安全法》《个人信息保护法》GB/T 35273-2020*
