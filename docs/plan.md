# TodoList Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a complete personal todo management system with Flask backend, Vue3 frontend, SQLite database, supporting task CRUD, priorities, tags, deadlines, attachments, search/filter/sort, and statistics.

**Architecture:** Single-service Flask application with embedded Vue3 (CDN), SQLite database, file system storage for attachments. Follows TDD red-green-refactor cycle with pytest testing.

**Tech Stack:** Python 3.8+, Flask, Vue 3 (CDN), SQLite3, pytest, pytest-flask

---

## File Structure

```
todolist/
├── app.py                      # Flask application entry point
├── config.py                   # Application configuration
├── requirements.txt            # Python dependencies
├── start.bat                   # Windows startup script
├── start.sh                    # Linux/Mac startup script
├── static/
│   ├── css/
│   │   └── style.css          # Frontend styles
│   └── uploads/                # Attachment storage
├── templates/
│   └── index.html             # Vue3 application template
├── models/
│   └── database.py            # Database models and operations
├── routes/
│   ├── api.py                 # API endpoints
│   └── main.py                # Page routes
└── tests/
    ├── test_api.py            # API tests
    └── test_db.py             # Database tests
```

---

## Task 1: Project Initialization

**Files:**
- Create: `requirements.txt`
- Create: `config.py`
- Create: `app.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_db.py
import os
import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['DATABASE'] = 'file::memory:?cache=shared'
    with app.test_client() as client:
        with app.app_context():
            from models.database import init_db
            init_db()
        yield client

def test_app_starts(client):
    """Test that Flask application starts successfully"""
    response = client.get('/')
    assert response.status_code == 200
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_db.py::test_app_starts -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'Flask'"

- [ ] **Step 3: Write minimal implementation**

```python
# requirements.txt
Flask>=2.0.0
Werkzeug>=2.0.0
pytest>=7.0.0
pytest-flask>=1.2.0
```

```python
# config.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATABASE = os.environ.get('DATABASE', str(BASE_DIR / 'todo.db'))
UPLOAD_FOLDER = str(BASE_DIR / 'static' / 'uploads')
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {
    'pdf', 'doc', 'docx', 'txt', 'md',
    'xls', 'xlsx', 'csv',
    'jpg', 'jpeg', 'png', 'gif', 'webp',
    'zip', 'rar', '7z'
}
PORT = 5000
```

```python
# app.py
from flask import Flask, render_template
from config import DATABASE, UPLOAD_FOLDER
from pathlib import Path

app = Flask(__name__, template_folder='templates', static_folder='static')

# Create upload directory if not exists
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health')
def health():
    return {'status': 'ok'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

- [ ] **Step 4: Install dependencies and run test**

Run: `pip install -r requirements.txt`
Run: `pytest tests/test_db.py::test_app_starts -v`
Expected: PASS

- [ ] **Step 5: Create HTML template**

```html
<!-- templates/index.html -->
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MyTodo - 个人任务管理</title>
    <link rel="stylesheet" href="/static/css/style.css">
    <script src="https://unpkg.com/vue@3/dist/vue.global.js"></script>
</head>
<body>
    <div id="app">
        <h1>MyTodo</h1>
        <p>Vue3 应用加载中...</p>
    </div>
    <script>
        const { createApp } = Vue;
        createApp({
            data() {
                return {
                    message: '欢迎使用 MyTodo'
                }
            }
        }).mount('#app');
    </script>
</body>
</html>
```

```css
/* static/css/style.css */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background: #f8f9fa;
    color: #333;
}

#app {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

h1 {
    font-size: 32px;
    font-weight: bold;
    margin-bottom: 20px;
}
```

- [ ] **Step 6: Run test to verify everything works**

Run: `pytest tests/test_db.py::test_app_starts -v`
Expected: PASS

- [ ] **Step 7: Create startup scripts**

```batch
@echo off
echo Starting MyTodo...
python app.py
pause
```

```bash
#!/bin/bash
echo "Starting MyTodo..."
python3 app.py
```

- [ ] **Step 8: Commit**

```bash
git add requirements.txt config.py app.py templates/index.html static/css/style.css start.bat start.sh
git commit -m "feat: initialize Flask application with Vue3 frontend"
```

---

## Task 2: Database Setup

**Files:**
- Create: `models/database.py`
- Modify: `tests/test_db.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_db.py
import pytest
from models.database import init_db, get_db, create_task, get_tasks

def test_database_initialization(client):
    """Test that database tables are created correctly"""
    from models.database import get_db
    db = get_db()
    cursor = db.cursor()

    # Check tasks table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'")
    assert cursor.fetchone() is not None

    # Check tags table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tags'")
    assert cursor.fetchone() is not None

    # Check task_tags table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='task_tags'")
    assert cursor.fetchone() is not None

    # Check attachments table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='attachments'")
    assert cursor.fetchone() is not None

def test_create_task(client):
    """Test creating a task in database"""
    task_id = create_task(
        title='Test Task',
        description='Test description',
        priority='high'
    )

    assert task_id is not None
    assert isinstance(task_id, int)

    tasks = get_tasks()
    assert len(tasks) == 1
    assert tasks[0]['title'] == 'Test Task'
    assert tasks[0]['priority'] == 'high'
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_db.py::test_database_initialization tests/test_db.py::test_create_task -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'models'"

- [ ] **Step 3: Write minimal implementation**

```python
# models/database.py
import sqlite3
from pathlib import Path
from flask import current_app
import datetime

def get_db():
    """Get database connection"""
    if 'db' not in current_app.config:
        db = sqlite3.connect(current_app.config['DATABASE'])
        db.row_factory = sqlite3.Row
        current_app.config['db'] = db
    return current_app.config['db']

def close_db(exception=None):
    """Close database connection"""
    db = current_app.config.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """Initialize database with all tables"""
    db = get_db()

    # Create tasks table
    db.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL CHECK(priority IN ('high', 'medium', 'low')),
            status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'completed')),
            deadline TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    ''')

    # Create tags table
    db.execute('''
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            color TEXT NOT NULL
        )
    ''')

    # Create task_tags table
    db.execute('''
        CREATE TABLE IF NOT EXISTS task_tags (
            task_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            PRIMARY KEY (task_id, tag_id),
            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
            FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
        )
    ''')

    # Create attachments table
    db.execute('''
        CREATE TABLE IF NOT EXISTS attachments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            uploaded_at TEXT NOT NULL,
            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
        )
    ''')

    # Create indexes
    db.execute('CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_tasks_deadline ON tasks(deadline)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_attachments_task_id ON attachments(task_id)')

    # Insert default tags
    default_tags = [
        ('工作', '#1976d2'),
        ('学习', '#7b1fa2'),
        ('生活', '#388e3c')
    ]

    for name, color in default_tags:
        try:
            db.execute('INSERT INTO tags (name, color) VALUES (?, ?)', (name, color))
        except sqlite3.IntegrityError:
            pass  # Tag already exists

    db.commit()

def create_task(title, description=None, priority='medium', deadline=None, tags=None):
    """Create a new task and return its ID"""
    db = get_db()
    now = datetime.datetime.now().isoformat()

    cursor = db.execute(
        '''INSERT INTO tasks (title, description, priority, deadline, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (title, description, priority, deadline, now, now)
    )

    task_id = cursor.lastrowid

    # Add tags if provided
    if tags:
        for tag_id in tags:
            db.execute(
                'INSERT INTO task_tags (task_id, tag_id) VALUES (?, ?)',
                (task_id, tag_id)
            )

    db.commit()
    return task_id

