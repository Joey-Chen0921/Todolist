# MyTodo - 个人任务管理系统

一个简洁、美观、功能完整的个人待办事项管理系统。支持任务管理、附件预览、多维度筛选排序、统计分析等功能，应用名称可自定义。

## 功能特性

### 任务管理
- ✅ 任务增删改查
- 🎯 优先级管理（高/中/低）
- 📅 截止日期设置
- ☑️ 任务状态切换（进行中/已完成）
- 📝 任务描述编辑

### 分类与组织
- 🏷️ 标签分类（支持自定义标签）
- 🔍 全文搜索（标题和描述）
- 🔎 多维度筛选（状态、优先级、标签）
- 📊 多维度排序（创建时间、截止日期、优先级）
- 📈 任务统计面板

### 附件管理
- 📎 多文件上传（支持批量选择和追加）
- 👁️ 附件在线预览（图片、PDF、文本文件）
- ⬇️ 附件下载
- 🗑️ 附件删除

### 个性化
- ⚙️ 自定义应用名称
- 💾 设置持久化存储

---

## 运行环境

### 系统要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| 操作系统 | Ubuntu 20.04+ / Debian 10+ / CentOS 8+ / macOS 10.15+ / Windows 10+ | Ubuntu 22.04+ / macOS 12+ |
| CPU | 1 核 | 2 核+ |
| 内存 | 512 MB | 1 GB+ |
| 磁盘 | 100 MB | 500 MB+ |
| Python | 3.8+ | 3.11+ |
| 网络 | 本地 localhost 访问 | 局域网访问 |

### 支持的系统

- ✅ **Linux**: Ubuntu 20.04+ / Debian 10+ / CentOS 8+ / Fedora 34+
- ✅ **macOS**: 10.15 (Catalina) 及以上
- ✅ **Windows**: Windows 10/11

### 依赖组件

| 组件 | 用途 | 是否必须 |
|------|------|----------|
| Python 3.8+ | 运行时环境 | ✅ 必须 |
| pip | Python 包管理 | ✅ 必须 |
| python3-venv | 虚拟环境支持 | 推荐 |
| git | 版本控制/克隆项目 | 推荐 |

---

## 运行步骤

### 方式一：一键启动（推荐）

适合快速体验，脚本会自动完成环境检查、依赖安装、目录创建等所有步骤。

#### Linux / macOS

```bash
# 1. 克隆项目（如果没有）
git clone <repository-url>
cd todolist

# 2. 赋予执行权限
chmod +x start.sh

# 3. 一键启动（前台模式）
./start.sh

# 或使用虚拟环境 + 后台模式
./start.sh -d -v
```

#### Windows

```cmd
# 1. 克隆项目（如果没有）
git clone <repository-url>
cd todolist

# 2. 一键启动
start.bat
```

### 方式二：手动启动

适合需要精细控制每一步的场景。

#### 第 1 步：检查 Python 环境

```bash
# 检查 Python 版本（需要 3.8+）
python3 --version

# 检查 pip
pip3 --version
```

如果未安装 Python：

```bash
# Ubuntu/Debian
sudo apt update && sudo apt install -y python3 python3-pip python3-venv

# CentOS/RHEL
sudo yum install -y python3 python3-pip

# macOS (使用 Homebrew)
brew install python3

# Windows
# 从 https://www.python.org/downloads/ 下载安装
```

#### 第 2 步：获取项目代码

```bash
# 从 Git 仓库克隆
git clone <repository-url>
cd todolist

# 或直接解压下载的项目压缩包
```

#### 第 3 步：创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# Linux/macOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

#### 第 4 步：安装依赖

```bash
pip install -r requirements.txt
```

#### 第 5 步：启动应用

```bash
# 前台启动
python3 app.py

# 指定端口
python3 app.py --port 8080

# 后台启动
nohup python3 app.py > app.log 2>&1 &

# 查看日志
tail -f app.log
```

#### 第 6 步：访问应用

打开浏览器访问: http://localhost:5000

---

## 启动脚本选项

`start.sh` 支持以下命令行选项：

| 选项 | 说明 | 示例 |
|------|------|------|
| `-p, --port PORT` | 指定端口号（默认 5000） | `./start.sh -p 8080` |
| `-d, --daemon` | 后台运行模式 | `./start.sh -d` |
| `-s, --stop` | 停止正在运行的应用 | `./start.sh -s` |
| `-r, --restart` | 重启应用 | `./start.sh -r` |
| `-v, --venv` | 使用虚拟环境 | `./start.sh -v` |
| `-h, --help` | 显示帮助信息 | `./start.sh -h` |

