"""
Seed script to initialize database with default data
Run: python -m scripts.seed_data
"""
from app import create_app
from app.extensions import db
from app.models import User, Role, Permission, Plan, Feature

def seed_permissions():
    """Create default permissions"""
    permissions_data = [
        # Admin permissions
        {'name': 'admin.access', 'display_name': 'Truy cập Admin', 'resource': 'admin', 'action': 'access'},
        
        # User permissions
        {'name': 'user.create', 'display_name': 'Tạo người dùng', 'resource': 'user', 'action': 'create'},
        {'name': 'user.read', 'display_name': 'Xem người dùng', 'resource': 'user', 'action': 'read'},
        {'name': 'user.update', 'display_name': 'Cập nhật người dùng', 'resource': 'user', 'action': 'update'},
        {'name': 'user.delete', 'display_name': 'Xóa người dùng', 'resource': 'user', 'action': 'delete'},
        
        # Role permissions
        {'name': 'role.create', 'display_name': 'Tạo vai trò', 'resource': 'role', 'action': 'create'},
        {'name': 'role.read', 'display_name': 'Xem vai trò', 'resource': 'role', 'action': 'read'},
        {'name': 'role.update', 'display_name': 'Cập nhật vai trò', 'resource': 'role', 'action': 'update'},
        {'name': 'role.delete', 'display_name': 'Xóa vai trò', 'resource': 'role', 'action': 'delete'},
        
        # Permission permissions
        {'name': 'permission.create', 'display_name': 'Tạo quyền', 'resource': 'permission', 'action': 'create'},
        {'name': 'permission.read', 'display_name': 'Xem quyền', 'resource': 'permission', 'action': 'read'},
        
        # Plan permissions
        {'name': 'plan.create', 'display_name': 'Tạo gói', 'resource': 'plan', 'action': 'create'},
        {'name': 'plan.read', 'display_name': 'Xem gói', 'resource': 'plan', 'action': 'read'},
        {'name': 'plan.update', 'display_name': 'Cập nhật gói', 'resource': 'plan', 'action': 'update'},
        {'name': 'plan.delete', 'display_name': 'Xóa gói', 'resource': 'plan', 'action': 'delete'},
        
        # Feature permissions
        {'name': 'feature.create', 'display_name': 'Tạo tính năng', 'resource': 'feature', 'action': 'create'},
        {'name': 'feature.read', 'display_name': 'Xem tính năng', 'resource': 'feature', 'action': 'read'},
    ]
    
    for perm_data in permissions_data:
        if not Permission.query.filter_by(name=perm_data['name']).first():
            perm = Permission(**perm_data)
            db.session.add(perm)
    
    db.session.commit()
    print('✅ Đã tạo permissions')


def seed_roles():
    """Create default roles"""
    # Get all permissions
    all_permissions = Permission.query.all()
    admin_permissions = [p for p in all_permissions]
    
    roles_data = [
        {
            'name': 'admin',
            'display_name': 'Quản trị viên',
            'description': 'Có toàn quyền quản trị hệ thống',
            'is_system': True,
            'permissions': admin_permissions
        },
        {
            'name': 'user',
            'display_name': 'Người dùng',
            'description': 'Người dùng thông thường',
            'is_system': True,
            'permissions': []
        }
    ]
    
    for role_data in roles_data:
        role = Role.query.filter_by(name=role_data['name']).first()
        if not role:
            permissions = role_data.pop('permissions')
            role = Role(**role_data)
            role.permissions = permissions
            db.session.add(role)
    
    db.session.commit()
    print('✅ Đã tạo roles')


