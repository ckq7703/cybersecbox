from app.extensions import db
from datetime import datetime

class Permission(db.Model):
    __tablename__ = 'permissions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    display_name = db.Column(db.String(150))
    description = db.Column(db.Text)
    resource = db.Column(db.String(50))  # user, role, plan, etc.
    action = db.Column(db.String(50))    # create, read, update, delete
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Permission {self.name}>'
