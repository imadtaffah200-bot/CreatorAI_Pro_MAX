"""
CreatorAI Pro MAX 10X - Main Application
A comprehensive SaaS platform for YouTube creators powered by AI
"""

import os
import json
import logging
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import requests

from auth import google_auth, get_google_provider_cfg, create_or_update_user
from ai_engine import GroqAIEngine
from youtube_api import YouTubeAPI
from analytics import AnalyticsEngine
from trending_ai import TrendingAI

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///creatorai.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
}

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize engines
youtube_api = None
ai_engine = None
analytics_engine = None
trending_ai = None

def initialize_engines():
    """Initialize all AI and API engines"""
    global youtube_api, ai_engine, analytics_engine, trending_ai

    try:
        youtube_api = YouTubeAPI()
        logger.info("YouTube API initialized")
    except Exception as e:
        logger.warning(f"YouTube API initialization failed: {e}")
        youtube_api = None

    try:
        ai_engine = GroqAIEngine()
        logger.info("Groq AI Engine initialized")
    except Exception as e:
        logger.warning(f"Groq AI Engine initialization failed: {e}")
        ai_engine = None

    analytics_engine = AnalyticsEngine()
    trending_ai = TrendingAI(ai_engine)
    logger.info("All engines initialized")

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=True)
    google_id = db.Column(db.String(100), unique=True, nullable=True)
    password_hash = db.Column(db.String(200), nullable=True)
    profile_picture = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    api_usage_count = db.Column(db.Integer, default=0)
    subscription_tier = db.Column(db.String(20), default='free')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'profile_picture': self.profile_picture,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'subscription_tier': self.subscription_tier,
            'api_usage_count': self.api_usage_count
        }

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# API Usage Tracking
class APIUsage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    endpoint = db.Column(db.String(100), nullable=False)
    parameters = db.Column(db.Text, nullable=True)
    result_summary = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('api_usage', lazy=True))

# Analysis History
class AnalysisHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    analysis_type = db.Column(db.String(50), nullable=False)
    channel_id = db.Column(db.String(50), nullable=True)
    video_id = db.Column(db.String(50), nullable=True)
    input_data = db.Column(db.Text, nullable=True)
    result_data = db.Column(db.Text, nullable=True)
    viral_score = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('analysis_history', lazy=True))

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return render_template('index.html', error="Page not found", user=current_user), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('index.html', error="Server error occurred", user=current_user), 500

# Routes
@app.route('/')
def index():
    """Landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html', user=None)

@app.route('/login')
def login():
    """Login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('login.html', user=None)

@app.route('/auth/google')
def auth_google():
    """Initiate Google OAuth flow"""
    try:
        flow = google_auth()
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        session['oauth_state'] = state
        return redirect(authorization_url)
    except Exception as e:
        logger.error(f"Google auth error: {e}")
        flash('Authentication failed. Please try again.', 'error')
        return redirect(url_for('login'))

@app.route('/auth/google/callback')
def auth_google_callback():
    """Handle Google OAuth callback"""
    try:
        state = session.get('oauth_state')
        if not state or request.args.get('state') != state:
            flash('Invalid OAuth state', 'error')
            return redirect(url_for('login'))

        flow = google_auth()
        flow.fetch_token(
            authorization_response=request.url,
            client_secret=os.environ.get('GOOGLE_CLIENT_SECRET'),
            code=request.args.get('code')
        )

        credentials = flow.credentials
        provider_cfg = get_google_provider_cfg()
        user_info_endpoint = provider_cfg["userinfo_endpoint"]

        user_response = requests.get(user_info_endpoint, headers={
            "Authorization": f"Bearer {credentials.token}"
        })
        user_info = user_response.json()

        user = create_or_update_user(user_info)
        login_user(user)

        flash('Successfully logged in with Google!', 'success')
        return redirect(url_for('dashboard'))

    except Exception as e:
        logger.error(f"Google callback error: {e}")
        flash('Authentication failed. Please try again.', 'error')
        return redirect(url_for('login'))