def seed_features():
    """Create default features"""
    features_data = [
        {'code': 'basic_access', 'name': 'Truy cập cơ bản', 'description': 'Truy cập các tính năng cơ bản'},
        {'code': 'export_pdf', 'name': 'Xuất PDF', 'description': 'Xuất dữ liệu ra file PDF'},
        {'code': 'export_excel', 'name': 'Xuất Excel', 'description': 'Xuất dữ liệu ra file Excel'},
        {'code': 'api_access', 'name': 'Truy cập API', 'description': 'Sử dụng API của hệ thống'},
        {'code': 'advanced_analytics', 'name': 'Phân tích nâng cao', 'description': 'Truy cập các công cụ phân tích nâng cao'},
        {'code': 'priority_support', 'name': 'Hỗ trợ ưu tiên', 'description': 'Được hỗ trợ ưu tiên'},
        {'code': 'custom_branding', 'name': 'Tùy chỉnh thương hiệu', 'description': 'Tùy chỉnh giao diện theo thương hiệu'},
    ]
    
    for feat_data in features_data:
        if not Feature.query.filter_by(code=feat_data['code']).first():
            feature = Feature(**feat_data)
            db.session.add(feature)
    
    db.session.commit()
    print('✅ Đã tạo features')


def seed_plans():
    """Create default plans"""
    # Get features
    basic = Feature.query.filter_by(code='basic_access').first()
    export_pdf = Feature.query.filter_by(code='export_pdf').first()
    export_excel = Feature.query.filter_by(code='export_excel').first()
    api = Feature.query.filter_by(code='api_access').first()
    analytics = Feature.query.filter_by(code='advanced_analytics').first()
    support = Feature.query.filter_by(code='priority_support').first()
    branding = Feature.query.filter_by(code='custom_branding').first()
    
    plans_data = [
        {
            'name': 'free',
            'display_name': 'Miễn phí',
            'description': 'Gói miễn phí với các tính năng cơ bản',
            'price': 0,
            'duration_days': 365,
            'features': [basic]
        },
        {
            'name': 'pro',
            'display_name': 'Pro',
            'description': 'Gói Pro với nhiều tính năng nâng cao',
            'price': 9.99,
            'duration_days': 30,
            'features': [basic, export_pdf, export_excel, api]
        },
        {
            'name': 'premium',
            'display_name': 'Premium',
            'description': 'Gói Premium với toàn bộ tính năng',
            'price': 29.99,
            'duration_days': 30,
            'features': [basic, export_pdf, export_excel, api, analytics, support, branding]
        }
    ]
    
    for plan_data in plans_data:
        plan = Plan.query.filter_by(name=plan_data['name']).first()
        if not plan:
            features = plan_data.pop('features')
            plan = Plan(**plan_data)
            plan.features = features
            db.session.add(plan)
    
    db.session.commit()
    print('✅ Đã tạo plans')


def seed_admin_user():
    """Create default admin user"""
    admin_email = 'admin@example.com'
    
    if not User.query.filter_by(email=admin_email).first():
        admin_user = User(
            email=admin_email,
            username='admin',
            first_name='Admin',
            last_name='User',
            auth_provider='local',
            is_active=True,
            is_email_verified=True
        )
        admin_user.set_password('admin123')
        
        # Assign admin role
        admin_role = Role.query.filter_by(name='admin').first()
        if admin_role:
            admin_user.roles.append(admin_role)
        
        db.session.add(admin_user)
        db.session.flush()
        
        # Assign premium plan
        from app.models.plan import UserPlan
        premium_plan = Plan.query.filter_by(name='premium').first()
        if premium_plan:
            user_plan = UserPlan(user_id=admin_user.id, plan_id=premium_plan.id, is_active=True)
            db.session.add(user_plan)
        
        db.session.commit()
        print(f'✅ Đã tạo admin user: {admin_email} / admin123')

def update_existing_users_layout():
    """Update existing users with default layout preference"""
    from app.models.user import User
    users = User.query.filter_by(layout_preference=None).all()
    for user in users:
        user.layout_preference = 'navbar'
        user.sidebar_collapsed = False
        user.theme_preference = 'light'
    db.session.commit()
    print(f'✅ Đã cập nhật layout preference cho {len(users)} người dùng')
    
# Thêm vào hàm seed_all()
def seed_all():
    print('🌱 Bắt đầu seed dữ liệu...')
    seed_permissions()
    seed_roles()
    seed_features()
    seed_plans()
    seed_admin_user()
    update_existing_users_layout()  # THÊM DÒNG NÀY
    print('✅ Hoàn thành seed dữ liệu!')



if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        seed_all()
