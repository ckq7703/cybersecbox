from authlib.integrations.flask_client import OAuth
from flask import url_for, current_app
from app.extensions import oauth, db
from app.models.user import User
from app.models.oauth import OAuthAccount
from datetime import datetime

def init_oauth(app):
    """Initialize OAuth with Flask app"""
    oauth.init_app(app)

    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url=app.config['GOOGLE_DISCOVERY_URL'],
        client_kwargs={
            'scope': 'openid email profile'
        }
    )


def handle_google_callback(token, userinfo):
    """
    Handle Google OAuth callback
    Returns: User object
    """
    email = userinfo.get('email')
    google_id = userinfo.get('sub')
    
    # Check if OAuth account exists
    oauth_account = OAuthAccount.query.filter_by(
        provider='google',
        provider_user_id=google_id
    ).first()
    
    if oauth_account:
        # Update existing account
        user = oauth_account.user
        oauth_account.access_token = token.get('access_token')
        oauth_account.refresh_token = token.get('refresh_token')
        oauth_account.updated_at = datetime.utcnow()
    else:
        # Check if user exists with this email
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Create new user
            user = User(
                email=email,
                username=email.split('@')[0],
                first_name=userinfo.get('given_name'),
                last_name=userinfo.get('family_name'),
                avatar_url=userinfo.get('picture'),
                auth_provider='google',
                is_email_verified=True,
                is_active=True
            )
            db.session.add(user)
            db.session.flush()  # Get user.id
            
            # Assign default role
            from app.models.role import Role
            default_role = Role.query.filter_by(name='user').first()
            if default_role:
                user.roles.append(default_role)
            
            # Assign free plan
            from app.models.plan import Plan, UserPlan
            free_plan = Plan.query.filter_by(name='free').first()
            if free_plan:
                user_plan = UserPlan(user_id=user.id, plan_id=free_plan.id, is_active=True)
                db.session.add(user_plan)
        
        # Create OAuth account
        oauth_account = OAuthAccount(
            user_id=user.id,
            provider='google',
            provider_user_id=google_id,
            access_token=token.get('access_token'),
            refresh_token=token.get('refresh_token')
        )
        db.session.add(oauth_account)
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    return user
