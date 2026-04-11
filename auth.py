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

    redirect_uri = os.environ.get(
        'OAUTH_REDIRECT_URI',
        'https://creatorai-pro-max1.onrender.com/auth/google/callback'
    )

    client_config = {
        'web': {
            'client_id': os.environ.get('GOOGLE_CLIENT_ID'),
            'client_secret': os.environ.get('GOOGLE_CLIENT_SECRET'),
            'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
            'token_uri': 'https://oauth2.googleapis.com/token',
            'redirect_uris': [
                redirect_uri
            ]
        }
    }

    flow = Flow.from_client_config(
        client_config,
        scopes=GOOGLE_SCOPES
    )

    flow.redirect_uri = redirect_uri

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
    from app import db, User

    google_id = user_info.get('sub')
    email = user_info.get('email')
    name = user_info.get('name')
    picture = user_info.get('picture')

    if not email:
        raise ValueError("Email not provided by OAuth provider")

    user = User.query.filter_by(email=email).first()

    if user:
        user.google_id = google_id
        user.name = name or user.name
        user.profile_picture = picture or user.profile_picture
        user.last_login = db.func.now()
    else:
        user = User(
            email=email,
            name=name,
            google_id=google_id,
            profile_picture=picture
        )
        db.session.add(user)

    db.session.commit()
    return user

def get_youtube_service(credentials):
    try:
        return build('youtube', 'v3', credentials=credentials)
    except Exception as e:
        logger.error(f"YouTube service error: {e}")
        return None