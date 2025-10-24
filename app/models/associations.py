from app.extensions import db

# Many-to-Many: User <-> Role
user_roles = db.Table('user_roles',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    db.Column('role_id', db.Integer, db.ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    db.Column('created_at', db.DateTime, default=db.func.current_timestamp())
)

# Many-to-Many: Role <-> Permission
role_permissions = db.Table('role_permissions',
    db.Column('role_id', db.Integer, db.ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    db.Column('permission_id', db.Integer, db.ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True),
    db.Column('created_at', db.DateTime, default=db.func.current_timestamp())
)

# Many-to-Many: Plan <-> Feature
plan_features = db.Table('plan_features',
    db.Column('plan_id', db.Integer, db.ForeignKey('plans.id', ondelete='CASCADE'), primary_key=True),
    db.Column('feature_id', db.Integer, db.ForeignKey('features.id', ondelete='CASCADE'), primary_key=True),
    db.Column('created_at', db.DateTime, default=db.func.current_timestamp())
)
