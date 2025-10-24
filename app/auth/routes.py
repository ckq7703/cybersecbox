from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, current_user
from app.auth import auth_bp
from app.auth.forms import LoginForm, RegistrationForm
from app.auth.oauth_handler import init_oauth, handle_google_callback
from app.extensions import db, oauth
from app.models.user import User
from app.models.role import Role
from app.models.plan import Plan, UserPlan
from datetime import datetime

# Initialize OAuth when blueprint is registered
@auth_bp.record_once
def on_load(state):
    init_oauth(state.app)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('user.profile'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Tài khoản của bạn đã bị vô hiệu hóa.', 'danger')
                return redirect(url_for('auth.login'))
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            login_user(user, remember=form.remember_me.data)
            flash('Đăng nhập thành công!', 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('user.profile'))
        else:
            flash('Email hoặc mật khẩu không chính xác.', 'danger')
    
    return render_template('auth/login.html', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('user.profile'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            email=form.email.data,
            username=form.username.data or form.email.data.split('@')[0],
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            auth_provider='local',
            is_active=True
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.flush()
        
        # Assign default role
        default_role = Role.query.filter_by(name='user').first()
        if default_role:
            user.roles.append(default_role)
        
        # Assign free plan
        free_plan = Plan.query.filter_by(name='free').first()
        if free_plan:
            user_plan = UserPlan(user_id=user.id, plan_id=free_plan.id, is_active=True)
            db.session.add(user_plan)
        
        db.session.commit()
        
        flash('Đăng ký thành công! Vui lòng đăng nhập.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', form=form)


@auth_bp.route('/logout')
def logout():
    logout_user()
    flash('Đã đăng xuất thành công.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/google/login')
def google_login():
    redirect_uri = url_for('auth.google_callback', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route('/google/callback')
def google_callback():
    try:
        token = oauth.google.authorize_access_token()
        userinfo = token.get('userinfo')
        
        if not userinfo:
            flash('Không thể lấy thông tin từ Google.', 'danger')
            return redirect(url_for('auth.login'))
        
        user = handle_google_callback(token, userinfo)
        
        if user:
            login_user(user, remember=True)
            flash('Đăng nhập bằng Google thành công!', 'success')
            return redirect(url_for('user.profile'))
        else:
            flash('Đã xảy ra lỗi khi đăng nhập.', 'danger')
            return redirect(url_for('auth.login'))
    
    except Exception as e:
        current_app.logger.error(f'Google OAuth error: {str(e)}')
        flash('Đã xảy ra lỗi khi đăng nhập bằng Google.', 'danger')
        return redirect(url_for('auth.login'))
