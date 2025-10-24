from flask import Flask, render_template, request
from app.config import Config
from app.extensions import db, migrate, login_manager, bcrypt

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    # Login manager configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Vui lòng đăng nhập để truy cập trang này.'
    login_manager.login_message_category = 'info'
    
    # User loader
    from app.models.user import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # ========== THÊM MỚI: Context processor ==========
    @app.context_processor
    def inject_layout_preference():
        from flask_login import current_user
        layout = 'navbar'  # default
        sidebar_collapsed = False
        theme = 'light'
        
        if current_user.is_authenticated:
            layout = current_user.layout_preference or 'navbar'
            sidebar_collapsed = current_user.sidebar_collapsed or False
            theme = current_user.theme_preference or 'light'
        
        return {
            'layout_type': layout,
            'sidebar_collapsed': sidebar_collapsed,
            'theme_preference': theme
        }
    # =================================================
    
    # Register blueprints
    from app.auth import auth_bp
    from app.admin import admin_bp
    from app.modules.user import user_bp
    from app.modules.scanner import scanner_bp

    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(scanner_bp)

    
    # Home route
    @app.route('/')
    def index():
        return render_template('index.html')
    
    # Error handlers (giữ nguyên)
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app
