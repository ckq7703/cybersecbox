from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def permission_required(permission_name):
    """
    Decorator to check if user has a specific permission
    Usage: @permission_required('user.create')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Vui lòng đăng nhập để truy cập.', 'warning')
                return redirect(url_for('auth.login'))
            
            if not current_user.has_permission(permission_name):
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def feature_required(feature_code):
    """
    Decorator to check if user has access to a feature through their plan
    Usage: @feature_required('export_pdf')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Vui lòng đăng nhập để truy cập.', 'warning')
                return redirect(url_for('auth.login'))
            
            if not current_user.has_feature(feature_code):
                flash('Gói dịch vụ của bạn không hỗ trợ tính năng này. Vui lòng nâng cấp.', 'warning')
                return redirect(url_for('user.profile'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def role_required(role_name):
    """
    Decorator to check if user has a specific role
    Usage: @role_required('admin')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Vui lòng đăng nhập để truy cập.', 'warning')
                return redirect(url_for('auth.login'))
            
            if not current_user.has_role(role_name):
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
