from app.extensions import db, bcrypt
from flask_login import UserMixin
from datetime import datetime
from app.models.associations import user_roles

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    avatar_url = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    is_email_verified = db.Column(db.Boolean, default=False)
    auth_provider = db.Column(db.String(20), default='local')
    
    # ========== THÊM MỚI: Layout preference ==========
    layout_preference = db.Column(db.String(20), default='navbar')  # 'navbar' or 'sidebar'
    sidebar_collapsed = db.Column(db.Boolean, default=False)  # Sidebar thu gọn hay không
    theme_preference = db.Column(db.String(20), default='light')  # 'light' or 'dark'
    # =================================================
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships (giữ nguyên)
    roles = db.relationship('Role', secondary=user_roles, backref=db.backref('users', lazy='dynamic'))
    oauth_accounts = db.relationship('OAuthAccount', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    user_plans = db.relationship('UserPlan', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    # Các methods khác giữ nguyên...
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        if not self.password_hash:
            return False
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def has_role(self, role_name):
        return any(role.name == role_name for role in self.roles)
    
    def has_permission(self, permission_name):
        for role in self.roles:
            if any(perm.name == permission_name for perm in role.permissions):
                return True
        return False
    
    def get_active_plan(self):
        active_plan = self.user_plans.filter_by(is_active=True).first()
        return active_plan.plan if active_plan else None
    
    def has_feature(self, feature_code):
        plan = self.get_active_plan()
        if not plan:
            return False
        return any(feature.code == feature_code for feature in plan.features)
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email
    
    def __repr__(self):
        return f'<User {self.email}>'