### 常用命令

```bash
# 前台启动（默认端口 5000）
./start.sh

# 后台启动
./start.sh -d

# 指定端口后台启动
./start.sh -d -p 8080

# 使用虚拟环境后台启动
./start.sh -d -v

# 停止应用
./start.sh -s

# 重启应用
./start.sh -r

# 查看帮助
./start.sh -h
```

---

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 后端 | Flask 2.0+ | Python Web 框架 |
| 前端 | Vue 3 (CDN) | 渐进式 JavaScript 框架 |
| 数据库 | SQLite3 | 轻量级关系型数据库 |
| 样式 | CSS3 | 原生样式，无框架依赖 |
| 测试 | pytest | Python 测试框架 |

## 项目结构

```
todolist/
├── app.py                      # Flask应用入口
├── config.py                   # 配置常量（路径、限制、允许的文件类型）
├── requirements.txt            # Python依赖
├── start.bat                   # Windows启动脚本
├── start.sh                    # Linux/macOS启动脚本（支持多种选项）
├── AGENTS.md                   # 代码风格指南（供AI代理使用）
├── static/
│   ├── css/style.css          # 全局样式
│   └── uploads/                # 附件存储目录
├── templates/
│   └── index.html             # Vue3单页应用模板
├── models/
│   └── database.py            # 数据库操作层（CRUD、设置、统计）
├── routes/
│   ├── __init__.py            # 蓝图注册
│   └── api.py                 # REST API端点
├── tests/
│   ├── conftest.py            # pytest配置
│   ├── test_api.py            # API接口测试
│   └── test_db.py             # 数据库测试
└── docs/
    ├── design.md              # 设计文档
    └── plan.md                # 实施计划
```

## API 接口

### 任务管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/tasks` | 获取任务列表（支持筛选、搜索、排序） |
| POST | `/api/tasks` | 创建任务 |
| GET | `/api/tasks/<id>` | 获取单个任务详情 |
| PUT | `/api/tasks/<id>` | 更新任务 |
| DELETE | `/api/tasks/<id>` | 删除任务 |
| PATCH | `/api/tasks/<id>/status` | 更新任务状态 |

### 标签管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/tags` | 获取所有标签 |
| POST | `/api/tags` | 创建标签 |
| DELETE | `/api/tags/<id>` | 删除标签 |

### 附件管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/tasks/<id>/attachments` | 上传附件 |
| GET | `/api/tasks/<id>/attachments` | 获取任务附件列表 |
| GET | `/api/attachments/<id>/preview` | 预览附件 |
| GET | `/api/attachments/<id>/download` | 下载附件 |
| DELETE | `/api/attachments/<id>` | 删除附件 |

### 统计与设置

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stats` | 获取任务统计信息 |
| GET | `/api/settings` | 获取应用设置 |
| PUT | `/api/settings` | 更新应用设置 |

## 测试

### 运行所有测试

```bash
pytest tests/ -v
```

### 运行单个测试文件

```bash
pytest tests/test_api.py -v
pytest tests/test_db.py -v
```

### 运行单个测试函数

```bash
pytest tests/test_api.py::test_create_task -v
pytest tests/test_db.py::test_database_initialization -v
```

### 按关键字筛选测试

```bash
pytest tests/ -k "task" -v
```

## 配置

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DATABASE` | `todo.db` | 数据库文件路径 |

### 配置常量 (`config.py`)

| 常量 | 值 | 说明 |
|------|-----|------|
| `UPLOAD_FOLDER` | `static/uploads/` | 附件存储路径 |
| `MAX_CONTENT_LENGTH` | `10MB` | 最大上传文件大小 |
| `ALLOWED_EXTENSIONS` | 文档/图片/压缩包 | 允许的文件类型 |

## 数据库

### 表结构

| 表名 | 说明 |
|------|------|
| `tasks` | 任务表（标题、描述、优先级、状态、截止日期） |
| `tags` | 标签表（名称、颜色） |
| `task_tags` | 任务-标签关联表（多对多） |
| `attachments` | 附件表（文件名、路径、大小） |
| `settings` | 设置表（键值对配置） |

## 开发

本项目采用 TDD (Test-Driven Development) 方法开发。

代码风格指南请参考 `AGENTS.md` 文件。

## 许可证

MIT