def get_tasks(status=None, priority=None, tag_id=None, search=None, sort_by='created_at', order='desc'):
    """Get tasks with optional filters and sorting"""
    db = get_db()

    query = '''
        SELECT t.*,
               GROUP_CONCAT(DISTINCT tag.name) as tag_names,
               GROUP_CONCAT(DISTINCT tag.color) as tag_colors,
               COUNT(DISTINCT a.id) as attachment_count
        FROM tasks t
        LEFT JOIN task_tags tt ON t.id = tt.task_id
        LEFT JOIN tags tag ON tt.tag_id = tag.id
        LEFT JOIN attachments a ON t.id = a.task_id
        WHERE 1=1
    '''

    params = []

    if status:
        query += ' AND t.status = ?'
        params.append(status)

    if priority:
        query += ' AND t.priority = ?'
        params.append(priority)

    if tag_id:
        query += ' AND tag.id = ?'
        params.append(tag_id)

    if search:
        query += ' AND (t.title LIKE ? OR t.description LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])

    query += ' GROUP BY t.id'

    # Sort priority mapping
    priority_order = {'high': 1, 'medium': 2, 'low': 3}

    if sort_by == 'priority':
        query += f' ORDER BY CASE t.priority WHEN "high" THEN 1 WHEN "medium" THEN 2 WHEN "low" THEN 3 END {order.upper()}'
    elif sort_by == 'deadline':
        query += f' ORDER BY t.deadline {order.upper()}'
    else:  # created_at
        query += f' ORDER BY t.created_at {order.upper()}'

    cursor = db.execute(query, params)
    rows = cursor.fetchall()

    tasks = []
    for row in rows:
        task = dict(row)
        task['tags'] = []
        if task['tag_names']:
            tag_names = task['tag_names'].split(',')
            tag_colors = task['tag_colors'].split(',')
            task['tags'] = [
                {'name': name, 'color': color}
                for name, color in zip(tag_names, tag_colors)
            ]
        del task['tag_names']
        del task['tag_colors']
        task['attachment_count'] = task['attachment_count'] or 0
        tasks.append(task)

    return tasks
```

- [ ] **Step 4: Update app.py to initialize database**

```python
# app.py
from flask import Flask, render_template
from config import DATABASE, UPLOAD_FOLDER
from pathlib import Path
import os

app = Flask(__name__, template_folder='templates', static_folder='static')

# Create upload directory if not exists
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

# Configure database
app.config['DATABASE'] = DATABASE

# Initialize database
with app.app_context():
    from models.database import init_db, close_db
    init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health')
def health():
    return {'status': 'ok'}

@app.teardown_appcontext
def teardown_db(exception):
    """Close database connection after each request"""
    from models.database import close_db
    close_db(exception)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/test_db.py -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add models/database.py tests/test_db.py app.py
git commit -m "feat: implement database schema and basic CRUD operations"
```

---

## Task 3: Task Management API

**Files:**
- Create: `routes/api.py`
- Create: `tests/test_api.py`
- Modify: `app.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_api.py
import pytest
import json
from models.database import init_db, create_task

@pytest.fixture
def client():
    from app import app
    app.config['TESTING'] = True
    app.config['DATABASE'] = 'file::memory:?cache=shared'
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client

def test_create_task_api(client):
    """Test creating a task via API"""
    response = client.post('/api/tasks',
                           json={
                               'title': 'API Test Task',
                               'description': 'Created via API',
                               'priority': 'high'
                           })

    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert 'data' in data
    assert data['data']['title'] == 'API Test Task'

def test_get_tasks_api(client):
    """Test getting tasks via API"""
    # Create a task first
    create_task('Get Test', 'Test task for API', 'medium')

    response = client.get('/api/tasks')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert len(data['data']) >= 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_api.py::test_create_task_api tests/test_api.py::test_get_tasks_api -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# routes/api.py
from flask import Blueprint, request, jsonify
from models.database import (
    create_task, get_tasks, get_task_by_id,
    update_task, delete_task, update_task_status
)

api = Blueprint('api', __name__)

@api.route('/tasks', methods=['GET'])
def get_tasks_api():
    """Get all tasks with optional filtering and sorting"""
    status = request.args.get('status')
    priority = request.args.get('priority')
    tag_id = request.args.get('tag_id', type=int)
    search = request.args.get('search')
    sort_by = request.args.get('sort_by', 'created_at')
    order = request.args.get('order', 'desc')

    tasks = get_tasks(
        status=status,
        priority=priority,
        tag_id=tag_id,
        search=search,
        sort_by=sort_by,
        order=order
    )

    return jsonify({
        'success': True,
        'data': tasks
    })

@api.route('/tasks', methods=['POST'])
def create_task_api():
    """Create a new task"""
    data = request.get_json()

    if not data or not data.get('title'):
        return jsonify({
            'success': False,
            'error': 'Title is required',
            'code': 'VALIDATION_ERROR'
        }), 400

    task_id = create_task(
        title=data['title'],
        description=data.get('description'),
        priority=data.get('priority', 'medium'),
        deadline=data.get('deadline'),
        tags=data.get('tags')
    )

    task = get_task_by_id(task_id)

    return jsonify({
        'success': True,
        'data': task,
        'message': 'Task created successfully'
    })

@api.route('/tasks/<int:task_id>', methods=['GET'])
def get_task_api(task_id):
    """Get a specific task by ID"""
    task = get_task_by_id(task_id)

    if not task:
        return jsonify({
            'success': False,
            'error': 'Task not found',
            'code': 'NOT_FOUND'
        }), 404

    return jsonify({
        'success': True,
        'data': task
    })

@api.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task_api(task_id):
    """Update an existing task"""
    data = request.get_json()

    task = update_task(
        task_id=task_id,
        title=data.get('title'),
        description=data.get('description'),
        priority=data.get('priority'),
        deadline=data.get('deadline'),
        tags=data.get('tags')
    )

    if not task:
        return jsonify({
            'success': False,
            'error': 'Task not found',
            'code': 'NOT_FOUND'
        }), 404

    return jsonify({
        'success': True,
        'data': task,
        'message': 'Task updated successfully'
    })

@api.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task_api(task_id):
    """Delete a task"""
    success = delete_task(task_id)

    if not success:
        return jsonify({
            'success': False,
            'error': 'Task not found',
            'code': 'NOT_FOUND'
        }), 404

    return jsonify({
        'success': True,
        'message': 'Task deleted successfully'
    })

