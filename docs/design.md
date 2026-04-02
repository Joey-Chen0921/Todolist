# TodoList 项目设计文档

**项目名称:** MyTodo - 个人任务管理系统
**创建日期:** 2026-04-02
**项目类型:** 单用户本地应用

---

## 1. 项目概述

MyTodo 是一个简洁、美观的个人待办事项管理系统，帮助用户高效管理日常任务。项目采用 Flask 后端 + Vue3 前端的单服务架构，支持任务增删改查、优先级管理、标签分类、截止日期设置、附件上传等功能，并提供搜索、筛选、排序和统计数据展示。

### 1.1 核心目标

- 提供简洁大方的用户界面
- 实现完整的待办事项管理功能
- 支持跨平台运行（Windows/Linux）
- 数据持久化存储
- 一键启动，开箱即用

### 1.2 技术约束

- 后端: Python 3.8+ + Flask
- 前端: Vue 3 (CDN) + 原生CSS
- 数据库: SQLite3 (Python标准库)
- 启动方式: 一键启动脚本
- 跨平台兼容: Windows 和 Linux

---

## 2. 系统架构

### 2.1 整体架构

采用 **Flask + 模板渲染** 的单服务架构：

```
┌─────────────────────────────────────────┐
│          Browser (Chrome/Edge)          │
└──────────────┬──────────────────────────┘
               │ HTTP/HTTPS
┌──────────────▼──────────────────────────┐
│         Flask Web Server               │
│  ┌─────────────────────────────┐       │
│  │   Route Handlers            │       │
│  │   - /, /index               │       │
│  │   - /api/*                  │       │
│  └──────────────┬──────────────┘       │
│                 │                      │
│  ┌──────────────▼──────────────┐       │
│  │   Template Renderer         │       │
│  │   - index.html (Vue3 App)   │       │
│  └──────────────┬──────────────┘       │
│                 │                      │
│  ┌──────────────▼──────────────┐       │
│  │   API Layer                 │       │
│  │   - Task CRUD               │       │
│  │   - Tag Management          │       │
│  │   - Attachment Handling     │       │
│  │   - Statistics              │       │
│  └──────────────┬──────────────┘       │
│                 │                      │
│  ┌──────────────▼──────────────┐       │
│  │   Data Layer                │       │
│  │   - SQLite Database         │       │
│  │   - File System (uploads/)  │       │
│  └─────────────────────────────┘       │
└─────────────────────────────────────────┘
```

### 2.2 技术栈

**后端技术栈：**
- Web 框架: Flask 2.x
- 数据库: SQLite3 (Python标准库)
- 文件处理: pathlib (跨平台路径处理)
- CORS: flask-cors (如需要)

**前端技术栈：**
- 框架: Vue 3 (通过CDN加载)
- 构建工具: 无（使用直接引入的Vue CDN）
- 样式: 原生CSS3（现代清新风格）
- HTTP客户端: Fetch API
- 日期处理: JavaScript Date对象

**开发工具：**
- Python: 3.8+
- 包管理: pip
- 测试框架: pytest + pytest-flask

### 2.3 通信方式

前后端通过 RESTful API 通信：

- **前端 → 后端:** Fetch API 调用 API 端点，发送 JSON 数据
- **后端 → 前端:** 返回 JSON 格式数据或渲染 HTML 模板
- **静态资源:** Flask 提供静态文件服务（CSS、上传的附件）

---

## 3. 功能组件

### 3.1 任务列表组件

**职责：**
- 显示所有待办事项
- 支持实时搜索
- 支持按状态、标签、优先级过滤
- 支持多种排序方式

**UI元素：**
- 任务卡片列表
- 每个卡片显示：
  - 任务标题
  - 任务描述（可选）
  - 优先级标识（高/中/低，用颜色区分）
  - 标签列表（可点击筛选）
  - 截止日期
  - 附件数量
  - 完成状态（勾选框）
  - 编辑和删除按钮

**交互行为：**
- 点击勾选框：切换任务完成状态
- 点击编辑按钮：打开编辑表单
- 点击删除按钮：弹出确认对话框后删除
- 点击标签：按该标签筛选任务

### 3.2 任务表单组件

