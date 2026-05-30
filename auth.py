from flask import jsonify, session, redirect, url_for, request
from functools import wraps

def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'error': 'Authentication required. Please sign in first.'}), 401
            return redirect(url_for('login_route', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

