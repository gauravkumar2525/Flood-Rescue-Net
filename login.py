
"""
Login and Signup route handlers
"""
from flask import render_template, request, jsonify, session, redirect, url_for, current_app
from werkzeug.security import check_password_hash
from database import get_user_by_username, create_user

def login():
    """Login route handler"""
    if request.method == 'GET':
        return render_template('login.html')

    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'Invalid request data'}), 400

        username = (data.get('username') or '').strip()
        password = data.get('password') or ''

        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password are required'}), 400

        user = get_user_by_username(current_app, username)

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'error': 'Invalid username or password'}), 401
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'}), 500

def signup():
    """Signup route handler"""
    if request.method == 'GET':
        return render_template('signup.html')
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'Invalid request data'}), 400
        
        username = (data.get('username') or '').strip()
        password = data.get('password') or ''
        email = (data.get('email') or '').strip()
        city = (data.get('city') or '').strip()
        confirm_password = data.get('confirm_password') or ''
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password are required'}), 400
        
        if len(username) < 3:
            return jsonify({'success': False, 'error': 'Username must be at least 3 characters long'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'error': 'Password must be at least 6 characters long'}), 400
        
        if password != confirm_password:
            return jsonify({'success': False, 'error': 'Passwords do not match'}), 400
        
        if not city:
            return jsonify({'success': False, 'error': 'City is required'}), 400
        
        success, error_or_id = create_user(current_app, username, password, email if email else None, city if city else None)
        
        if success:
            return jsonify({'success': True, 'message': 'Account created successfully! You can now sign in.'})
        else:
            return jsonify({'success': False, 'error': error_or_id or 'Failed to create account'}), 400
    except Exception as e:
        print(f"Signup error: {e}")
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'}), 500

def logout():
    """Logout route handler"""
    session.clear()
    return redirect(url_for('index'))