**职责：**
- 创建新任务
- 编辑已有任务
- 表单验证和错误提示

**表单字段：**
- 标题（必填，文本输入）
- 描述（可选，多行文本）
- 优先级（下拉选择：高/中/低）
- 标签（多选，预定义标签 + 自定义）
- 截止日期（日期选择器）
- 附件上传（支持多文件，拖拽或点击上传）

**验证规则：**
- 标题：非空，最大长度100字符
- 描述：最大长度500字符
- 优先级：必选
- 附件：单个文件 < 10MB，支持常见文件类型

**UI布局：**
- 模态对话框形式
- 分组展示字段（基本信息、标签、附件）
- 实时验证反馈
- 提交和取消按钮

### 3.3 工具栏组件

**职责：**
- 提供全局操作入口
- 快速访问常用功能

**UI元素：**
- 搜索框：实时搜索任务内容
- 筛选下拉菜单：
  - 按状态筛选（全部/进行中/已完成）
  - 按标签筛选
  - 按优先级筛选
- 排序下拉菜单：
  - 按截止日期
  - 按优先级
  - 按创建时间
- 新建任务按钮（主按钮）

**交互行为：**
- 搜索框输入：实时过滤任务列表
- 筛选/排序选择：立即更新列表显示
- 新建按钮：打开任务创建表单

### 3.4 统计面板组件

**职责：**
- 显示任务统计信息
- 提供可视化反馈

**显示内容：**
- 总任务数
- 已完成数
- 进行中数
- 完成率（进度条）
- 按标签分组的任务数量

**UI设计：**
- 渐变色卡片布局
- 数字大字体显示
- 进度条可视化
- 图标辅助理解

### 3.5 附件管理组件

**职责：**
- 上传文件到任务
- 显示任务关联的附件
- 下载和删除附件

**功能：**
- 多文件上传（支持拖拽）
- 文件类型图标
- 文件大小显示
- 上传进度指示
- 下载按钮
- 删除按钮

**存储策略：**
- 文件存储在 `/uploads/` 目录
- 文件名使用 UUID 避免冲突
- 数据库记录文件元信息

---

## 4. 数据模型

### 4.1 数据库表结构

#### tasks 表

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT NOT NULL CHECK(priority IN ('high', 'medium', 'low')),
    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'completed')),
    deadline TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
