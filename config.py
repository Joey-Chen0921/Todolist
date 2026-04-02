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
