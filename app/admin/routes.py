from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.admin import admin_bp
from app.admin.forms import RoleForm, PermissionForm, PlanForm, FeatureForm, UserRoleForm, UserCreateForm  # ← THÊM UserCreateForm
from app.extensions import db
from app.models import User, Role, Permission, Plan, Feature, UserPlan
from app.utils.decorators import permission_required
from app.services.user_service import UserService


@admin_bp.route('/dashboard')
@login_required
@permission_required('admin.access')
def dashboard():
    stats = {
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'total_roles': Role.query.count(),
        'total_permissions': Permission.query.count(),
        'total_plans': Plan.query.count(),
        'total_features': Feature.query.count()
    }
    return render_template('admin/dashboard.html', stats=stats)


# ==================== User Management ====================
@admin_bp.route('/users')
@login_required
@permission_required('user.read')
def users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role_filter', type=int)
    status_filter = request.args.get('status_filter', '')
    
    # Lấy danh sách users với filter
    users_pagination = UserService.get_all(
        page=page,
        per_page=20,
        search=search if search else None,
        role_filter=role_filter,
        status_filter=status_filter if status_filter else None
    )
    
    # Lấy tất cả roles để hiển thị trong filter
    all_roles = Role.query.all()
    
    # ← THÊM: Truyền all_roles vào template
    return render_template('admin/users.html', 
                         users=users_pagination,
                         all_roles=all_roles,
                         search=search)


@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@permission_required('user.create')
def create_user():
    form = UserCreateForm()
    form.roles.choices = [(r.id, r.display_name or r.name) for r in Role.query.all()]
    
    if form.validate_on_submit():
        role_ids = form.roles.data
        roles = Role.query.filter(Role.id.in_(role_ids)).all()
        
        result = UserService.create(
            email=form.email.data,
            password=form.password.data,
            username=form.username.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            roles=roles
        )
        
        if result['success']:
            flash(f'Đã tạo người dùng {result["user"].email}', 'success')
            return redirect(url_for('admin.users'))
        else:
            flash(result['error'], 'danger')
    
    return render_template('admin/create_user.html', form=form)


@admin_bp.route('/users/<int:user_id>/view')
@login_required
@permission_required('user.read')
def view_user(user_id):
    user = UserService.get_by_id(user_id)
    if not user:
        flash('Người dùng không tồn tại', 'danger')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/view_user.html', user=user)


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@permission_required('user.update')
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserRoleForm()
    
    # Populate role choices
    form.roles.choices = [(r.id, r.display_name or r.name) for r in Role.query.all()]
    
    if form.validate_on_submit():
        user.roles = Role.query.filter(Role.id.in_(form.roles.data)).all()
        db.session.commit()
        flash(f'Đã cập nhật vai trò cho người dùng {user.email}', 'success')
        return redirect(url_for('admin.users'))
    
    # Pre-select current roles
    if request.method == 'GET':
        form.roles.data = [r.id for r in user.roles]
    
    return render_template('admin/edit_user.html', user=user, form=form)