```

**字段说明：**
- `id`: 主键，自增
- `title`: 任务标题，必填
- `description`: 任务描述，可选
- `priority`: 优先级，取值：'high', 'medium', 'low'
- `status`: 状态，默认'pending'
- `deadline`: 截止日期，ISO格式字符串（YYYY-MM-DD）
- `created_at`: 创建时间，ISO格式时间戳
- `updated_at`: 更新时间，ISO格式时间戳

**索引：**
```sql
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_deadline ON tasks(deadline);
```

#### tags 表

```sql
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    color TEXT NOT NULL
);
```

**字段说明：**
- `id`: 主键，自增
- `name`: 标签名称，唯一
- `color`: 标签颜色（十六进制颜色代码）

**预置标签：**
- 工作 (#1976d2)
- 学习 (#7b1fa2)
- 生活 (#388e3c)

#### task_tags 关联表

```sql
CREATE TABLE task_tags (
    task_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    PRIMARY KEY (task_id, tag_id),
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);
```

**字段说明：**
- `task_id`: 任务ID，外键关联tasks表
- `tag_id`: 标签ID，外键关联tags表
- 主键：task_id + tag_id 组合唯一
- 级联删除：任务或标签删除时自动删除关联

#### attachments 表

```sql
CREATE TABLE attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
);
```

**字段说明：**
- `id`: 主键，自增
- `task_id`: 任务ID，外键关联tasks表
- `filename`: 原始文件名
- `file_path`: 存储路径（相对于uploads目录）
- `file_size`: 文件大小（字节）
- `uploaded_at`: 上传时间，ISO格式时间戳

**索引：**
```sql
CREATE INDEX idx_attachments_task_id ON attachments(task_id);
```

### 4.2 数据初始化

应用启动时执行：

1. 检查数据库是否存在，不存在则创建
2. 检查必要的表是否存在，不存在则创建
3. 检查预置标签是否存在，不存在则插入：
   - 工作（蓝色）
   - 学习（紫色）
   - 生活（绿色）
4. 检查uploads目录是否存在，不存在则创建

### 4.3 数据存储策略

**数据库存储：**
- 位置：项目根目录的 `todo.db`
- 跨平台：使用 `os.path.join()` 或 `pathlib.Path` 处理路径
- 备份：可选导出为SQL文件

**附件存储：**
- 位置：项目根目录的 `uploads/` 子目录
- 文件命名：`{uuid}.{ext}` 格式避免冲突
- 跨平台：使用 `pathlib.Path` 确保路径兼容
- 清理：任务删除时级联删除关联文件

---

## 5. API接口设计

### 5.1 响应格式

**成功响应：**
```json
{
  "success": true,
  "data": { ... },
  "message": "操作成功"
}
```

**错误响应：**
```json
{
  "success": false,
  "error": "错误信息",
  "code": "ERROR_CODE"
}
```

### 5.2 任务管理接口

#### GET /api/tasks

获取所有任务，支持查询参数。

**查询参数：**
- `search` (可选): 搜索关键词
- `status` (可选): 状态筛选（pending/completed）
- `priority` (可选): 优先级筛选（high/medium/low）
- `tag_id` (可选): 标签ID筛选
- `sort_by` (可选): 排序字段（deadline/priority/created_at）
- `order` (可选): 排序方向（asc/desc）

**响应示例：**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "title": "完成项目报告",
      "description": "撰写Q1项目总结报告",
      "priority": "high",
      "status": "pending",
      "deadline": "2026-04-05",
      "tags": [
        {"id": 1, "name": "工作", "color": "#1976d2"}
      ],
      "attachments": [
        {"id": 1, "filename": "report.pdf", "size": 1024}
      ],
      "created_at": "2026-04-02T10:00:00",
      "updated_at": "2026-04-02T10:00:00"
    }
  ]
}
```

#### POST /api/tasks

创建新任务。

**请求体：**
```json
{
  "title": "任务标题",
  "description": "任务描述",
  "priority": "high",
  "tags": [1, 2],
  "deadline": "2026-04-10"
}
```

**响应示例：**
```json
{
  "success": true,
  "data": {
    "id": 2,
    "title": "任务标题",
    ...
  }
}
```

#### GET /api/tasks/<id>

获取单个任务详情。

**响应示例：**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "title": "任务标题",
    ...
  }
}
```

#### PUT /api/tasks/<id>

更新任务。

**请求体：** 与 POST 相同

#### DELETE /api/tasks/<id>

删除任务（级联删除关联的标签和附件）。

#### PATCH /api/tasks/<id>/status

切换任务完成状态。

**请求体：**
```json
{
  "status": "completed"
}
```

### 5.3 标签管理接口

#### GET /api/tags

获取所有标签。

**响应示例：**
```json
{
  "success": true,
  "data": [
    {"id": 1, "name": "工作", "color": "#1976d2"},
    {"id": 2, "name": "学习", "color": "#7b1fa2"}
  ]
}
```

#### POST /api/tags

创建新标签。

**请求体：**
```json
{
  "name": "健身",
  "color": "#e91e63"
}
```

#### DELETE /api/tags/<id>

删除标签（从所有任务中移除）。

### 5.4 附件管理接口

#### POST /api/tasks/<id>/attachments

上传附件到指定任务。

**请求：** multipart/form-data

**参数：**
- `file`: 文件对象

**响应示例：**
```json
{
  "success": true,
  "data": {
    "id": 3,
    "filename": "document.pdf",
    "file_size": 2048000,
    "uploaded_at": "2026-04-02T11:00:00"
  }
}
```

#### GET /api/tasks/<id>/attachments

获取任务的所有附件。

#### DELETE /api/attachments/<id>

删除附件。

#### GET /api/attachments/<id>/download

下载附件（返回文件流）。

### 5.5 统计接口

#### GET /api/stats

获取任务统计数据。

**响应示例：**
```json
{
  "success": true,
  "data": {
    "total": 5,
    "completed": 2,
    "pending": 3,
    "completion_rate": 0.4,
    "by_priority": {
      "high": 1,
      "medium": 2,
      "low": 2
    },
    "by_tag": [
      {"tag_id": 1, "tag_name": "工作", "count": 3},
      {"tag_id": 2, "tag_name": "学习", "count": 2}
    ]
  }
}
```

### 5.6 错误码定义

| 错误码 | 说明 |
|--------|------|
| VALIDATION_ERROR | 输入验证失败 |
| NOT_FOUND | 资源不存在 |
| FILE_TOO_LARGE | 文件超出大小限制 |
| INVALID_FILE_TYPE | 不支持的文件类型 |
| DATABASE_ERROR | 数据库操作失败 |
| SERVER_ERROR | 服务器内部错误 |

---

## 6. 错误处理与验证

### 6.1 后端验证

**请求验证：**
- 使用 Flask 的 `request` 对象解析输入
- 自定义验证函数检查数据完整性
- 返回 400 状态码和详细错误信息

**数据库验证：**
- 唯一性约束（标签名称）
- 外键约束（任务、标签、附件关联）
- 使用数据库事务确保数据一致性

**文件上传验证：**
- 文件大小：单文件 < 10MB
- 文件类型：允许类型（文档、图片、压缩包等）
- 文件名：过滤特殊字符，避免路径遍历

### 6.2 前端验证

**表单验证：**
- 标题：非空，长度限制
- 优先级：必选
- 日期：格式正确，不能早于当前日期（可选）
- 文件：大小、类型实时验证

**用户提示：**
- 实时表单验证反馈
- 错误提示在字段下方
- 成功操作后显示 Toast 通知
- 删除操作弹出确认对话框

### 6.3 错误处理机制

**全局异常处理：**
```python
@app.errorhandler(Exception)
def handle_exception(e):
    return jsonify({
        "success": false,
        "error": str(e),
        "code": "SERVER_ERROR"
    }), 500
