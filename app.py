from flask import Flask, render_template
from config import DATABASE, UPLOAD_FOLDER
from pathlib import Path
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
app.jinja_env.block_start_string = '<%'
app.jinja_env.block_end_string = '%>'
app.jinja_env.variable_start_string = '<@'
app.jinja_env.variable_end_string = '@>'
app.jinja_env.comment_start_string = '<#'
app.jinja_env.comment_end_string = '#>'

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
    import argparse
    parser = argparse.ArgumentParser(description='MyTodo - 个人任务管理系统')
    parser.add_argument('--port', type=int, default=5000, help='端口号 (默认: 5000)')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='监听地址 (默认: 0.0.0.0)')
    parser.add_argument('--no-debug', action='store_true', help='关闭调试模式')
    args = parser.parse_args()

    app.run(host=args.host, port=args.port, debug=not args.no_debug)
