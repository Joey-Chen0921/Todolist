import sqlite3
import os
from pathlib import Path
from flask import current_app, g
import datetime
from config import UPLOAD_FOLDER

def get_db():
    """Get database connection - thread-safe version"""
    if 'db' not in g:
        db = sqlite3.connect(current_app.config['DATABASE'])
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        g.db = db
    return g.db

def close_db(exception=None):
    """Close database connection"""
    db = g.pop('db', None)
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

    # Create settings table
    db.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    ''')

    # Insert default settings
    default_settings = [
        ('app_name', 'MyTodo'),
    ]

    for key, value in default_settings:
        try:
            db.execute('INSERT INTO settings (key, value) VALUES (?, ?)', (key, value))
        except sqlite3.IntegrityError:
            pass  # Setting already exists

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
    file_path = os.path.join(UPLOAD_FOLDER, attachment['file_path'])
    if os.path.exists(file_path):
        os.remove(file_path)

    return True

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

def get_setting(key):
    """Get a setting value by key"""
    db = get_db()
    cursor = db.execute('SELECT value FROM settings WHERE key = ?', (key,))
    row = cursor.fetchone()
    return row['value'] if row else None

def update_setting(key, value):
    """Update or insert a setting"""
    db = get_db()
    db.execute(
        '''INSERT INTO settings (key, value) VALUES (?, ?)
           ON CONFLICT(key) DO UPDATE SET value = ?''',
        (key, value, value)
    )
    db.commit()