@api.route('/tasks/<int:task_id>/status', methods=['PATCH'])
def update_task_status_api(task_id):
    """Update task completion status"""
    data = request.get_json()

    if not data or 'status' not in data:
        return jsonify({
            'success': False,
            'error': 'Status is required',
            'code': 'VALIDATION_ERROR'
        }), 400

    if data['status'] not in ['pending', 'completed']:
        return jsonify({
            'success': False,
            'error': 'Invalid status',
            'code': 'VALIDATION_ERROR'
        }), 400

    task = update_task_status(task_id, data['status'])

    if not task:
        return jsonify({
            'success': False,
            'error': 'Task not found',
            'code': 'NOT_FOUND'
        }), 404

    return jsonify({
        'success': True,
        'data': task,
        'message': 'Task status updated'
    })
```

```python
# models/database.py - Add these functions

def get_task_by_id(task_id):
    """Get a specific task by ID with tags and attachments"""
    db = get_db()

    cursor = db.execute(
        '''SELECT t.* FROM tasks t WHERE t.id = ?''',
        (task_id,)
    )

    row = cursor.fetchone()

    if not row:
        return None

    task = dict(row)

    # Get tags
    cursor = db.execute(
        '''SELECT tag.id, tag.name, tag.color
           FROM tags tag
           JOIN task_tags tt ON tag.id = tt.tag_id
           WHERE tt.task_id = ?''',
        (task_id,)
    )
    task['tags'] = [dict(row) for row in cursor.fetchall()]

    # Get attachments
    cursor = db.execute(
        '''SELECT id, filename, file_size, uploaded_at
           FROM attachments
           WHERE task_id = ?''',
        (task_id,)
    )
    task['attachments'] = [dict(row) for row in cursor.fetchall()]

    task['attachment_count'] = len(task['attachments'])

    return task

def update_task(task_id, title=None, description=None, priority=None, deadline=None, tags=None):
    """Update a task"""
    db = get_db()
    now = datetime.datetime.now().isoformat()

    updates = []
    params = []

    if title is not None:
        updates.append('title = ?')
        params.append(title)
    if description is not None:
        updates.append('description = ?')
        params.append(description)
    if priority is not None:
        updates.append('priority = ?')
        params.append(priority)
    if deadline is not None:
        updates.append('deadline = ?')
        params.append(deadline)

    updates.append('updated_at = ?')
    params.append(now)
    params.append(task_id)

    if not updates:
        return get_task_by_id(task_id)

    query = f'UPDATE tasks SET {", ".join(updates)} WHERE id = ?'
    db.execute(query, params)

    # Update tags if provided
    if tags is not None:
        db.execute('DELETE FROM task_tags WHERE task_id = ?', (task_id,))
        for tag_id in tags:
            db.execute(
                'INSERT INTO task_tags (task_id, tag_id) VALUES (?, ?)',
                (task_id, tag_id)
            )

    db.commit()
    return get_task_by_id(task_id)

def delete_task(task_id):
    """Delete a task"""
    db = get_db()

    cursor = db.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    db.commit()

    return cursor.rowcount > 0

def update_task_status(task_id, status):
    """Update task status"""
    db = get_db()
    now = datetime.datetime.now().isoformat()

    db.execute(
        '''UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?''',
        (status, now, task_id)
    )
    db.commit()

    return get_task_by_id(task_id)
```

```python
# app.py - Add blueprint registration
from flask import Flask, render_template
from config import DATABASE, UPLOAD_FOLDER
from pathlib import Path
import os

app = Flask(__name__, template_folder='templates', static_folder='static')

# Create upload directory if not exists
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

# Configure database
app.config['DATABASE'] = DATABASE

# Initialize database
with app.app_context():
    from models.database import init_db, close_db
    init_db()

# Register blueprints
from routes import api
app.register_blueprint(api.api, url_prefix='/api')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health')
def health():
    return {'status': 'ok'}

@app.teardown_appcontext
def teardown_db(exception):
    """Close database connection after each request"""
    from models.database import close_db
    close_db(exception)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

```python
# routes/__init__.py
from . import api
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add routes/api.py tests/test_api.py routes/__init__.py models/database.py app.py
git commit -m "feat: implement task management API endpoints"
```

---

## Task 4: Tag Management API

**Files:**
- Modify: `routes/api.py`
- Modify: `models/database.py`
- Modify: `tests/test_api.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_api.py
def test_get_tags_api(client):
    """Test getting all tags via API"""
    response = client.get('/api/tags')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert len(data['data']) >= 3  # Should have default tags

def test_create_tag_api(client):
    """Test creating a new tag via API"""
    response = client.post('/api/tags',
                           json={
                               'name': '健身',
                               'color': '#e91e63'
                           })

    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert data['data']['name'] == '健身'

def test_delete_tag_api(client):
    """Test deleting a tag via API"""
    # First create a tag
    response = client.post('/api/tags',
                           json={
                               'name': '测试标签',
                               'color': '#000000'
                           })
    tag_id = json.loads(response.data)['data']['id']

    # Delete it
    response = client.delete(f'/api/tags/{tag_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_api.py::test_get_tags_api tests/test_api.py::test_create_tag_api tests/test_api.py::test_delete_tag_api -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# routes/api.py - Add these endpoints

@api.route('/tags', methods=['GET'])
def get_tags_api():
    """Get all tags"""
    from models.database import get_all_tags

    tags = get_all_tags()

    return jsonify({
        'success': True,
        'data': tags
    })

@api.route('/tags', methods=['POST'])
def create_tag_api():
    """Create a new tag"""
    data = request.get_json()

    if not data or not data.get('name') or not data.get('color'):
        return jsonify({
            'success': False,
            'error': 'Name and color are required',
            'code': 'VALIDATION_ERROR'
        }), 400

    from models.database import create_tag

    try:
        tag_id = create_tag(data['name'], data['color'])
        tag = get_tag_by_id(tag_id)

        return jsonify({
            'success': True,
            'data': tag,
            'message': 'Tag created successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'code': 'VALIDATION_ERROR'
        }), 400

@api.route('/tags/<int:tag_id>', methods=['DELETE'])
def delete_tag_api(tag_id):
    """Delete a tag"""
    from models.database import delete_tag, get_tag_by_id

    tag = get_tag_by_id(tag_id)
    if not tag:
        return jsonify({
            'success': False,
            'error': 'Tag not found',
            'code': 'NOT_FOUND'
        }), 404

    delete_tag(tag_id)

    return jsonify({
        'success': True,
        'message': 'Tag deleted successfully'
    })
```

```python
# models/database.py - Add these functions

def get_all_tags():
    """Get all tags"""
    db = get_db()
    cursor = db.execute('SELECT * FROM tags ORDER BY name')
    return [dict(row) for row in cursor.fetchall()]

def get_tag_by_id(tag_id):
    """Get a specific tag by ID"""
    db = get_db()
    cursor = db.execute('SELECT * FROM tags WHERE id = ?', (tag_id,))
    row = cursor.fetchone()
    return dict(row) if row else None

def create_tag(name, color):
    """Create a new tag and return its ID"""
    db = get_db()
    cursor = db.execute(
        'INSERT INTO tags (name, color) VALUES (?, ?)',
        (name, color)
    )
    db.commit()
    return cursor.lastrowid

def delete_tag(tag_id):
    """Delete a tag"""
    db = get_db()
    db.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
    db.commit()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add routes/api.py models/database.py tests/test_api.py
git commit -m "feat: implement tag management API endpoints"
```