@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    # Get user's recent analyses
    recent_analyses = AnalysisHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(AnalysisHistory.created_at.desc()).limit(10).all()

    # Get API usage stats
    usage_stats = APIUsage.query.filter_by(user_id=current_user.id).all()

    stats = {
        'total_analyses': len(recent_analyses),
        'total_api_calls': len(usage_stats),
        'viral_scores': [a.viral_score for a in recent_analyses if a.viral_score],
        'recent_analyses': [a.to_dict() for a in recent_analyses]
    }

    return render_template('dashboard.html', user=current_user, stats=stats)

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    usage_stats = APIUsage.query.filter_by(user_id=current_user.id).all()
    analyses = AnalysisHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(AnalysisHistory.created_at.desc()).limit(50).all()

    return render_template('profile.html',
                         user=current_user,
                         usage_stats=usage_stats,
                         analyses=analyses)

# API Endpoints
@app.route('/api/analyze-channel', methods=['POST'])
@login_required
def analyze_channel():
    """Analyze a YouTube channel"""
    try:
        data = request.get_json()
        channel_id = data.get('channel_id')
        channel_url = data.get('channel_url')

        if not channel_id and not channel_url:
            return jsonify({'error': 'Channel ID or URL required'}), 400

        # Extract channel ID from URL if needed
        if channel_url and not channel_id:
            channel_id = youtube_api.extract_channel_id(channel_url) if youtube_api else channel_url

        if not channel_id:
            return jsonify({'error': 'Invalid channel identifier'}), 400

        # Get channel data
        channel_data = youtube_api.get_channel_stats(channel_id) if youtube_api else None

        # Generate AI insights
        insights = {}
        if ai_engine and channel_data:
            insights = ai_engine.analyze_channel(channel_data)

        # Calculate viral score
        viral_score = trending_ai.calculate_viral_score(channel_data) if channel_data else 0

        # Save to history
        history_entry = AnalysisHistory(
            user_id=current_user.id,
            analysis_type='channel',
            channel_id=channel_id,
            input_data=json.dumps({'channel_id': channel_id}),
            result_data=json.dumps({'insights': insights, 'channel_data': channel_data}),
            viral_score=viral_score
        )
        db.session.add(history_entry)
        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'channel_data': channel_data,
            'insights': insights,
            'viral_score': viral_score,
            'history_id': history_entry.id
        })

    except Exception as e:
        logger.error(f"Channel analysis error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-video', methods=['POST'])
@login_required
def analyze_video():
    """Analyze a YouTube video"""
    try:
        data = request.get_json()
        video_id = data.get('video_id')
        video_url = data.get('video_url')

        if not video_id and not video_url:
            return jsonify({'error': 'Video ID or URL required'}), 400

        # Extract video ID from URL if needed
        if video_url and not video_id:
            video_id = youtube_api.extract_video_id(video_url) if youtube_api else video_url

        if not video_id:
            return jsonify({'error': 'Invalid video identifier'}), 400

        # Get video data
        video_data = youtube_api.get_video_stats(video_id) if youtube_api else None

        # Generate AI insights
        insights = {}
        if ai_engine and video_data:
            insights = ai_engine.analyze_video(video_data)

        # Calculate viral potential
        viral_score = trending_ai.predict_viral_potential(video_data) if video_data else 0

        # Save to history
        history_entry = AnalysisHistory(
            user_id=current_user.id,
            analysis_type='video',
            video_id=video_id,
            input_data=json.dumps({'video_id': video_id}),
            result_data=json.dumps({'insights': insights, 'video_data': video_data}),
            viral_score=viral_score
        )
        db.session.add(history_entry)
        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'video_data': video_data,
            'insights': insights,
            'viral_score': viral_score,
            'history_id': history_entry.id
        })

    except Exception as e:
        logger.error(f"Video analysis error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/trending-topics', methods=['GET'])
@login_required
def get_trending_topics():
    """Get AI-predicted trending topics"""
    try:
        category = request.args.get('category', 'all')

        trending = trending_ai.get_trending_predictions(category)

        # Save to history
        history_entry = AnalysisHistory(
            user_id=current_user.id,
            analysis_type='trending',
            input_data=json.dumps({'category': category}),
            result_data=json.dumps(trending)
        )
        db.session.add(history_entry)
        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'trending': trending
        })

    except Exception as e:
        logger.error(f"Trending topics error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-title', methods=['POST'])
@login_required
def generate_title():
    """Generate SEO-optimized video titles"""
    try:
        data = request.get_json()
        topic = data.get('topic')
        niche = data.get('niche', 'general')

        if not topic:
            return jsonify({'error': 'Topic required'}), 400

        titles = []
        if ai_engine:
            titles = ai_engine.generate_seo_titles(topic, niche)

        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'titles': titles
        })

    except Exception as e:
        logger.error(f"Title generation error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/competitor-analysis', methods=['POST'])
@login_required
def competitor_analysis():
    """Analyze competitors"""
    try:
        data = request.get_json()
        channels = data.get('channels', [])

        if not channels:
            return jsonify({'error': 'At least one channel required'}), 400

        analysis = analytics_engine.compare_channels(channels, youtube_api)

        if ai_engine:
            insights = ai_engine.generate_competitor_insights(analysis)
            analysis['ai_insights'] = insights

        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'analysis': analysis
        })

    except Exception as e:
        logger.error(f"Competitor analysis error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/viral-score', methods=['POST'])
@login_required
def calculate_viral_score():
    """Calculate viral score for content"""
    try:
        data = request.get_json()
        content_type = data.get('type')  # 'video' or 'channel'
        identifier = data.get('identifier')

        if not content_type or not identifier:
            return jsonify({'error': 'Type and identifier required'}), 400

        viral_data = trending_ai.detailed_viral_analysis(content_type, identifier, youtube_api)

        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'viral_data': viral_data
        })

    except Exception as e:
        logger.error(f"Viral score error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/monetization-strategy', methods=['POST'])
@login_required
def monetization_strategy():
    """Generate monetization strategy"""
    try:
        data = request.get_json()
        channel_id = data.get('channel_id')

        if not channel_id:
            return jsonify({'error': 'Channel ID required'}), 400

        channel_data = youtube_api.get_channel_stats(channel_id) if youtube_api else None

        strategy = {}
        if ai_engine:
            strategy = ai_engine.generate_monetization_strategy(channel_data)

        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'strategy': strategy
        })

    except Exception as e:
        logger.error(f"Monetization strategy error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/growth-strategy', methods=['POST'])
@login_required
def growth_strategy():
    """Generate AI-powered growth strategy"""
    try:
        data = request.get_json()
        channel_id = data.get('channel_id')
        goals = data.get('goals', [])

        if not channel_id:
            return jsonify({'error': 'Channel ID required'}), 400

        channel_data = youtube_api.get_channel_stats(channel_id) if youtube_api else None

        strategy = {}
        if ai_engine:
            strategy = ai_engine.generate_growth_strategy(channel_data, goals)

        current_user.api_usage_count += 1
        db.session.commit()

        return jsonify({
            'success': True,
            'strategy': strategy
        })

    except Exception as e:
        logger.error(f"Growth strategy error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/<int:analysis_id>')
@login_required
def get_analysis(analysis_id):
    """Get specific analysis from history"""
    analysis = AnalysisHistory.query.filter_by(
        id=analysis_id,
        user_id=current_user.id
    ).first()

    if not analysis:
        return jsonify({'error': 'Analysis not found'}), 404

    return jsonify({
        'success': True,
        'analysis': {
            'id': analysis.id,
            'type': analysis.analysis_type,
            'channel_id': analysis.channel_id,
            'video_id': analysis.video_id,
            'result_data': json.loads(analysis.result_data) if analysis.result_data else None,
            'viral_score': analysis.viral_score,
            'created_at': analysis.created_at.isoformat()
        }
    })

@app.route('/api/history')
@login_required
def get_history():
    """Get user's analysis history"""
    analyses = AnalysisHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(AnalysisHistory.created_at.desc()).limit(100).all()

    return jsonify({
        'success': True,
        'history': [{
            'id': a.id,
            'type': a.analysis_type,
            'channel_id': a.channel_id,
            'video_id': a.video_id,
            'viral_score': a.viral_score,
            'created_at': a.created_at.isoformat()
        } for a in analyses]
    })

# Health check
@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'engines': {
            'youtube_api': youtube_api is not None,
            'ai_engine': ai_engine is not None,
            'analytics_engine': analytics_engine is not None,
            'trending_ai': trending_ai is not None
        }
    })

# Create tables before first request
@app.before_request
def create_tables():
    db.create_all()

# Initialize engines after app is ready
with app.app_context():
    initialize_engines()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)