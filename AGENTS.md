# AGENTS.md - Codebase Guidelines for This Repository

## Project Overview
Flask + Vue3 todo list application with SQLite database. Supports task CRUD, priorities, tags, attachments, search/filter/sort, and statistics.

## Directory Structure
```
app.py              # Flask application entry point
config.py           # Configuration constants
models/database.py  # Database layer (SQLite operations)
routes/api.py       # REST API endpoints (Blueprint)
tests/              # Test files
static/             # CSS, uploads, frontend assets
templates/index.html # Vue3 SPA template
```

## Build / Lint / Test Commands

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run All Tests
```bash
pytest tests/ -v
```

### Run a Single Test File
```bash
pytest tests/test_api.py -v
pytest tests/test_db.py -v
```

### Run a Single Test Function
```bash
pytest tests/test_api.py::test_create_task -v
pytest tests/test_db.py::test_database_initialization -v
```

### Run Tests Matching a Keyword
```bash
pytest tests/ -k "task" -v
```

### Start the Application
```bash
python app.py
# or use start.bat (Windows) / start.sh (Linux)
```

## Code Style Guidelines

### Imports
- Standard library imports first, then third-party, then local
- Group imports: stdlib → third-party → local modules
- Use explicit imports from modules (e.g., `from flask import Flask, g`)
- Local imports within functions are acceptable for avoiding circular dependencies

### Naming Conventions
- **Functions/variables**: `snake_case` (e.g., `get_task_by_id`, `task_id`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `DATABASE`, `UPLOAD_FOLDER`)
- **Files/Modules**: `snake_case.py` (e.g., `database.py`, `test_api.py`)
- **API routes**: kebab-style in URLs, snake_case in Python (e.g., `/api/tasks/<int:task_id>`)

### Formatting
- 4-space indentation (no tabs)
- No strict line length enforcement, but aim for reasonable line lengths
- Use triple quotes for docstrings on functions
- Inline comments for complex logic, not obvious statements

### Types
- No type hints currently used; add them when modifying existing code
- SQLite uses `sqlite3.Row` with `dict(row)` conversion for results
- API responses follow consistent JSON structure: `{success: bool, data: ..., error: ..., code: ...}`

### Error Handling
- API endpoints return consistent error format with `success`, `error`, and `code` fields
- HTTP status codes: 400 (validation), 404 (not found), 415 (invalid file type)
- Use parameterized queries (`?` placeholders) for all SQL - never string interpolation
- Database operations use transactions with explicit `db.commit()`
- File operations check existence before deletion

### Database Patterns
- Use Flask's `g` object for thread-safe database connections
- All DB functions call `get_db()` to get the current request's connection
- `close_db()` is called via `@app.teardown_appcontext` after each request
- Use `CREATE TABLE IF NOT EXISTS` for idempotent initialization
- Foreign keys enabled via `PRAGMA foreign_keys = ON`

### API Response Format
Success:
```python
jsonify({'success': True, 'data': result, 'message': '...'})
```

Error:
```python
jsonify({'success': False, 'error': 'message', 'code': 'ERROR_CODE'}), status_code
```

### Testing Patterns
- Use `@pytest.fixture` for shared setup (client, db)
- Use temporary databases via `tempfile.mkstemp()` for test isolation
- Test client from `app.test_client()` for API tests
- Clean up temp files in fixture teardown with `os.unlink()`
- Assertions check `response.status_code` and parsed JSON data

### Configuration
- Environment variables override defaults (e.g., `DATABASE` env var)
- `config.py` contains all constants: paths, limits, allowed file types
- Max file upload: 10MB (`MAX_CONTENT_LENGTH`)
- Allowed extensions: documents, images, archives

### Vue3 Frontend
- Uses CDN-based Vue3 (no build step)
- All logic in `templates/index.html`
- Styles in `static/css/style.css`
- Fetch API for all backend communication
- Responsive design with CSS Grid/Flexbox
