# 📦 data-gov GitHub 发布指南

## 快速发布（5 分钟）

### 步骤 1：创建 GitHub 仓库

1. 访问 https://github.com/new
2. **仓库名称**：`data-gov-skill`
3. **描述**：企业级数据治理专家技能包 - 基于 DAMA-DMBOK 2.0
4. **可见性**：Public（公开）
5. **初始化**：❌ 不要勾选 "Add a README file"
6. 点击 **Create repository**

---

### 步骤 2：推送代码

```bash
# 进入技能包目录
cd C:\Users\Administrator\.openclaw\workspace\workspace-data-gov

# 初始化 git 仓库
git init

# 添加所有文件
git add .

# 首次提交
git commit -m "feat: data-gov v2.0.0 - 数据治理专家技能包

- 基于 DAMA-DMBOK 2.0 完整重构
- 新增 200+ 数据质量规则库
- 新增 3 个自动化 Python 脚本（质量检测/分类扫描/血缘分析）
- 新增 3 个行业案例（金融/医疗/零售）
- 新增 3 个实用模板（字典/报告/制度）
- 完善合规检查清单（数据安全法/个保法）"

# 添加远程仓库（替换为你的 GitHub 用户名）
git remote add origin https://github.com/YOUR_USERNAME/data-gov-skill.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

---

### 步骤 3：创建 Release

1. 访问仓库页面：`https://github.com/YOUR_USERNAME/data-gov-skill`
2. 点击 **Releases** → **Create a new release**
3. **Tag version**：`v2.0.0`
4. **Release title**：data-gov v2.0.0 - 数据治理专家
5. **描述**：
   ```markdown
   ## 更新内容

   - ✅ 基于 DAMA-DMBOK 2.0 完整重构
   - ✅ 新增 200+ 数据质量规则库
   - ✅ 新增 3 个自动化 Python 脚本
   - ✅ 新增 3 个行业案例（金融/医疗/零售）
   - ✅ 新增 3 个实用模板

   ## 安装方式

   ```bash
   # 下载 zip 包
   wget https://github.com/YOUR_USERNAME/data-gov-skill/archive/refs/tags/v2.0.0.zip

   # 解压
   unzip v2.0.0.zip -d data-gov/

   # OpenClaw 加载
   openclaw skills load ./data-gov/
   ```

   ## 文档

   详见 [README.md](README.md)
   ```
6. 上传附件：`data-gov-v2.0.0.zip`（可选）
7. 点击 **Publish release**

---

## 后续维护

### 发布新版本

```bash
# 更新 manifest.json 版本号
# 编辑 CHANGELOG.md

git add .
git commit -m "release: v2.1.0 - 新增 XX 功能"
git tag v2.1.0
git push origin main --tags
```

### 更新 Release

1. GitHub Releases 页面编辑对应版本
2. 更新描述和附件
3. 保存发布

---

## 下载链接

发布后，用户可通过以下方式下载：

### 方式 1：GitHub Releases
```
https://github.com/YOUR_USERNAME/data-gov-skill/releases/latest
```

### 方式 2：直接下载 zip
```
https://github.com/YOUR_USERNAME/data-gov-skill/archive/refs/tags/v2.0.0.zip
```

### 方式 3：Git 克隆
```bash
git clone https://github.com/YOUR_USERNAME/data-gov-skill.git
```

---

## 添加到 ClawHub（14 天后）

当 GitHub 账号满 14 天后：

```bash
clawhub publish ./workspace-data-gov \
  --slug data-gov \
  --name "data-gov 数据治理专家" \
  --version 2.0.0
```

ClawHub 会自动关联 GitHub 仓库。

---

## 推广建议

1. **OPC 官网** - 添加下载链接
2. **技术博客** - 发布使用教程
3. **社交媒体** - 分享发布消息
4. **行业社群** - 推广技能包

---

*文档版本：V1.0*  
*更新日期：2026-03-27*
