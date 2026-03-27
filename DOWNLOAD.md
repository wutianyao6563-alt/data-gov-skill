# 📥 data-gov 技能包下载说明

## 下载信息

| 项目 | 内容 |
|------|------|
| **文件名** | data-gov-v2.0.0.zip |
| **文件大小** | 67 KB |
| **文件数** | 18 个 |
| **版本** | v2.0.0 |
| **发布日期** | 2026-03-27 |
| **SHA256** | `E488268DA232807800A7C51C30FCA046F05C76709F1DD485F22454B4606C2680` |

## 文件位置

```
C:\Users\Administrator\.openclaw\workspace\workspace-data-gov\data-gov-v2.0.0.zip
```

## 下载方式

### 方式一：本地复制

```bash
# Windows PowerShell
Copy-Item "C:\Users\Administrator\.openclaw\workspace\workspace-data-gov\data-gov-v2.0.0.zip" "D:\Downloads\"

# 或直接在文件资源管理器中复制
```

### 方式二：OpenClaw 技能安装

```bash
openclaw skills install ./workspace-data-gov/data-gov-v2.0.0.zip
```

### 方式三：Web 下载（需部署）

将 zip 文件上传至 Web 服务器后，提供下载链接：

```
https://your-domain.com/skills/data-gov-v2.0.0.zip
```

## 安装包内容

| 目录 | 文件数 | 说明 |
|------|--------|------|
| 根目录 | 4 | SKILL.md, README.md, manifest.json, DOWNLOAD.md |
| frameworks/ | 1 | DAMA 知识体系 |
| references/ | 5 | 规则库、标准、合规模板 |
| scripts/ | 3 | Python 自动化脚本 |
| templates/ | 3 | 实用模板 |
| examples/ | 3 | 行业案例 |
| **合计** | **19** | **完整技能包** |

## 安装步骤

### 1. 解压

```bash
# Windows
Expand-Archive -Path data-gov-v2.0.0.zip -DestinationPath data-gov/

# Linux/Mac
unzip data-gov-v2.0.0.zip -d data-gov/
```

### 2. 验证

```bash
# 检查文件完整性
ls -la data-gov/
# 应包含：SKILL.md, README.md, manifest.json, frameworks/, references/, scripts/, templates/, examples/
```

### 3. 使用

**OpenClaw 中加载**：
```bash
openclaw skills load ./data-gov/
```

**直接使用**：
```bash
cat data-gov/SKILL.md
```

## 环境要求

### Python 脚本运行环境

```bash
# Python 版本
Python >= 3.8

# 安装依赖
pip install pandas
```

### OpenClaw 版本

- OpenClaw >= 1.0.0

## 验证哈希（可选）

下载后验证文件完整性：

```bash
# Windows PowerShell
Get-FileHash data-gov-v2.0.0.zip -Algorithm SHA256

# Linux/Mac
sha256sum data-gov-v2.0.0.zip
```

与官方发布的 SHA256 对比，确保文件完整。

## 更新说明

查看当前版本：
```bash
cat data-gov/manifest.json | grep version
```

最新版本下载：
- ClawHub: https://clawhub.com/skills/data-gov
- GitHub: https://github.com/opc-ai/skills/tree/main/data-gov

## 技术支持

| 渠道 | 联系方式 |
|------|----------|
| 邮箱 | data-gov@opc.ai |
| 微信 | opc-data-gov |
| 文档 | data-gov/README.md |

## 常见问题

### Q: 解压失败？
A: 确保使用最新版本的解压工具，或重新下载文件。

### Q: 脚本运行报错？
A: 检查 Python 版本（>=3.8）和依赖库（pandas）。

### Q: 如何更新？
A: 删除旧版本，重新下载最新版解压覆盖。

---

*下载说明版本：V1.0*  
*更新日期：2026-03-27*
