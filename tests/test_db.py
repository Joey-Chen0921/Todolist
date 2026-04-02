import os
import pytest
import tempfile
from app import app

@pytest.fixture
def db():
    """Create a temporary database for testing"""
    app.config['TESTING'] = True
    db_fd, db_path = tempfile.mkstemp()
    app.config['DATABASE'] = db_path
    os.close(db_fd)

    with app.app_context():
        from models.database import init_db
        init_db()
        from models.database import get_db
        db = get_db()
        yield db

    # Clean up
    os.unlink(db_path)

@pytest.fixture
def client(db):
    """Create a test client with database initialized"""
    with app.test_client() as client:
        yield client

def test_app_starts(client):
    """Test that Flask application starts successfully"""
    response = client.get('/')
    assert response.status_code == 200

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
    from models.database import create_task, get_tasks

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
