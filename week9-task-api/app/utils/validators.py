import re
from datetime import datetime

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    if len(password) > 128:
        return False, "Password must be less than 128 characters"
    return True, "Valid"

def validate_username(username):
    """Validate username"""
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    if len(username) > 80:
        return False, "Username must be less than 80 characters"
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username can only contain letters, numbers, and underscores"
    return True, "Valid"

def validate_task_status(status):
    """Validate task status"""
    allowed = ['pending', 'in_progress', 'completed']
    return status in allowed

def validate_task_priority(priority):
    """Validate task priority"""
    allowed = ['low', 'medium', 'high']
    return priority in allowed

def validate_date(date_str):
    """Validate date format"""
    try:
        datetime.fromisoformat(date_str)
        return True
    except ValueError:
        return False