---

## Task 5: Attachment Management API

**Files:**
- Modify: `routes/api.py`
- Modify: `models/database.py`
- Modify: `tests/test_api.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_api.py
import io

def test_upload_attachment_api(client):
    """Test uploading an attachment via API"""
    # Create a task first
    from models.database import create_task
    task_id = create_task('Test Task', 'For attachment test', 'medium')

    # Upload attachment
    file_content = b'Test file content'
    data = {
        'file': (io.BytesIO(file_content), 'test.txt')
    }

    response = client.post(f'/api/tasks/{task_id}/attachments',
                          data=data,
                          content_type='multipart/form-data')

    assert response.status_code == 200
    result = json.loads(response.data)
    assert result['success'] == True
    assert 'data' in result

def test_get_task_attachments_api(client):
    """Test getting task attachments via API"""
    from models.database import create_task, create_attachment

    task_id = create_task('Task with attachments', 'Test', 'medium')
    create_attachment(task_id, 'test.txt', 'uploads/test.txt', 100)

    response = client.get(f'/api/tasks/{task_id}/attachments')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert len(data['data']) >= 1

def test_delete_attachment_api(client):
    """Test deleting an attachment via API"""
    from models.database import create_task, create_attachment

    task_id = create_task('Task for deletion', 'Test', 'medium')
    attachment_id = create_attachment(task_id, 'delete.txt', 'uploads/delete.txt', 100)

    response = client.delete(f'/api/attachments/{attachment_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_api.py::test_upload_attachment_api tests/test_api.py::test_get_task_attachments_api tests/test_api.py::test_delete_attachment_api -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# routes/api.py - Add these endpoints
import os
import uuid
from werkzeug.utils import secure_filename

@api.route('/tasks/<int:task_id>/attachments', methods=['POST'])
def upload_attachment_api(task_id):
    """Upload an attachment to a task"""
    from models.database import get_task_by_id
    from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH

    # Check if task exists
    task = get_task_by_id(task_id)
    if not task:
        return jsonify({
            'success': False,
            'error': 'Task not found',
            'code': 'NOT_FOUND'
        }), 404

    # Check if file is present
    if 'file' not in request.files:
        return jsonify({
            'success': False,
            'error': 'No file provided',
            'code': 'VALIDATION_ERROR'
        }), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({
            'success': False,
            'error': 'No file selected',
            'code': 'VALIDATION_ERROR'
        }), 400

    # Check file extension
    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({
            'success': False,
            'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}',
            'code': 'INVALID_FILE_TYPE'
        }), 415

    # Generate unique filename
    unique_filename = f'{uuid.uuid4()}.{ext}'
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)

    # Save file
    file.save(file_path)
    file_size = os.path.getsize(file_path)

    # Save to database
    from models.database import create_attachment
    attachment_id = create_attachment(
        task_id=task_id,
        filename=filename,
        file_path=unique_filename,
        file_size=file_size
    )

    from models.database import get_attachment_by_id
    attachment = get_attachment_by_id(attachment_id)

    return jsonify({
        'success': True,
        'data': attachment,
        'message': 'Attachment uploaded successfully'
    })

@api.route('/tasks/<int:task_id>/attachments', methods=['GET'])
def get_task_attachments_api(task_id):
    """Get all attachments for a task"""
    from models.database import get_task_by_id, get_attachments_by_task

    task = get_task_by_id(task_id)
    if not task:
        return jsonify({
            'success': False,
            'error': 'Task not found',
            'code': 'NOT_FOUND'
        }), 404

    attachments = get_attachments_by_task(task_id)

    return jsonify({
        'success': True,
        'data': attachments
    })

@api.route('/attachments/<int:attachment_id>', methods=['DELETE'])
def delete_attachment_api(attachment_id):
    """Delete an attachment"""
    from models.database import get_attachment_by_id, delete_attachment

    attachment = get_attachment_by_id(attachment_id)
    if not attachment:
        return jsonify({
            'success': False,
            'error': 'Attachment not found',
            'code': 'NOT_FOUND'
        }), 404

    delete_attachment(attachment_id)

    return jsonify({
        'success': True,
        'message': 'Attachment deleted successfully'
    })

@api.route('/attachments/<int:attachment_id>/download', methods=['GET'])
def download_attachment_api(attachment_id):
    """Download an attachment"""
    from models.database import get_attachment_by_id
    from config import UPLOAD_FOLDER
    from flask import send_file

    attachment = get_attachment_by_id(attachment_id)
    if not attachment:
        return jsonify({
            'success': False,
            'error': 'Attachment not found',
            'code': 'NOT_FOUND'
        }), 404

    file_path = os.path.join(UPLOAD_FOLDER, attachment['file_path'])

    if not os.path.exists(file_path):
        return jsonify({
            'success': False,
            'error': 'File not found',
            'code': 'NOT_FOUND'
        }), 404

    return send_file(
        file_path,
        as_attachment=True,
        download_name=attachment['filename']
    )
```

```python
# models/database.py - Add these functions

def create_attachment(task_id, filename, file_path, file_size):
    """Create an attachment and return its ID"""
    db = get_db()
    now = datetime.datetime.now().isoformat()

    cursor = db.execute(
        '''INSERT INTO attachments (task_id, filename, file_path, file_size, uploaded_at)
           VALUES (?, ?, ?, ?, ?)''',
        (task_id, filename, file_path, file_size, now)
    )
    db.commit()
    return cursor.lastrowid

def get_attachment_by_id(attachment_id):
    """Get an attachment by ID"""
    db = get_db()
    cursor = db.execute('SELECT * FROM attachments WHERE id = ?', (attachment_id,))
    row = cursor.fetchone()
    return dict(row) if row else None

def get_attachments_by_task(task_id):
    """Get all attachments for a task"""
    db = get_db()
    cursor = db.execute(
        'SELECT * FROM attachments WHERE task_id = ? ORDER BY uploaded_at DESC',
        (task_id,)
    )
    return [dict(row) for row in cursor.fetchall()]

def delete_attachment(attachment_id):
    """Delete an attachment"""
    db = get_db()

    # Get attachment info first
    attachment = get_attachment_by_id(attachment_id)
    if not attachment:
        return False

    # Delete from database
    db.execute('DELETE FROM attachments WHERE id = ?', (attachment_id,))
    db.commit()

    # Delete file from filesystem
    from config import UPLOAD_FOLDER
    import os
    file_path = os.path.join(UPLOAD_FOLDER, attachment['file_path'])
    if os.path.exists(file_path):
        os.remove(file_path)

    return True
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add routes/api.py models/database.py tests/test_api.py
git commit -m "feat: implement attachment management API endpoints"
```

---

## Task 6: Statistics API

