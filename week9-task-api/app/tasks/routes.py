from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app.models import Task, db
from app.utils.responses import success_response, error_response, paginated_response
from app.utils.validators import validate_task_status, validate_task_priority
from app import limiter

tasks_bp = Blueprint('tasks', __name__)

def validate_task_data(data, is_update=False):
    """Validate task data"""
    if not is_update:
        if not data.get('title'):
            return False, "Title is required"
    
    if data.get('title') and len(data['title']) < 1:
        return False, "Title cannot be empty"
    if data.get('title') and len(data['title']) > 200:
        return False, "Title must be less than 200 characters"
    
    if data.get('status'):
        if not validate_task_status(data['status']):
            return False, "Status must be pending, in_progress, or completed"
    
    if data.get('priority'):
        if not validate_task_priority(data['priority']):
            return False, "Priority must be low, medium, or high"
    
    return True, "Valid"

@tasks_bp.route('/', methods=['GET'])
@jwt_required()
@limiter.limit("100/minute")
def get_tasks():
    """Get all tasks for current user with filtering, sorting, and pagination"""
    user_id = get_jwt_identity()
    
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    if per_page > 100:
        per_page = 100
    
    # Build query
    query = Task.query.filter_by(user_id=user_id)
    
    # Filter by status
    status = request.args.get('status')
    if status and validate_task_status(status):
        query = query.filter_by(status=status)
    
    # Filter by priority
    priority = request.args.get('priority')
    if priority and validate_task_priority(priority):
        query = query.filter_by(priority=priority)
    
    # Search in title and description
    search = request.args.get('search')
    if search:
        query = query.filter(
            (Task.title.contains(search)) | 
            (Task.description.contains(search))
        )
    
    # Sorting
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_order == 'desc':
        query = query.order_by(getattr(Task, sort_by).desc())
    else:
        query = query.order_by(getattr(Task, sort_by).asc())
    
    # Pagination
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    tasks_data = [task.to_dict() for task in pagination.items]
    
    return paginated_response(
        tasks_data,
        page,
        per_page,
        pagination.total,
        'tasks.get_tasks'
    )

@tasks_bp.route('/', methods=['POST'])
@jwt_required()
@limiter.limit("50/minute")
def create_task():
    """Create a new task"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data:
        return error_response("No data provided", 400)
    
    valid, error = validate_task_data(data)
    if not valid:
        return error_response(error, 400)
    
    # Parse due_date if provided
    due_date = None
    if data.get('due_date'):
        try:
            due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
        except ValueError:
            return error_response("Invalid due_date format. Use ISO format", 400)
    
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        status=data.get('status', 'pending'),
        priority=data.get('priority', 'medium'),
        due_date=due_date,
        user_id=user_id
    )
    
    db.session.add(task)
    db.session.commit()
    
    return success_response(task.to_dict(), "Task created successfully", 201)

@tasks_bp.route('/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    """Get a specific task by ID"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return error_response("Task not found", 404)
    
    return success_response(task.to_dict(), "Task found")

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """Update a task"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return error_response("Task not found", 404)
    
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    valid, error = validate_task_data(data, is_update=True)
    if not valid:
        return error_response(error, 400)
    
    # Update fields
    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        task.status = data['status']
    if 'priority' in data:
        task.priority = data['priority']
    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
            except ValueError:
                return error_response("Invalid due_date format. Use ISO format", 400)
        else:
            task.due_date = None
    
    db.session.commit()
    
    return success_response(task.to_dict(), "Task updated successfully")

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Delete a task"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return error_response("Task not found", 404)
    
    db.session.delete(task)
    db.session.commit()
    
    return success_response(None, "Task deleted successfully", 200)

@tasks_bp.route('/<int:task_id>/status', methods=['PATCH'])
@jwt_required()
def update_task_status(task_id):
    """Update only the status of a task"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return error_response("Task not found", 404)
    
    data = request.get_json()
    if not data or 'status' not in data:
        return error_response("Status field is required", 400)
    
    if not validate_task_status(data['status']):
        return error_response("Status must be pending, in_progress, or completed", 400)
    
    task.status = data['status']
    db.session.commit()
    
    return success_response(task.to_dict(), "Task status updated successfully")