```

**API错误响应：**
```python
@app.route('/api/tasks', methods=['POST'])
def create_task():
    try:
        # 业务逻辑
        pass
    except ValidationError as e:
        return jsonify({
            "success": false,
            "error": str(e),
            "code": "VALIDATION_ERROR"
        }), 400
```

**前端错误处理：**
- Fetch 请求捕获错误
- 根据错误码显示用户友好提示
- 网络错误自动重试（可选）

---

## 7. 项目结构

### 7.1 目录结构

```
todolist/
├── app.py                 # Flask应用入口
├── config.py              # 配置文件
├── requirements.txt       # Python依赖
├── start.sh               # Linux启动脚本
├── start.bat              # Windows启动脚本
├── static/
│   ├── css/
│   │   └── style.css      # 样式文件
│   └── uploads/           # 附件存储目录
├── templates/
│   └── index.html         # Vue3应用模板
├── models/
│   └── database.py        # 数据库模型和操作
├── routes/
│   ├── api.py             # API路由
│   └── main.py            # 页面路由
├── tests/
│   ├── test_api.py        # API测试
│   └── test_db.py         # 数据库测试
└── docs/
    └── design.md          # 本设计文档
```

### 7.2 关键文件说明

**app.py:**
- Flask应用初始化
- 注册蓝图和路由
- 配置数据库连接

**config.py:**
- 数据库路径配置
- 上传文件大小限制
- 允许的文件类型列表
- 端口配置

**models/database.py:**
- 数据库初始化函数
- 数据模型定义
- CRUD操作函数

**routes/api.py:**
- 所有API端点实现
- 请求参数验证
- 业务逻辑处理

**routes/main.py:**
- 页面路由
- 静态文件服务

**templates/index.html:**
- Vue3应用入口
- 引入Vue CDN
- 嵌入组件模板

**static/css/style.css:**
- 现代清新风格的CSS
- 响应式布局
- 组件样式

---

## 8. 跨平台兼容性

### 8.1 路径处理

**使用 pathlib：**
```python
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"