**Files:**
- Modify: `routes/api.py`
- Modify: `models/database.py`
- Modify: `tests/test_api.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_api.py
def test_get_stats_api(client):
    """Test getting statistics via API"""
    from models.database import create_task, create_task, update_task_status

    # Create test data
    create_task('Task 1', 'Test', 'high')
    create_task('Task 2', 'Test', 'medium')
    task_id = create_task('Task 3', 'Test', 'low')
    update_task_status(task_id, 'completed')

    response = client.get('/api/stats')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert data['data']['total'] >= 3
    assert data['data']['completed'] >= 1
    assert 'completion_rate' in data['data']
    assert 'by_priority' in data['data']
    assert 'by_tag' in data['data']
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_api.py::test_get_stats_api -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# routes/api.py - Add this endpoint

@api.route('/stats', methods=['GET'])
def get_stats_api():
    """Get task statistics"""
    from models.database import get_stats

    stats = get_stats()

    return jsonify({
        'success': True,
        'data': stats
    })
```

```python
# models/database.py - Add this function

def get_stats():
    """Get task statistics"""
    db = get_db()

    # Total tasks
    cursor = db.execute('SELECT COUNT(*) FROM tasks')
    total = cursor.fetchone()[0]

    # Completed tasks
    cursor = db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'completed'")
    completed = cursor.fetchone()[0]

    # Pending tasks
    pending = total - completed

    # Completion rate
    completion_rate = completed / total if total > 0 else 0

    # By priority
    cursor = db.execute('''
        SELECT priority, COUNT(*) as count
        FROM tasks
        GROUP BY priority
    ''')
    by_priority = {row['priority']: row['count'] for row in cursor.fetchall()}

    # By tag
    cursor = db.execute('''
        SELECT tag.id, tag.name, COUNT(*) as count
        FROM tags tag
        JOIN task_tags tt ON tag.id = tt.tag_id
        GROUP BY tag.id, tag.name
        ORDER BY count DESC
    ''')
    by_tag = [dict(row) for row in cursor.fetchall()]

    return {
        'total': total,
        'completed': completed,
        'pending': pending,
        'completion_rate': completion_rate,
        'by_priority': by_priority,
        'by_tag': by_tag
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add routes/api.py models/database.py tests/test_api.py
git commit -m "feat: implement statistics API endpoint"
```

---

## Task 7: Vue3 Frontend - Task List Component

**Files:**
- Modify: `templates/index.html`
- Modify: `static/css/style.css`

- [ ] **Step 1: Write the failing test**

```javascript
// Since this is frontend, we'll do manual testing instead
// But we'll create a comprehensive Vue component with all functionality
```

- [ ] **Step 2: Create Vue3 frontend**

