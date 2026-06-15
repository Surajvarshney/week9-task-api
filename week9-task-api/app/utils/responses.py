from flask import jsonify

def success_response(data=None, message="Success", status_code=200):
    """Create a success response"""
    response = {
        'success': True,
        'message': message,
        'data': data
    }
    return jsonify(response), status_code

def error_response(error_message, status_code=400, error_code=None):
    """Create an error response"""
    response = {
        'success': False,
        'error': error_message
    }
    if error_code:
        response['error_code'] = error_code
    return jsonify(response), status_code

def paginated_response(items, page, per_page, total, endpoint):
    """Create a paginated response"""
    total_pages = (total + per_page - 1) // per_page
    
    response = {
        'success': True,
        'data': items,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }
    }
    return jsonify(response), 200