# 确保目录存在
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
```

**避免硬编码路径：**
- 使用 `Path` 对象拼接路径
- 使用 `as_posix()` 获取跨平台路径字符串

### 8.2 启动脚本

**Windows (start.bat):**
```batch
@echo off
python app.py
pause
```

**Linux/Mac (start.sh):**
```bash
#!/bin/bash
python3 app.py
```

### 8.3 文件权限

**Linux环境：**
- 启动脚本添加执行权限：`chmod +x start.sh`
- uploads目录写权限检查

**Windows环境：**
- 无特殊权限要求

---

## 9. 测试策略

### 9.1 测试层级

**单元测试：**
- 测试数据库CRUD操作
- 测试业务逻辑函数
- 测试输入验证

**集成测试：**
- 测试API端点
- 测试完整的CRUD流程
- 测试附件上传下载

**手动测试：**
- 功能验证
- UI交互测试
- 跨平台运行测试

### 9.2 测试工具

**后端测试：**
- pytest: 测试框架
- pytest-flask: Flask测试工具
- pytest-cov: 代码覆盖率

**测试数据库：**
- 使用内存SQLite数据库
- 每个测试前初始化测试数据
- 测试后清理

### 9.3 测试覆盖重点

**核心功能：**
- 任务CRUD操作
- 标签关联和解除
- 附件上传和下载
- 搜索、过滤、排序

**边界情况：**
- 空数据集
- 大量数据（性能测试）
- 并发操作（可选）
- 错误输入

**跨平台测试：**
- Windows环境测试
- Linux环境测试
- 路径兼容性测试

### 9.4 测试示例

```python
# tests/test_api.py
def test_create_task(client):
    response = client.post('/api/tasks', json={
        "title": "测试任务",
        "priority": "high"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] == True
    assert data["data"]["id"] is not None

def test_get_tasks(client, test_task):
    response = client.get('/api/tasks')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["data"]) >= 1