```html
<!-- templates/index.html -->
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MyTodo - 个人任务管理</title>
    <link rel="stylesheet" href="/static/css/style.css">
    <script src="https://unpkg.com/vue@3/dist/vue.global.js"></script>
</head>
<body>
    <div id="app">
        <!-- 顶部导航栏 -->
        <div class="navbar">
            <div class="logo">📋 MyTodo</div>
            <div class="nav-stats">
                <span class="stat-badge">✓ {{ stats.completed }}/{{ stats.total }} 已完成</span>
            </div>
        </div>

        <!-- 工具栏 -->
        <div class="toolbar">
            <input
                type="text"
                class="search-input"
                v-model="searchQuery"
                placeholder="🔍 搜索任务..."
            />
            <button class="btn btn-secondary" @click="showFilterMenu = !showFilterMenu">
                🏷️ 筛选
            </button>
            <button class="btn btn-secondary" @click="showSortMenu = !showSortMenu">
                排序
            </button>
            <button class="btn btn-primary" @click="showTaskForm = true">
                ➕ 新建任务
            </button>
        </div>

        <!-- 筛选菜单 -->
        <div class="dropdown-menu" v-if="showFilterMenu">
            <div class="filter-group">
                <label>状态：</label>
                <select v-model="filters.status" @change="fetchTasks">
                    <option value="">全部</option>
                    <option value="pending">进行中</option>
                    <option value="completed">已完成</option>
                </select>
            </div>
            <div class="filter-group">
                <label>优先级：</label>
                <select v-model="filters.priority" @change="fetchTasks">
                    <option value="">全部</option>
                    <option value="high">高</option>
                    <option value="medium">中</option>
                    <option value="low">低</option>
                </select>
            </div>
            <div class="filter-group">
                <label>标签：</label>
                <select v-model="filters.tag_id" @change="fetchTasks">
                    <option value="">全部</option>
                    <option v-for="tag in tags" :key="tag.id" :value="tag.id">
                        {{ tag.name }}
                    </option>
                </select>
            </div>
        </div>

        <!-- 排序菜单 -->
        <div class="dropdown-menu" v-if="showSortMenu">
            <div class="sort-option" @click="sortBy('created_at')">按创建时间</div>
            <div class="sort-option" @click="sortBy('deadline')">按截止日期</div>
            <div class="sort-option" @click="sortBy('priority')">按优先级</div>
        </div>

        <!-- 统计卡片 -->
        <div class="stats-container">
            <div class="stat-card" style="background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);">
                <div class="stat-number">{{ stats.total }}</div>
                <div class="stat-label">总任务</div>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%);">
                <div class="stat-number">{{ stats.completed }}</div>
                <div class="stat-label">已完成</div>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);">
                <div class="stat-number">{{ stats.pending }}</div>
                <div class="stat-label">进行中</div>
            </div>
        </div>

        <!-- 标签筛选 -->
        <div class="tags-filter">
            <span class="tags-label">标签：</span>
            <span
                v-for="tag in tags"
                :key="tag.id"
                class="tag-chip"
                :style="{ backgroundColor: tag.color }"
                @click="filterByTag(tag.id)"
            >
                {{ tag.name }}
            </span>
        </div>

        <!-- 任务列表 -->
        <div class="tasks-container">
            <div class="tasks-header">
                <h2>任务列表</h2>
                <div class="task-count">{{ tasks.length }} 个任务</div>
            </div>

            <div class="task-list">
                <div
                    v-for="task in tasks"
                    :key="task.id"
                    class="task-card"
                    :class="{ 'completed': task.status === 'completed' }"
                    :style="{ borderLeftColor: getPriorityColor(task.priority) }"
                >
                    <div class="task-content">
                        <input
                            type="checkbox"
                            class="task-checkbox"
                            :checked="task.status === 'completed'"
                            @change="toggleTaskStatus(task)"
                        />
                        <div class="task-info">
                            <div class="task-title">{{ task.title }}</div>
                            <div class="task-meta">
                                <span class="task-priority" :style="{ color: getPriorityColor(task.priority) }">
                                    🎯 {{ getPriorityText(task.priority) }}
                                </span>
                                <span v-for="tag in task.tags" :key="tag.id" class="task-tag">
                                    🏷️ {{ tag.name }}
                                </span>
                                <span v-if="task.deadline" class="task-deadline">
                                    📅 {{ formatDate(task.deadline) }}
                                </span>
                                <span v-if="task.attachment_count > 0" class="task-attachments">
                                    📎 {{ task.attachment_count }}个附件
                                </span>
                            </div>
                        </div>
                        <div class="task-actions">
                            <button class="btn-icon" @click="editTask(task)">✏️</button>
                            <button class="btn-icon" @click="deleteTask(task)">🗑️</button>
                        </div>
                    </div>
                </div>

                <div v-if="tasks.length === 0" class="empty-state">
                    <p>暂无任务，点击"新建任务"开始使用</p>
                </div>
            </div>
        </div>

        <!-- 任务表单弹窗 -->
        <div class="modal-overlay" v-if="showTaskForm">
            <div class="modal">
                <div class="modal-header">
                    <h2>{{ isEditing ? '编辑任务' : '新建任务' }}</h2>
                    <button class="btn-close" @click="closeTaskForm">×</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>标题 *</label>
                        <input
                            type="text"
                            v-model="taskForm.title"
                            placeholder="输入任务标题"
                            class="form-input"
                        />
                    </div>
                    <div class="form-group">
                        <label>描述</label>
                        <textarea
                            v-model="taskForm.description"
                            placeholder="输入任务描述（可选）"
                            class="form-textarea"
                        ></textarea>
                    </div>
                    <div class="form-group">
                        <label>优先级 *</label>
                        <select v-model="taskForm.priority" class="form-select">
                            <option value="high">高</option>
                            <option value="medium">中</option>
                            <option value="low">低</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>截止日期</label>
                        <input
                            type="date"
                            v-model="taskForm.deadline"
                            class="form-input"
                        />
                    </div>
                    <div class="form-group">
                        <label>标签</label>
                        <div class="tags-select">
                            <label v-for="tag in tags" :key="tag.id" class="tag-option">
                                <input
                                    type="checkbox"
                                    :value="tag.id"
                                    v-model="taskForm.tags"
                                />
                                <span class="tag-option-label" :style="{ backgroundColor: tag.color }">
                                    {{ tag.name }}
                                </span>
                            </label>
                        </div>
                    </div>
                    <div class="form-group" v-if="isEditing && currentTask && currentTask.attachments">
                        <label>附件</label>
                        <div class="attachments-list">
                            <div
                                v-for="attachment in currentTask.attachments"
                                :key="attachment.id"
                                class="attachment-item"
                            >
                                <span>{{ attachment.filename }}</span>
                                <button class="btn-icon" @click="deleteAttachment(attachment.id)">🗑️</button>
                            </div>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>上传附件</label>
                        <input
                            type="file"
                            @change="handleFileUpload"
                            multiple
                            class="form-input"
                        />
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-secondary" @click="closeTaskForm">取消</button>
                    <button class="btn btn-primary" @click="saveTask">保存</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        const { createApp } = Vue;

        createApp({
            data() {
                return {
                    tasks: [],
                    tags: [],
                    stats: {
                        total: 0,
                        completed: 0,
                        pending: 0,
                        completion_rate: 0
                    },
                    showTaskForm: false,
                    isEditing: false,
                    currentTask: null,
                    taskForm: {
                        title: '',
                        description: '',
                        priority: 'medium',
                        deadline: '',
                        tags: []
                    },
                    filters: {
                        status: '',
                        priority: '',
                        tag_id: ''
                    },
                    searchQuery: '',
                    sortBy: 'created_at',
                    sortOrder: 'desc',
                    showFilterMenu: false,
                    showSortMenu: false,
                    uploadingFiles: []
                };
            },
            mounted() {
                this.fetchTasks();
                this.fetchTags();
                this.fetchStats();
            },
            methods: {
                async fetchTasks() {
                    try {
                        const params = new URLSearchParams();
                        if (this.filters.status) params.append('status', this.filters.status);
                        if (this.filters.priority) params.append('priority', this.filters.priority);
                        if (this.filters.tag_id) params.append('tag_id', this.filters.tag_id);
                        if (this.searchQuery) params.append('search', this.searchQuery);
                        params.append('sort_by', this.sortBy);
                        params.append('order', this.sortOrder);

                        const response = await fetch(`/api/tasks?${params}`);
                        const result = await response.json();

                        if (result.success) {
                            this.tasks = result.data;
                        }
                    } catch (error) {
                        console.error('Error fetching tasks:', error);
                    }
                },
                async fetchTags() {
                    try {
                        const response = await fetch('/api/tags');
                        const result = await response.json();

                        if (result.success) {
                            this.tags = result.data;
                        }
                    } catch (error) {
                        console.error('Error fetching tags:', error);
                    }
                },
                async fetchStats() {
                    try {
                        const response = await fetch('/api/stats');
                        const result = await response.json();

                        if (result.success) {
                            this.stats = result.data;
                        }
                    } catch (error) {
                        console.error('Error fetching stats:', error);
                    }
                },
                async saveTask() {
                    if (!this.taskForm.title) {
                        alert('请输入任务标题');
                        return;
                    }

                    try {
                        const url = this.isEditing
                            ? `/api/tasks/${this.currentTask.id}`
                            : '/api/tasks';
                        const method = this.isEditing ? 'PUT' : 'POST';

                        const response = await fetch(url, {
                            method: method,
                            headers: {
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify({
                                title: this.taskForm.title,
                                description: this.taskForm.description,
                                priority: this.taskForm.priority,
                                deadline: this.taskForm.deadline,
                                tags: this.taskForm.tags
                            })
                        });

                        const result = await response.json();

                        if (result.success) {
                            // Upload attachments if any
                            if (this.uploadingFiles.length > 0) {
                                const taskId = this.isEditing
                                    ? this.currentTask.id
                                    : result.data.id;

                                await this.uploadAttachments(taskId);
                            }

                            this.closeTaskForm();
                            this.fetchTasks();
                            this.fetchStats();
                        } else {
                            alert(result.error || '保存失败');
                        }
                    } catch (error) {
                        console.error('Error saving task:', error);
                        alert('保存失败');
                    }
                },
                async toggleTaskStatus(task) {
                    const newStatus = task.status === 'completed' ? 'pending' : 'completed';

                    try {
                        const response = await fetch(`/api/tasks/${task.id}/status`, {
                            method: 'PATCH',
                            headers: {
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify({
                                status: newStatus
                            })
                        });

                        const result = await response.json();

                        if (result.success) {
                            task.status = newStatus;
                            this.fetchStats();
                        } else {
                            alert(result.error || '更新失败');
                        }
                    } catch (error) {
                        console.error('Error updating task status:', error);
                        alert('更新失败');
                    }
                },
                async deleteTask(task) {
                    if (!confirm('确定要删除这个任务吗？')) {
                        return;
                    }

                    try {
                        const response = await fetch(`/api/tasks/${task.id}`, {
                            method: 'DELETE'
                        });

                        const result = await response.json();

                        if (result.success) {
                            this.fetchTasks();
                            this.fetchStats();
                        } else {
                            alert(result.error || '删除失败');
                        }
                    } catch (error) {
                        console.error('Error deleting task:', error);
                        alert('删除失败');
                    }
                },
                editTask(task) {
                    this.isEditing = true;
                    this.currentTask = task;
                    this.taskForm = {
                        title: task.title,
                        description: task.description || '',
                        priority: task.priority,
                        deadline: task.deadline || '',
                        tags: task.tags.map(tag => tag.id)
                    };
                    this.showTaskForm = true;
                },
                closeTaskForm() {
                    this.showTaskForm = false;
                    this.isEditing = false;
                    this.currentTask = null;
                    this.taskForm = {
                        title: '',
                        description: '',
                        priority: 'medium',
                        deadline: '',
                        tags: []
                    };
                    this.uploadingFiles = [];
                },
                handleFileUpload(event) {
                    this.uploadingFiles = Array.from(event.target.files);
                },
                async uploadAttachments(taskId) {
                    for (const file of this.uploadingFiles) {
                        const formData = new FormData();
                        formData.append('file', file);

                        try {
                            const response = await fetch(`/api/tasks/${taskId}/attachments`, {
                                method: 'POST',
                                body: formData
                            });

                            const result = await response.json();

                            if (!result.success) {
                                console.error('Error uploading file:', result.error);
                            }
                        } catch (error) {
                            console.error('Error uploading file:', error);
                        }
                    }
                },
                async deleteAttachment(attachmentId) {
                    if (!confirm('确定要删除这个附件吗？')) {
                        return;
                    }

                    try {
                        const response = await fetch(`/api/attachments/${attachmentId}`, {
                            method: 'DELETE'
                        });

                        const result = await response.json();

                        if (result.success) {
                            this.fetchTasks();
                        } else {
                            alert(result.error || '删除失败');
                        }
                    } catch (error) {
                        console.error('Error deleting attachment:', error);
                        alert('删除失败');
                    }
                },
                filterByTag(tagId) {
                    this.filters.tag_id = this.filters.tag_id === tagId ? '' : tagId;
                    this.fetchTasks();
                },
                sortBy(field) {
                    if (this.sortBy === field) {
                        this.sortOrder = this.sortOrder === 'asc' ? 'desc' : 'asc';
                    } else {
                        this.sortBy = field;
                        this.sortOrder = 'desc';
                    }
                    this.showSortMenu = false;
                    this.fetchTasks();
                },
                getPriorityColor(priority) {
                    const colors = {
                        high: '#e53e3e',
                        medium: '#ecc94b',
                        low: '#48bb78'
                    };
                    return colors[priority] || '#ccc';
                },
                getPriorityText(priority) {
                    const texts = {
                        high: '高',
                        medium: '中',
                        low: '低'
                    };
                    return texts[priority] || priority;
                },
                formatDate(dateString) {
                    if (!dateString) return '';
                    const date = new Date(dateString);
                    return date.toLocaleDateString('zh-CN');
                }
            }
        }).mount('#app');
    </script>
</body>
</html>
```

