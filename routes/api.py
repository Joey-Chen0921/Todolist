from flask import Blueprint, request, jsonify
from models.database import (
    create_task, get_tasks, get_task_by_id,
    update_task, delete_task, update_task_status,
    get_all_tags, get_tag_by_id, create_tag, delete_tag,
    create_attachment, get_attachment_by_id, get_attachments_by_task, delete_attachment,
    get_stats, get_setting, update_setting
)
import os
import uuid
from werkzeug.utils import secure_filename
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH

api = Blueprint('api', __name__)

# Task Management APIs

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

# Tag Management APIs

@api.route('/tags', methods=['GET'])
def get_tags_api():
    """Get all tags"""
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

# Attachment Management APIs

@api.route('/tasks/<int:task_id>/attachments', methods=['POST'])
def upload_attachment_api(task_id):
    """Upload an attachment to a task"""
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
    filename = secure_filename(file.filename or '')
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
    attachment_id = create_attachment(
        task_id=task_id,
        filename=filename,
        file_path=unique_filename,
        file_size=file_size
    )

    attachment = get_attachment_by_id(attachment_id)

    return jsonify({
        'success': True,
        'data': attachment,
        'message': 'Attachment uploaded successfully'
    })

@api.route('/tasks/<int:task_id>/attachments', methods=['GET'])
def get_task_attachments_api(task_id):
    """Get all attachments for a task"""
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

@api.route('/attachments/<int:attachment_id>/preview', methods=['GET'])
def preview_attachment_api(attachment_id):
    """Preview an attachment inline (for images, PDFs, text files)"""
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

    ext = attachment['filename'].rsplit('.', 1)[1].lower() if '.' in attachment['filename'] else ''

    # MIME type mapping for inline preview
    mime_types = {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
        'gif': 'image/gif',
        'webp': 'image/webp',
        'pdf': 'application/pdf',
        'txt': 'text/plain',
        'md': 'text/plain',
        'csv': 'text/csv',
    }

    mime_type = mime_types.get(ext)

    if mime_type and mime_type.startswith('image'):
        return send_file(file_path, mimetype=mime_type)
    elif ext in ['txt', 'md', 'csv']:
        return send_file(file_path, mimetype='text/plain; charset=utf-8')
    elif ext == 'pdf':
        return send_file(file_path, mimetype='application/pdf')
    else:
        # For unsupported preview types, return file info as JSON
        return jsonify({
            'success': True,
            'data': {
                'filename': attachment['filename'],
                'file_size': attachment['file_size'],
                'previewable': False,
                'download_url': f'/attachments/{attachment_id}/download'
            }
        })

# Statistics API

@api.route('/stats', methods=['GET'])
def get_stats_api():
    """Get task statistics"""
    stats = get_stats()

    return jsonify({
        'success': True,
        'data': stats
    })

# Settings API

@api.route('/settings', methods=['GET'])
def get_settings_api():
    """Get all settings"""
    settings = {
        'app_name': get_setting('app_name') or 'MyTodo',
    }

    return jsonify({
        'success': True,
        'data': settings
    })

@api.route('/settings', methods=['PUT'])
def update_settings_api():
    """Update settings"""
    data = request.get_json()

    if not data:
        return jsonify({
            'success': False,
            'error': 'No data provided',
            'code': 'VALIDATION_ERROR'
        }), 400

    if 'app_name' in data:
        app_name = data['app_name'].strip()
        if not app_name:
            return jsonify({
                'success': False,
                'error': 'App name cannot be empty',
                'code': 'VALIDATION_ERROR'
            }), 400
        update_setting('app_name', app_name)

    return jsonify({
        'success': True,
        'data': {
            'app_name': get_setting('app_name') or 'MyTodo',
        },
        'message': 'Settings updated successfully'
    })