```

---

## 10. UI设计规范

### 10.1 设计风格

**整体风格：** 现代清新
- 柔和的渐变色
- 圆角设计（8px-12px）
- 清晰的信息层级
- 适度的动画效果
- 足够的留白

### 10.2 配色方案

**主色调：**
- 主色：#667eea (蓝紫色)
- 辅助色：#764ba2 (深紫色)
- 成功色：#48bb78 (绿色)
- 警告色：#ecc94b (黄色)
- 危险色：#e53e3e (红色)

**背景色：**
- 页面背景：#f8f9fa
- 卡片背景：#ffffff
- 输入框背景：#ffffff

**文字色：**
- 主文字：#333333
- 次要文字：#666666
- 占位文字：#999999

### 10.3 组件样式

**按钮：**
- 主按钮：渐变背景（#667eea → #764ba2）
- 次要按钮：白色背景，边框
- 危险按钮：红色背景
- 圆角：6px
- 悬停效果：轻微上浮和阴影

**输入框：**
- 边框：#e0e0e0
- 聚焦边框：#667eea
- 圆角：6px
- 内边距：10px 15px

**卡片：**
- 背景白色
- 圆角：10px
- 阴影：0 2px 8px rgba(0,0,0,0.08)
- 悬停：轻微上浮

**优先级标识：**
- 高：#e53e3e (红色)
- 中：#ecc94b (黄色)
- 低：#48bb78 (绿色)

### 10.4 响应式布局

**断点：**
- 桌面：> 768px
- 平板：768px - 1024px
- 手机：< 768px

**适配策略：**
- 手机端：单列布局
- 平板端：两列布局
- 桌面端：多列布局
- 工具栏自适应折叠

---

## 11. 部署与运行

### 11.1 环境要求

**系统要求：**
- Windows 10+ 或 Linux (Ubuntu 18.04+)
- Python 3.8 或更高版本
- 现代浏览器（Chrome、Firefox、Edge）

**Python依赖：**
```
Flask>=2.0.0
Werkzeug>=2.0.0
pytest>=7.0.0
pytest-flask>=1.2.0
```

### 11.2 安装步骤

**1. 克隆或下载项目：**
```bash
git clone <repository-url>
cd todolist
```

**2. 创建虚拟环境（推荐）：**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

**3. 安装依赖：**
```bash
pip install -r requirements.txt
```

**4. 启动应用：**
```bash
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh
```

**5. 访问应用：**
```
打开浏览器访问: http://localhost:5000
```

### 11.3 配置说明

**修改端口：**
编辑 `config.py` 中的 `PORT` 配置。

**修改文件上传限制：**
编辑 `config.py` 中的 `MAX_CONTENT_LENGTH`。

**修改允许的文件类型：**
编辑 `config.py` 中的 `ALLOWED_EXTENSIONS`。

### 11.4 生产部署

**使用 Gunicorn（Linux）：**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**使用 Nginx 反向代理：**
配置 Nginx 作为静态文件服务器和反向代理。

---

## 12. 性能优化

### 12.1 前端优化

**代码优化：**
- 使用事件委托减少事件监听器
- 虚拟滚动（如果任务数量很大）
- 防抖和节流（搜索、滚动事件）
- 图片懒加载（如果使用图片）

**缓存策略：**
- 浏览器缓存静态资源
- API响应缓存（统计数据）
- 本地存储：记住用户偏好（排序方式、筛选条件）

### 12.2 后端优化

**数据库优化：**
- 合理使用索引
- 批量查询减少数据库往返
- 使用连接池（可选）

**文件处理：**
- 流式上传大文件
- 异步处理（可选）
- 定期清理无用附件

---

## 13. 安全考虑

### 13.1 文件上传安全

**限制：**
- 文件大小限制（10MB）
- 文件类型白名单
- 重命名文件避免路径遍历
- 存储在uploads目录下

**验证：**
- 检查文件扩展名
- 检查MIME类型（可选）
- 验证文件内容（可选）

### 13.2 输入验证

**后端验证：**
- 所有用户输入必须验证
- SQL注入防护（使用参数化查询）
- XSS防护（Vue自动转义）

**前端验证：**
- 实时表单验证
- 防止恶意输入

### 13.3 跨平台安全

**路径安全：**
- 使用 `pathlib` 处理路径
- 避免路径拼接漏洞
- 验证文件路径在允许范围内

---

## 14. 未来扩展

### 14.1 可扩展功能

**可能的功能增强：**
- 用户认证和授权
- 多用户支持
- 任务提醒和通知
- 任务历史记录
- 导入导出功能
- 数据备份和恢复
- 移动端适配（PWA）
- 任务模板
- 子任务支持

### 14.2 技术升级路径

**前后端分离：**
- 将Vue应用独立部署
- 使用Vue CLI构建
- API独立部署

**数据库升级：**
- 迁移到PostgreSQL或MySQL
- 添加更多索引和优化

**云部署：**
- 容器化（Docker）
- 云服务部署（AWS、阿里云等）

---

## 15. 附录

### 15.1 错误码完整列表

| 错误码 | HTTP状态码 | 说明 |
|--------|------------|------|
| VALIDATION_ERROR | 400 | 输入验证失败 |
| NOT_FOUND | 404 | 资源不存在 |
| FILE_TOO_LARGE | 413 | 文件超出大小限制 |
| INVALID_FILE_TYPE | 415 | 不支持的文件类型 |
| DATABASE_ERROR | 500 | 数据库操作失败 |
| SERVER_ERROR | 500 | 服务器内部错误 |

### 15.2 允许的文件类型

**文档：**
- .pdf, .doc, .docx, .txt, .md

**表格：**
- .xls, .xlsx, .csv

**图片：**
- .jpg, .jpeg, .png, .gif, .webp

**压缩包：**
- .zip, .rar, .7z

### 15.3 预置标签

| 名称 | 颜色 | 用途 |
|------|------|------|
| 工作 | #1976d2 | 工作相关任务 |
| 学习 | #7b1fa2 | 学习计划任务 |
| 生活 | #388e3c | 日常生活任务 |

---

## 总结

本设计文档详细描述了 MyTodo 项目的完整设计方案，包括系统架构、功能组件、数据模型、API接口、UI设计、测试策略等各个方面。项目采用 Flask + Vue3 的单服务架构，支持跨平台运行，实现了一个功能完整、界面美观的个人任务管理系统。

设计遵循以下原则：
- **简洁性：** 一键启动，开箱即用
- **跨平台：** 兼容Windows和Linux
- **易用性：** 现代清新的UI设计
- **可维护性：** 清晰的代码结构和文档
- **可扩展性：** 预留扩展接口

下一步将根据此设计文档，使用 TDD 方法进行任务拆分和实施开发。