```css
/* static/css/style.css - Complete styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background: #f8f9fa;
    color: #333;
    line-height: 1.6;
}

#app {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

/* Navigation Bar */
.navbar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 20px 30px;
    color: white;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-radius: 10px 10px 0 0;
    margin-bottom: 20px;
}

.logo {
    font-size: 28px;
    font-weight: bold;
}

.nav-stats {
    display: flex;
    align-items: center;
    gap: 15px;
}

.stat-badge {
    background: rgba(255, 255, 255, 0.2);
    padding: 8px 20px;
    border-radius: 20px;
    font-size: 14px;
    backdrop-filter: blur(10px);
}

/* Toolbar */
.toolbar {
    display: flex;
    gap: 10px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}

.search-input {
    flex: 1;
    min-width: 200px;
    padding: 12px 20px;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    font-size: 14px;
    transition: all 0.3s;
}

.search-input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* Buttons */
.btn {
    padding: 12px 24px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s;
}

.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
    background: white;
    color: #333;
    border: 1px solid #e0e0e0;
}

.btn-secondary:hover {
    background: #f8f9fa;
}

.btn-icon {
    background: none;
    border: none;
    cursor: pointer;
    font-size: 16px;
    padding: 8px;
    border-radius: 6px;
    transition: all 0.2s;
}

.btn-icon:hover {
    background: #f0f0f0;
}

.btn-close {
    background: none;
    border: none;
    font-size: 32px;
    cursor: pointer;
    color: #999;
    line-height: 1;
}

.btn-close:hover {
    color: #333;
}

/* Dropdown Menus */
.dropdown-menu {
    background: white;
    border-radius: 10px;
    padding: 15px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    margin-bottom: 20px;
}

.filter-group {
    margin-bottom: 15px;
}

.filter-group:last-child {
    margin-bottom: 0;
}

.filter-group label {
    display: block;
    margin-bottom: 8px;
    font-weight: 600;
    color: #666;
}

.filter-group select {
    width: 100%;
    padding: 10px 15px;
    border: 1px solid #e0e0e0;
    border-radius: 6px;
    font-size: 14px;
}

.sort-option {
    padding: 12px 15px;
    cursor: pointer;
    border-radius: 6px;
    transition: all 0.2s;
}

.sort-option:hover {
    background: #f0f0f0;
}

/* Stats Container */
.stats-container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 15px;
    margin-bottom: 20px;
}

.stat-card {
    padding: 20px;
    border-radius: 10px;
    color: white;
    text-align: center;
}

.stat-number {
    font-size: 36px;
    font-weight: bold;
    margin-bottom: 5px;
}

.stat-label {
    font-size: 14px;
    opacity: 0.9;
}

/* Tags Filter */
.tags-filter {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}

.tags-label {
    color: #666;
    font-weight: 600;
}

.tag-chip {
    padding: 6px 15px;
    border-radius: 20px;
    color: white;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.2s;
}

.tag-chip:hover {
    transform: scale(1.05);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

/* Tasks Container */
.tasks-container {
    background: white;
    border-radius: 10px;
    padding: 25px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.tasks-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.tasks-header h2 {
    font-size: 22px;
    color: #333;
}

.task-count {
    color: #666;
    font-size: 14px;
}

/* Task List */
.task-list {
    display: flex;
    flex-direction: column;
    gap: 15px;
}

.task-card {
    background: white;
    padding: 18px;
    border-radius: 8px;
    border-left: 4px solid #667eea;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    transition: all 0.3s;
}

.task-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.task-card.completed {
    opacity: 0.6;
}

.task-card.completed .task-title {
    text-decoration: line-through;
}

.task-content {
    display: flex;
    align-items: center;
    gap: 15px;
}

.task-checkbox {
    width: 22px;
    height: 22px;
    cursor: pointer;
}

.task-info {
    flex: 1;
}

.task-title {
    font-size: 18px;
    font-weight: 600;
    color: #333;
    margin-bottom: 8px;
}

.task-meta {
    display: flex;
    gap: 15px;
    font-size: 13px;
    color: #666;
    flex-wrap: wrap;
    align-items: center;
}

.task-priority,
.task-tag,
.task-deadline,
.task-attachments {
    display: inline-flex;
    align-items: center;
    gap: 5px;
}

.task-actions {
    display: flex;
    gap: 5px;
}

/* Empty State */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #999;
}

.empty-state p {
    font-size: 16px;
}

/* Modal */
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.modal {
    background: white;
    border-radius: 12px;
    width: 90%;
    max-width: 600px;
    max-height: 90vh;
    overflow-y: auto;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 25px;
    border-bottom: 1px solid #e0e0e0;
}

.modal-header h2 {
    font-size: 20px;
    color: #333;
}

.modal-body {
    padding: 25px;
}

.modal-footer {
    padding: 20px 25px;
    border-top: 1px solid #e0e0e0;
    display: flex;
    justify-content: flex-end;
    gap: 10px;
}

/* Form */
.form-group {
    margin-bottom: 20px;
}

.form-group:last-child {
    margin-bottom: 0;
}

.form-group label {
    display: block;
    margin-bottom: 8px;
    font-weight: 600;
    color: #333;
}

.form-input,
.form-textarea,
.form-select {
    width: 100%;
    padding: 12px 15px;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    font-size: 14px;
    transition: all 0.3s;
}

.form-input:focus,
.form-textarea:focus,
.form-select:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-textarea {
    resize: vertical;
    min-height: 100px;
}

/* Tags Select */
.tags-select {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.tag-option {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
}

.tag-option-label {
    padding: 8px 15px;
    border-radius: 20px;
    color: white;
    font-size: 13px;
    display: inline-block;
}

/* Attachments */
.attachments-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.attachment-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 15px;
    background: #f8f9fa;
    border-radius: 6px;
}

/* Responsive */
@media (max-width: 768px) {
    .navbar {
        flex-direction: column;
        gap: 15px;
        text-align: center;
    }

    .toolbar {
        flex-direction: column;
    }

    .search-input {
        width: 100%;
    }

    .task-content {
        flex-direction: column;
        align-items: flex-start;
    }

    .task-actions {
        width: 100%;
        justify-content: flex-end;
    }
}
```

