"""
CreatorAI Pro MAX 10X - Authentication Module
Handles Google OAuth and user authentication
"""

import os
import logging
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

# Scopes for Google OAuth
GOOGLE_SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
    'https://www.googleapis.com/auth/youtube.readonly'
]

def google_auth():
    """
    Initialize Google OAuth flow
    Returns configured Flow instance
    """
    client_config = {
        'web': {
            'client_id': os.environ.get('GOOGLE_CLIENT_ID'),
            'client_secret': os.environ.get('GOOGLE_CLIENT_SECRET'),
            'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
            'token_uri': 'https://oauth2.googleapis.com/token',
            'redirect_uris': [
                'http://localhost:5000/auth/google/callback',
                'https://your-domain.com/auth/google/callback'
            ]
        }
    }

    flow = Flow.from_client_config(
        client_config,
        scopes=GOOGLE_SCOPES
    )

    flow.redirect_uri = os.environ.get(
        'OAUTH_REDIRECT_URI',
        'http://localhost:5000/auth/google/callback'
    )

    return flow

def get_google_provider_cfg():
    """Get Google OAuth provider configuration"""
    return {
        "issuer": "https://accounts.google.com",
        "authorization_endpoint": "https://accounts.google.com/o/oauth2/auth",
        "token_endpoint": "https://oauth2.googleapis.com/token",
        "userinfo_endpoint": "https://www.googleapis.com/oauth2/v3/userinfo"
    }

def create_or_update_user(user_info):
    """
    Create or update user from Google OAuth response

    Args:
        user_info: Dictionary containing user info from Google

    Returns:
        User object (new or updated)
    """
    from app import db, User

    google_id = user_info.get('sub')
    email = user_info.get('email')
    name = user_info.get('name')
    picture = user_info.get('picture')

    if not email:
        raise ValueError("Email not provided by OAuth provider")

    # Check if user exists by email
    user = User.query.filter_by(email=email).first()

    if user:
        # Update existing user
        user.google_id = google_id
        user.name = name or user.name
        user.profile_picture = picture or user.profile_picture
        user.last_login = db.func.now()
        logger.info(f"Updated existing user: {email}")
    else:
        # Create new user
        user = User(
            email=email,
            name=name,
            google_id=google_id,
            profile_picture=picture
        )
        db.session.add(user)
        logger.info(f"Created new user: {email}")

    db.session.commit()
    return user

def get_youtube_service(credentials):
    """
    Build YouTube API service using OAuth credentials

    Args:
        credentials: OAuth2 credentials from flow

    Returns:
        YouTube API service object
    """
    try:
        service = build('youtube', 'v3', credentials=credentials)
        return service
    except Exception as e:
        logger.error(f"Failed to build YouTube service: {e}")
        return None

def verify_token(credentials):
    """
    Verify OAuth token validity

    Args:
        credentials: OAuth2 credentials

    Returns:
        Boolean indicating token validity
    """
    if not credentials or not credentials.valid:
        return False

    if credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(build('oauth2', 'v2', credentials=None))
            return True
        except Exception as e:
            logger.error(f"Token refresh failed: {e}")
            return False

    return credentials.valid

def get_user_channels(credentials):
    """
    Get user's YouTube channels using OAuth credentials

    Args:
        credentials: OAuth2 credentials

    Returns:
        List of user's YouTube channels
    """
    try:
        youtube = get_youtube_service(credentials)
        if not youtube:
            return []

        response = youtube.channels().list(
            part='snippet,contentDetails,statistics',
            mine=True
        ).execute()

        channels = []
        for channel in response.get('items', []):
            channels.append({
                'id': channel['id'],
                'title': channel['snippet']['title'],
                'description': channel['snippet']['description'],
                'thumbnail': channel['snippet']['thumbnails']['default']['url'],
                'subscriber_count': int(channel['statistics'].get('subscriberCount', 0)),
                'video_count': int(channel['statistics'].get('videoCount', 0)),
                'view_count': int(channel['statistics'].get('viewCount', 0))
            })

        return channels

    except Exception as e:
        logger.error(f"Failed to get user channels: {e}")
        return []

class AuthManager:
    """Manages authentication operations"""

    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)

    def init_app(self, app):
        """Initialize with Flask app"""
        self.app = app

    def is_authenticated(self):
        """Check if current request is authenticated"""
        from flask import has_request_context, current_user
        if has_request_context():
            return current_user.is_authenticated
        return False

    def get_current_user_id(self):
        """Get current authenticated user's ID"""
        from flask import has_request_context, current_user
        if has_request_context() and current_user.is_authenticated:
            return current_user.id
        return None

    def require_auth(self, f):
        """Decorator to require authentication"""
        from functools import wraps
        from flask import redirect, url_for, flash

        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not self.is_authenticated():
                flash('Please log in to access this feature.', 'warning')
                return redirect(url_for('login'))
            return f(*args, **kwargs)

        return decorated_function

    def rate_limit_check(self, user_id, max_requests=100, window_seconds=3600):
        """
        Check if user has exceeded rate limit

        Args:
            user_id: User's ID
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds

        Returns:
            Boolean indicating if request should be allowed
        """
        from datetime import datetime, timedelta
        from app import APIUsage

        cutoff_time = datetime.utcnow() - timedelta(seconds=window_seconds)

        recent_requests = APIUsage.query.filter(
            APIUsage.user_id == user_id,
            APIUsage.timestamp >= cutoff_time
        ).count()

        return recent_requests < max_requests
