import pytest
import json
import tempfile
import io
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    db_fd, db_path = tempfile.mkstemp()
    app.config['DATABASE'] = db_path

    import os
    os.close(db_fd)

    with app.app_context():
        from models.database import init_db
        init_db()

    with app.test_client() as test_client:
        yield test_client

    os.unlink(db_path)

def test_health_check(client):
    response = client.get('/api/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'ok'

def test_create_task(client):
    response = client.post('/api/tasks',
                           json={
                               'title': 'Test Task',
                               'priority': 'high'
                           })
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True

def test_get_tasks(client):
    response = client.get('/api/tasks')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True

def test_get_tags(client):
    response = client.get('/api/tags')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert len(data['data']) >= 3

def test_get_stats(client):
    response = client.get('/api/stats')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True

def test_update_task(client):
    response = client.post('/api/tasks', json={'title': 'Original Title', 'priority': 'low'})
    task_id = json.loads(response.data)['data']['id']

    response = client.put(f'/api/tasks/{task_id}', json={'title': 'Updated Title', 'priority': 'high'})
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert data['data']['title'] == 'Updated Title'
    assert data['data']['priority'] == 'high'

def test_update_task_not_found(client):
    response = client.put('/api/tasks/99999', json={'title': 'Test'})
    assert response.status_code == 404

def test_delete_task(client):
    response = client.post('/api/tasks', json={'title': 'To Delete'})
    task_id = json.loads(response.data)['data']['id']

    response = client.delete(f'/api/tasks/{task_id}')
    assert response.status_code == 200
    assert json.loads(response.data)['success'] == True

    response = client.get(f'/api/tasks/{task_id}')
    assert response.status_code == 404

def test_delete_task_not_found(client):
    response = client.delete('/api/tasks/99999')
    assert response.status_code == 404

def test_update_task_status(client):
    response = client.post('/api/tasks', json={'title': 'Status Test'})
    task_id = json.loads(response.data)['data']['id']

    response = client.patch(f'/api/tasks/{task_id}/status', json={'status': 'completed'})
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['status'] == 'completed'

def test_update_task_status_invalid(client):
    response = client.post('/api/tasks', json={'title': 'Invalid Status Test'})
    task_id = json.loads(response.data)['data']['id']

    response = client.patch(f'/api/tasks/{task_id}/status', json={'status': 'invalid'})
    assert response.status_code == 400

def test_create_task_without_title(client):
    response = client.post('/api/tasks', json={'priority': 'high'})
    assert response.status_code == 400
    assert json.loads(response.data)['success'] == False

def test_upload_attachment(client):
    import tempfile
    response = client.post('/api/tasks', json={'title': 'Attachment Test'})
    task_id = json.loads(response.data)['data']['id']

    data = {'file': (io.BytesIO(b'test file content'), 'test.txt')}
    response = client.post(f'/api/tasks/{task_id}/attachments',
                           data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert data['data']['filename'] == 'test.txt'

def test_upload_attachment_invalid_type(client):
    response = client.post('/api/tasks', json={'title': 'Invalid Attachment Test'})
    task_id = json.loads(response.data)['data']['id']

    data = {'file': (io.BytesIO(b'test content'), 'test.exe')}
    response = client.post(f'/api/tasks/{task_id}/attachments',
                           data=data, content_type='multipart/form-data')
    assert response.status_code == 415

def test_upload_attachment_no_file(client):
    response = client.post('/api/tasks', json={'title': 'No File Test'})
    task_id = json.loads(response.data)['data']['id']

    response = client.post(f'/api/tasks/{task_id}/attachments')
    assert response.status_code == 400

def test_upload_attachment_task_not_found(client):
    data = {'file': (io.BytesIO(b'test content'), 'test.txt')}
    response = client.post('/api/tasks/99999/attachments',
                           data=data, content_type='multipart/form-data')
    assert response.status_code == 404

def test_create_tag(client):
    response = client.post('/api/tags', json={'name': '测试标签', 'color': '#ff0000'})
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] == True
    assert data['data']['name'] == '测试标签'

def test_create_tag_duplicate(client):
    client.post('/api/tags', json={'name': '重复标签', 'color': '#ff0000'})
    response = client.post('/api/tags', json={'name': '重复标签', 'color': '#00ff00'})
    assert response.status_code == 400

def test_create_tag_missing_fields(client):
    response = client.post('/api/tags', json={'name': 'No Color'})
    assert response.status_code == 400

def test_delete_tag(client):
    response = client.post('/api/tags', json={'name': 'ToDelete', 'color': '#0000ff'})
    tag_id = json.loads(response.data)['data']['id']

    response = client.delete(f'/api/tags/{tag_id}')
    assert response.status_code == 200
    assert json.loads(response.data)['success'] == True

def test_delete_tag_not_found(client):
    response = client.delete('/api/tags/99999')
    assert response.status_code == 404

def test_filter_tasks_by_status(client):
    client.post('/api/tasks', json={'title': 'Pending Task'})
    client.post('/api/tasks', json={'title': 'Completed Task'})

    response = client.get('/api/tasks?status=pending')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert all(t['status'] == 'pending' for t in data['data'])

def test_filter_tasks_by_priority(client):
    client.post('/api/tasks', json={'title': 'High Task', 'priority': 'high'})
    client.post('/api/tasks', json={'title': 'Low Task', 'priority': 'low'})

    response = client.get('/api/tasks?priority=high')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert all(t['priority'] == 'high' for t in data['data'])

def test_search_tasks(client):
    client.post('/api/tasks', json={'title': 'Python Learning'})
    client.post('/api/tasks', json={'title': 'JavaScript Study'})

    response = client.get('/api/tasks?search=Python')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert all('Python' in t['title'] for t in data['data'])

def test_sort_tasks_by_priority(client):
    client.post('/api/tasks', json={'title': 'Low Task', 'priority': 'low'})
    client.post('/api/tasks', json={'title': 'High Task', 'priority': 'high'})
    client.post('/api/tasks', json={'title': 'Medium Task', 'priority': 'medium'})

    response = client.get('/api/tasks?sort_by=priority&order=asc')
    assert response.status_code == 200
    data = json.loads(response.data)['data']
    priorities = [t['priority'] for t in data]
    assert priorities.index('high') < priorities.index('medium') < priorities.index('low')

def test_get_task_by_id(client):
    response = client.post('/api/tasks', json={'title': 'Get By ID Test'})
    task_id = json.loads(response.data)['data']['id']

    response = client.get(f'/api/tasks/{task_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['data']['title'] == 'Get By ID Test'

def test_get_task_not_found(client):
    response = client.get('/api/tasks/99999')
    assert response.status_code == 404