- [ ] **Step 3: Test the frontend manually**

Run: `python app.py`
Open: `http://localhost:5000`
Verify: All UI components are displayed correctly

- [ ] **Step 4: Commit**

```bash
git add templates/index.html static/css/style.css
git commit -m "feat: implement complete Vue3 frontend with task management UI"
```

---

## Task 8: Cross-Platform Testing

**Files:**
- Modify: `config.py` (if needed)
- Test on both Windows and Linux

- [ ] **Step 1: Test on Windows**

Run: `start.bat`
Verify: Application starts and runs correctly

- [ ] **Step 2: Test file paths on Windows**

- Create a task with attachment
- Verify file is uploaded correctly
- Verify file can be downloaded
- Verify database operations work

- [ ] **Step 3: Test on Linux (if available)**

Run: `./start.sh`
Verify: Application starts and runs correctly

- [ ] **Step 4: Test file paths on Linux**

- Create a task with attachment
- Verify file is uploaded correctly
- Verify file can be downloaded
- Verify database operations work

- [ ] **Step 5: Add error handling for path issues**

```python
# config.py - Add path validation
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATABASE = os.environ.get('DATABASE', str(BASE_DIR / 'todo.db'))
UPLOAD_FOLDER = str(BASE_DIR / 'static' / 'uploads')

# Ensure directories exist
UPLOAD_FOLDER_PATH = Path(UPLOAD_FOLDER)
UPLOAD_FOLDER_PATH.mkdir(parents=True, exist_ok=True)

# Validate database directory
DATABASE_PATH = Path(DATABASE)
if DATABASE_PATH.parent != BASE_DIR and not DATABASE_PATH.parent.exists():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {
    'pdf', 'doc', 'docx', 'txt', 'md',
    'xls', 'xlsx', 'csv',
    'jpg', 'jpeg', 'png', 'gif', 'webp',
    'zip', 'rar', '7z'
}
PORT = 5000
```

- [ ] **Step 6: Run all tests**

Run: `pytest tests/ -v`
Expected: All tests pass

- [ ] **Step 7: Commit**

```bash
git add config.py
git commit -m "feat: add cross-platform path handling and validation"
```

---

## Task 9: Final Integration and Testing

**Files:**
- Test entire application
- Update documentation
- Final cleanup

- [ ] **Step 1: Run full test suite**

Run: `pytest tests/ -v --cov=. --cov-report=html`
Verify: All tests pass, check coverage

- [ ] **Step 2: Manual testing checklist**

- [ ] Create a new task with all fields
- [ ] Edit an existing task
- [ ] Delete a task
- [ ] Toggle task completion status
- [ ] Search for tasks
- [ ] Filter by status
- [ ] Filter by priority
- [ ] Filter by tag
- [ ] Sort by deadline
- [ ] Sort by priority
- [ ] Upload an attachment
- [ ] Download an attachment
- [ ] Delete an attachment
- [ ] Create a new tag
- [ ] View statistics
- [ ] Verify data persistence after restart

- [ ] **Step 3: Update README.md**

```markdown
# MyTodo - 个人任务管理系统

一个简洁、美观的个人待办事项管理系统。

## 功能特性

- ✅ 任务增删改查
- 🎯 优先级管理（高/中/低）
- 🏷️ 任务标签分类
- 📅 截止日期设置
- 📎 附件上传和下载
- 🔍 任务搜索
- 🔎 多维度筛选和排序
- 📊 任务统计

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动应用

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

### 访问应用

打开浏览器访问: http://localhost:5000

## 技术栈

- **后端**: Flask (Python 3.8+)
- **前端**: Vue 3 (CDN)
- **数据库**: SQLite3
- **样式**: 原生CSS3

## 项目结构

```
todolist/
├── app.py                      # Flask应用入口
├── config.py                   # 配置文件
├── requirements.txt            # Python依赖
├── start.bat                   # Windows启动脚本
├── start.sh                    # Linux启动脚本
├── static/
│   ├── css/style.css          # 样式文件
│   └── uploads/                # 附件存储
├── templates/
│   └── index.html             # Vue3应用模板
├── models/
│   └── database.py            # 数据库操作
├── routes/
│   ├── api.py                 # API路由
│   └── main.py                # 页面路由
└── tests/
    ├── test_api.py            # API测试
    └── test_db.py             # 数据库测试
```

## 测试

运行测试:
```bash
pytest tests/ -v
```

## 开发

本项目采用 TDD (Test-Driven Development) 方法开发。

## 许可证

MIT
```

- [ ] **Step 4: Run linting and type checking (if applicable)**

Run: `python -m pytest --flake8` (if flake8 is installed)

- [ ] **Step 5: Final commit**

```bash
git add README.md
git commit -m "docs: add README with usage instructions"
```

---

## Summary

This implementation plan builds a complete todo management system following TDD principles:

✅ **Database setup** with all tables and relationships
✅ **Task management API** (CRUD + status toggle)
✅ **Tag management API** (create, list, delete)
✅ **Attachment management API** (upload, list, delete, download)
✅ **Statistics API** (task counts, completion rate, breakdowns)
✅ **Vue3 frontend** with modern, clean UI
✅ **Cross-platform compatibility** (Windows/Linux)
✅ **Comprehensive testing** (API tests, database tests)
✅ **Complete documentation**

The plan follows the red-green-refactor cycle with each task:
1. Write failing test
2. Run test to confirm failure
3. Write minimal implementation
4. Run test to confirm success
5. Commit

All code is complete, with no placeholders, and includes proper error handling, validation, and user feedback.