@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['POST'])
@login_required
@permission_required('user.update')
def toggle_user_active(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'kích hoạt' if user.is_active else 'vô hiệu hóa'
    flash(f'Đã {status} người dùng {user.email}', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@permission_required('user.delete')
def delete_user(user_id):
    result = UserService.delete(user_id)
    
    if result['success']:
        flash('Đã xóa người dùng', 'success')
    else:
        flash(result['error'], 'danger')
    
    return redirect(url_for('admin.users'))


# ==================== Role Management ====================
@admin_bp.route('/roles')
@login_required
@permission_required('role.read')
def roles():
    roles = Role.query.all()
    return render_template('admin/roles.html', roles=roles)


@admin_bp.route('/roles/create', methods=['GET', 'POST'])
@login_required
@permission_required('role.create')
def create_role():
    form = RoleForm()
    form.permissions.choices = [(p.id, p.display_name or p.name) for p in Permission.query.all()]
    
    if form.validate_on_submit():
        role = Role(
            name=form.name.data,
            display_name=form.display_name.data,
            description=form.description.data
        )
        role.permissions = Permission.query.filter(Permission.id.in_(form.permissions.data)).all()
        
        db.session.add(role)
        db.session.commit()
        
        flash(f'Đã tạo vai trò {role.name}', 'success')
        return redirect(url_for('admin.roles'))
    
    return render_template('admin/role_form.html', form=form, title='Tạo vai trò mới')


@admin_bp.route('/roles/<int:role_id>/edit', methods=['GET', 'POST'])
@login_required
@permission_required('role.update')
def edit_role(role_id):
    role = Role.query.get_or_404(role_id)
    
    if role.is_system:
        flash('Không thể chỉnh sửa vai trò hệ thống.', 'warning')
        return redirect(url_for('admin.roles'))
    
    form = RoleForm(obj=role)
    form.permissions.choices = [(p.id, p.display_name or p.name) for p in Permission.query.all()]
    
    if form.validate_on_submit():
        role.name = form.name.data
        role.display_name = form.display_name.data
        role.description = form.description.data
        role.permissions = Permission.query.filter(Permission.id.in_(form.permissions.data)).all()
        
        db.session.commit()
        flash(f'Đã cập nhật vai trò {role.name}', 'success')
        return redirect(url_for('admin.roles'))
    
    # Pre-select current permissions
    if request.method == 'GET':
        form.permissions.data = [p.id for p in role.permissions]
    
    return render_template('admin/role_form.html', form=form, title='Chỉnh sửa vai trò', role=role)


@admin_bp.route('/roles/<int:role_id>/delete', methods=['POST'])
@login_required
@permission_required('role.delete')
def delete_role(role_id):
    role = Role.query.get_or_404(role_id)
    
    if role.is_system:
        flash('Không thể xóa vai trò hệ thống.', 'danger')
        return redirect(url_for('admin.roles'))
    
    db.session.delete(role)
    db.session.commit()
    
    flash(f'Đã xóa vai trò {role.name}', 'success')
    return redirect(url_for('admin.roles'))


# ==================== Permission Management ====================
@admin_bp.route('/permissions')
@login_required
@permission_required('permission.read')
def permissions():
    permissions = Permission.query.all()
    return render_template('admin/permissions.html', permissions=permissions)


@admin_bp.route('/permissions/create', methods=['GET', 'POST'])
@login_required
@permission_required('permission.create')
def create_permission():
    form = PermissionForm()
    
    if form.validate_on_submit():
        permission = Permission(
            name=form.name.data,
            display_name=form.display_name.data,
            description=form.description.data,
            resource=form.resource.data,
            action=form.action.data
        )
        
        db.session.add(permission)
        db.session.commit()
        
        flash(f'Đã tạo quyền {permission.name}', 'success')
        return redirect(url_for('admin.permissions'))
    
    return render_template('admin/permission_form.html', form=form, title='Tạo quyền mới')


# ==================== Plan Management ====================
@admin_bp.route('/plans')
@login_required
@permission_required('plan.read')
def plans():
    plans = Plan.query.all()
    return render_template('admin/plans.html', plans=plans)


@admin_bp.route('/plans/create', methods=['GET', 'POST'])
@login_required
@permission_required('plan.create')
def create_plan():
    form = PlanForm()
    form.features.choices = [(f.id, f.name) for f in Feature.query.filter_by(is_active=True).all()]
    
    if form.validate_on_submit():
        plan = Plan(
            name=form.name.data,
            display_name=form.display_name.data,
            description=form.description.data,
            price=form.price.data,
            currency=form.currency.data,
            duration_days=form.duration_days.data,
            is_active=form.is_active.data,
            max_users=form.max_users.data
        )
        plan.features = Feature.query.filter(Feature.id.in_(form.features.data)).all()
        
        db.session.add(plan)
        db.session.commit()
        
        flash(f'Đã tạo gói {plan.name}', 'success')
        return redirect(url_for('admin.plans'))
    
    return render_template('admin/plan_form.html', form=form, title='Tạo gói dịch vụ mới')


@admin_bp.route('/plans/<int:plan_id>/edit', methods=['GET', 'POST'])
@login_required
@permission_required('plan.update')
def edit_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    form = PlanForm(obj=plan)
    form.features.choices = [(f.id, f.name) for f in Feature.query.filter_by(is_active=True).all()]
    
    if form.validate_on_submit():
        plan.name = form.name.data
        plan.display_name = form.display_name.data
        plan.description = form.description.data
        plan.price = form.price.data
        plan.currency = form.currency.data
        plan.duration_days = form.duration_days.data
        plan.is_active = form.is_active.data
        plan.max_users = form.max_users.data
        plan.features = Feature.query.filter(Feature.id.in_(form.features.data)).all()
        
        db.session.commit()
        flash(f'Đã cập nhật gói {plan.name}', 'success')
        return redirect(url_for('admin.plans'))
    
    if request.method == 'GET':
        form.features.data = [f.id for f in plan.features]
    
    return render_template('admin/plan_form.html', form=form, title='Chỉnh sửa gói dịch vụ', plan=plan)


# ==================== Feature Management ====================
@admin_bp.route('/features')
@login_required
@permission_required('feature.read')
def features():
    features = Feature.query.all()
    return render_template('admin/features.html', features=features)


@admin_bp.route('/features/create', methods=['GET', 'POST'])
@login_required
@permission_required('feature.create')
def create_feature():
    form = FeatureForm()
    
    if form.validate_on_submit():
        feature = Feature(
            code=form.code.data,
            name=form.name.data,
            description=form.description.data,
            is_active=form.is_active.data
        )
        
        db.session.add(feature)
        db.session.commit()
        
        flash(f'Đã tạo tính năng {feature.name}', 'success')
        return redirect(url_for('admin.features'))
    
    return render_template('admin/feature_form.html', form=form, title='Tạo tính năng mới')
