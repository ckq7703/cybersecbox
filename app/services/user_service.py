from app.extensions import db
from app.models.user import User
from app.models.role import Role
from sqlalchemy import or_
from datetime import datetime


class UserService:
    """Service xử lý logic nghiệp vụ liên quan đến User"""
    
    @staticmethod
    def get_all(page=1, per_page=20, search=None, role_filter=None, status_filter=None):
        """Lấy danh sách user với filter và phân trang"""
        query = User.query
        
        # Tìm kiếm
        if search:
            search_filter = or_(
                User.email.ilike(f'%{search}%'),
                User.username.ilike(f'%{search}%'),
                User.first_name.ilike(f'%{search}%'),
                User.last_name.ilike(f'%{search}%')
            )
            query = query.filter(search_filter)
        
        # Lọc theo vai trò
        if role_filter:
            query = query.join(User.roles).filter(Role.id == role_filter)
        
        # Lọc theo trạng thái
        if status_filter == 'active':
            query = query.filter(User.is_active == True)
        elif status_filter == 'inactive':
            query = query.filter(User.is_active == False)
        
        # Sắp xếp và phân trang
        query = query.order_by(User.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return pagination
    
    @staticmethod
    def get_by_id(user_id):
        """Lấy user theo ID"""
        return User.query.get(user_id)
    
    @staticmethod
    def get_by_email(email):
        """Lấy user theo email"""
        return User.query.filter_by(email=email).first()
    
    @staticmethod
    def get_by_username(username):
        """Lấy user theo username"""
        return User.query.filter_by(username=username).first()
    
    @staticmethod
    def create(email, password=None, username=None, first_name=None, last_name=None, 
               auth_provider='local', roles=None):
        """Tạo user mới"""
        # Kiểm tra email đã tồn tại
        if UserService.get_by_email(email):
            return {"success": False, "error": "Email đã tồn tại"}
        
        # Kiểm tra username đã tồn tại
        if username and UserService.get_by_username(username):
            return {"success": False, "error": "Username đã tồn tại"}
        
        try:
            user = User(
                email=email,
                username=username,
                first_name=first_name,
                last_name=last_name,
                auth_provider=auth_provider
            )
            
            if password:
                user.set_password(password)
            
            # Gán role mặc định nếu không có
            if roles:
                user.roles = roles
            else:
                default_role = Role.query.filter_by(name='user').first()
                if default_role:
                    user.roles = [default_role]
            
            db.session.add(user)
            db.session.commit()
            
            return {"success": True, "user": user}
        
        except Exception as e:
            db.session.rollback()
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def update(user_id, **kwargs):
        """Cập nhật thông tin user"""
        user = UserService.get_by_id(user_id)
        if not user:
            return {"success": False, "error": "User không tồn tại"}
        
        try:
            # Kiểm tra email trùng
            if 'email' in kwargs and kwargs['email'] != user.email:
                if UserService.get_by_email(kwargs['email']):
                    return {"success": False, "error": "Email đã tồn tại"}
            
            # Kiểm tra username trùng
            if 'username' in kwargs and kwargs['username'] != user.username:
                if UserService.get_by_username(kwargs['username']):
                    return {"success": False, "error": "Username đã tồn tại"}
            
            # Cập nhật các trường
            for key, value in kwargs.items():
                if key == 'password' and value:
                    user.set_password(value)
                elif key == 'roles':
                    user.roles = value
                elif hasattr(user, key):
                    setattr(user, key, value)
            
            user.updated_at = datetime.utcnow()
            db.session.commit()
            
            return {"success": True, "user": user}
        
        except Exception as e:
            db.session.rollback()
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def delete(user_id):
        """Xóa user (soft delete bằng cách set is_active = False)"""
        user = UserService.get_by_id(user_id)
        if not user:
            return {"success": False, "error": "User không tồn tại"}
        
        try:
            user.is_active = False
            db.session.commit()
            return {"success": True}
        
        except Exception as e:
            db.session.rollback()
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def hard_delete(user_id):
        """Xóa user vĩnh viễn khỏi database"""
        user = UserService.get_by_id(user_id)
        if not user:
            return {"success": False, "error": "User không tồn tại"}
        
        try:
            db.session.delete(user)
            db.session.commit()
            return {"success": True}
        
        except Exception as e:
            db.session.rollback()
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def toggle_active(user_id):
        """Bật/tắt trạng thái kích hoạt"""
        user = UserService.get_by_id(user_id)
        if not user:
            return {"success": False, "error": "User không tồn tại"}
        
        try:
            user.is_active = not user.is_active
            db.session.commit()
            return {"success": True, "is_active": user.is_active}
        
        except Exception as e:
            db.session.rollback()
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def assign_roles(user_id, role_ids):
        """Gán roles cho user"""
        user = UserService.get_by_id(user_id)
        if not user:
            return {"success": False, "error": "User không tồn tại"}
        
        try:
            roles = Role.query.filter(Role.id.in_(role_ids)).all()
            user.roles = roles
            db.session.commit()
            return {"success": True}
        
        except Exception as e:
            db.session.rollback()
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def update_last_login(user_id):
        """Cập nhật thời gian đăng nhập cuối"""
        user = UserService.get_by_id(user_id)
        if user:
            user.last_login = datetime.utcnow()
            db.session.commit()
    
    @staticmethod
    def get_statistics():
        """Lấy thống kê user"""
        total = User.query.count()
        active = User.query.filter_by(is_active=True).count()
        inactive = total - active
        verified = User.query.filter_by(is_email_verified=True).count()
        
        return {
            'total': total,
            'active': active,
            'inactive': inactive,
            'verified': verified,
            'unverified': total - verified
        }
