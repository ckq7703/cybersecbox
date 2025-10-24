from flask import render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.modules.user import user_bp
from app.extensions import db

@user_bp.route('/profile')
@login_required
def profile():
    active_plan = current_user.get_active_plan()
    return render_template('auth/profile.html', user=current_user, active_plan=active_plan)


# ========== THÊM MỚI: Layout Settings ==========
@user_bp.route('/settings/layout', methods=['GET', 'POST'])
@login_required
def layout_settings():
    if request.method == 'POST':
        layout_type = request.form.get('layout_type', 'navbar')
        sidebar_collapsed = request.form.get('sidebar_collapsed') == 'on'
        theme = request.form.get('theme_preference', 'light')
        
        current_user.layout_preference = layout_type
        current_user.sidebar_collapsed = sidebar_collapsed
        current_user.theme_preference = theme
        
        db.session.commit()
        
        flash('Đã lưu cài đặt giao diện!', 'success')
        return redirect(url_for('user.layout_settings'))
    
    return render_template('user/layout_settings.html')


@user_bp.route('/api/switch-layout', methods=['POST'])
@login_required
def switch_layout():
    """API endpoint để chuyển đổi layout nhanh"""
    data = request.get_json()
    layout_type = data.get('layout_type')
    
    if layout_type not in ['navbar', 'sidebar']:
        return jsonify({'success': False, 'message': 'Invalid layout type'}), 400
    
    current_user.layout_preference = layout_type
    db.session.commit()
    
    return jsonify({
        'success': True,
        'layout_type': layout_type,
        'message': f'Đã chuyển sang giao diện {layout_type}'
    })


@user_bp.route('/api/toggle-sidebar', methods=['POST'])
@login_required
def toggle_sidebar():
    """API endpoint để thu gọn/mở rộng sidebar"""
    current_user.sidebar_collapsed = not current_user.sidebar_collapsed
    db.session.commit()
    
    return jsonify({
        'success': True,
        'collapsed': current_user.sidebar_collapsed
    })


@user_bp.route('/api/switch-theme', methods=['POST'])
@login_required
def switch_theme():
    """API endpoint để chuyển đổi theme"""
    data = request.get_json()
    theme = data.get('theme')
    
    if theme not in ['light', 'dark']:
        return jsonify({'success': False, 'message': 'Invalid theme'}), 400
    
    current_user.theme_preference = theme
    db.session.commit()
    
    return jsonify({
        'success': True,
        'theme': theme
    })
# =================================================
