# CreatorAI Pro MAX 10X

> AI-Powered YouTube Creator Platform - Supercharge your YouTube growth with advanced AI analytics, trend predictions, and viral content optimization.

![Version](https://img.shields.io/badge/version-10X-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## 🚀 Features

### AI-Powered Analytics
- **Channel Analysis** - Deep dive into any YouTube channel's performance
- **Video Analysis** - Predict viral potential for any video
- **Competitor Analysis** - Compare channels and discover opportunities
- **Growth Strategy** - AI-generated personalized growth plans

### Trending Intelligence
- **Trend Predictions** - 7-day AI-powered trend forecasts
- **Hot Topic Detection** - Real-time trending topic identification
- **Viral Score Generator** - 0-100 viral potential scoring
- **Competitor Trend Analysis** - Stay ahead of the competition

### Content Optimization
- **SEO Title Generator** - Click-worthy, SEO-optimized titles
- **Thumbnail Analysis** - Optimization recommendations
- **Description SEO** - Full SEO analysis for video descriptions
- **Tag Suggestions** - AI-powered tag recommendations

### Monetization Tools
- **Revenue Estimation** - Ad revenue predictions
- **Monetization Strategy** - Personalized revenue roadmap
- **Sponsorship Readiness** - Brand deal readiness score
- **Revenue Stream Diversification** - Multiple income strategies

## 📦 Installation

### Prerequisites
- Python 3.9+
- pip (Python package manager)
- YouTube Data API Key (optional but recommended)
- Groq API Key (optional but recommended)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/creatorai-pro-max.git
cd CreatorAI_Pro_MAX
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your API keys
nano .env
```

5. **Get your API keys**

   - **Groq API Key**: [Get from Groq Console](https://console.groq.com)
   - **YouTube Data API v3**: [Get from Google Cloud Console](https://console.cloud.google.com)
   - **Google OAuth**: [Get from Google Cloud Console](https://console.cloud.google.com)

6. **Run the application**
```bash
python app.py
```

7. **Open in browser**
Navigate to `http://localhost:5000`

## 🔐 Environment Variables

Create a `.env` file in the root directory:

```env
# Groq AI API Key (Required for AI features)
GROQ_API_KEY=your_groq_api_key_here

# YouTube Data API v3 Key (Required for channel/video data)
YOUTUBE_API_KEY=your_youtube_api_key_here

# Google OAuth Credentials (Required for login)
GOOGLE_CLIENT_ID=your_google_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_google_client_secret

# Flask Configuration
SECRET_KEY=your_super_secret_random_key_change_this
FLASK_ENV=development
FLASK_DEBUG=True

# Database
DATABASE_URL=sqlite:///creatorai.db
```

## 🛠️ API Endpoints

### Channel Analysis
```
POST /api/analyze-channel
Body: { "channel_id": "UC...", "channel_url": "https://..." }
```

### Video Analysis
```
POST /api/analyze-video
Body: { "video_id": "dQw4w9WgXcQ", "video_url": "https://..." }
```

### Trending Topics
```
GET /api/trending-topics?category=technology
```

### Title Generation
```
POST /api/generate-title
Body: { "topic": "Python tutorial", "niche": "programming" }
```

### Competitor Analysis
```
POST /api/competitor-analysis
Body: { "channels": ["UCxxx", "Ucyyy"] }
```

### Viral Score
```
POST /api/viral-score
Body: { "type": "video", "identifier": "dQw4w9WgXcQ" }
```

### Monetization Strategy
```
POST /api/monetization-strategy
Body: { "channel_id": "UC..." }
```

### Growth Strategy
```
POST /api/growth-strategy
Body: { "channel_id": "UC...", "goals": ["subscribers", "engagement"] }
```

## 🎨 UI Features

### Design System
- **Dark Mode** - Premium dark theme with neon accents
- **Glassmorphism** - Modern glass-effect cards
- **Neon Gradients** - Vibrant gradient accents
- **Responsive** - Works on all devices

### Dashboard Components
- Real-time viral score gauges
- Interactive charts (Chart.js)
- Animated transitions
- Toast notifications

## 📊 Architecture

```
CreatorAI_Pro_MAX/
├── app.py                 # Main Flask application
├── auth.py               # Google OAuth authentication
├── ai_engine.py          # Groq AI integration
├── youtube_api.py        # YouTube Data API v3
├── analytics.py          # Analytics engine
├── trending_ai.py        # AI trend predictions
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── history.json          # Analysis history storage
├── templates/            # HTML templates
│   ├── index.html        # Landing page
│   ├── dashboard.html    # Main dashboard
│   ├── login.html        # Login page
│   └── profile.html      # User profile
├── static/               # Static assets
│   ├── style.css         # Global styles
│   └── app.js            # Frontend JavaScript
└── README.md             # Documentation
```

## 🤖 AI Models

### Groq Integration
- **Model**: llama-3.3-70b-versatile
- **Use Cases**: Content analysis, title generation, trend predictions
- **Fallback Mode**: Built-in mock responses when API unavailable

### YouTube Data API v3
- **Channel Stats**: Subscribers, views, videos
- **Video Data**: Views, likes, comments, engagement
- **Search**: Trending videos, category data

## 🔒 Security

- Environment variables for all secrets
- OAuth 2.0 for Google authentication
- SQL injection protection (SQLAlchemy ORM)
- CSRF protection enabled
- Secure password hashing

## 📱 Mobile Support

Fully responsive design works on:
- Desktop browsers
- Tablets
- Mobile phones
- Progressive Web App ready

## 🧪 Testing

Run tests:
```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest tests/
```

## 🚀 Deployment

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

### Production (Gunicorn)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Platforms
- Heroku
- Railway
- Render
- DigitalOcean App Platform
- AWS Elastic Beanstalk

## 📈 Performance

- Response time: < 200ms for most API calls
- Chart rendering: < 100ms
- Memory usage: ~100MB baseline
- CPU: Minimal (AI processing is async)

## 🐛 Troubleshooting

### Common Issues

**"API key not configured"**
- Make sure your `.env` file exists
- Verify API keys are correct
- Check for typos in variable names

**"YouTube API quota exceeded"**
- Reduce API calls
- Implement caching
- Request higher quota from Google

**"Groq API error"**
- Check API key validity
- Verify internet connection
- Check Groq service status

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🙏 Acknowledgments

- Groq for fast AI inference
- YouTube Data API
- Google OAuth
- Chart.js for visualizations
- Flask framework

## 📞 Support

- Create an issue on GitHub
- Email: support@creatorai.pro
- Documentation: [docs.creatorai.pro](https://docs.creatorai.pro)

---

<p align="center">
  <strong>CreatorAI Pro MAX 10X</strong> - Powered by Groq AI & YouTube Data API
</p>
