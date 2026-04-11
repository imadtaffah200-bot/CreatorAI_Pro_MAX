"""
CreatorAI Pro MAX 10X - Trending AI Module
AI-powered trend prediction and viral content analysis
"""

import json
import logging
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import Counter

logger = logging.getLogger(__name__)

class TrendingAI:
    """
    AI-powered trending prediction and viral content scoring system
    """

    # Predefined trending topics for fallback
    TRENDING_TOPICS = {
        'technology': [
            'AI tools', 'ChatGPT alternatives', 'Productivity apps', 'Tech reviews',
            'Coding tutorials', 'Tech news', 'Gadgets', 'Software comparisons'
        ],
        'lifestyle': [
            'Morning routines', 'Work from home', 'Minimalism', 'Home organization',
            'Self-care', 'Fitness tips', 'Budgeting', 'Meal prep'
        ],
        'entertainment': [
            'Movie reviews', 'Gaming highlights', 'Music reactions', 'Celebrity news',
            'TV show theories', 'Anime analysis', 'Stream highlights'
        ],
        'education': [
            'Study tips', 'Language learning', 'Online courses', 'Career advice',
            'Skill development', 'Exam prep', 'Learning hacks'
        ],
        'business': [
            'Startup tips', 'Side hustles', 'Investment basics', 'Marketing strategies',
            'E-commerce', 'Personal finance', 'Remote work'
        ],
        'general': [
            'Life hacks', 'DIY projects', 'Travel vlogs', 'Food recipes',
            'Parenting tips', 'Pet care', 'Fashion tips', 'Beauty tutorials'
        ]
    }

    # Power words that increase engagement
    POWER_WORDS = [
        'ultimate', 'complete', 'essential', 'powerful', 'secret', 'proven',
        'shocking', 'amazing', 'incredible', 'transform', 'master', 'perfect',
        'guaranteed', 'exclusive', 'breakthrough', 'revolutionary'
    ]

    def __init__(self, ai_engine: Any = None):
        """
        Initialize Trending AI

        Args:
            ai_engine: Optional GroqAIEngine instance
        """
        self.ai_engine = ai_engine
        logger.info("Trending AI initialized")

    def calculate_viral_score(self, channel_data: Optional[Dict]) -> int:
        """
        Calculate overall viral score for a channel (0-100)

        Args:
            channel_data: Channel statistics

        Returns:
            Viral score 0-100
        """
        if not channel_data:
            return 50

        subscribers = channel_data.get('subscriber_count', 0)
        total_views = channel_data.get('view_count', 0)
        video_count = channel_data.get('video_count', 0)

        # Calculate components
        growth_component = self._calculate_growth_component(channel_data)
        engagement_component = self._calculate_engagement_component(channel_data)
        content_component = self._calculate_content_component(channel_data)
        consistency_component = self._calculate_consistency_component(channel_data)

        # Weighted average
        score = (
            growth_component * 0.30 +
            engagement_component * 0.25 +
            content_component * 0.25 +
            consistency_component * 0.20
        )

        return min(100, max(0, int(score)))

    def _calculate_growth_component(self, channel_data: Dict) -> float:
        """Calculate growth potential component"""
        subscribers = channel_data.get('subscriber_count', 0)
        total_views = channel_data.get('view_count', 0)

        if total_views == 0:
            return 30

        # Subscriber velocity (subscribers per million views)
        velocity = (subscribers / total_views) * 1000000

        if velocity > 100:
            return 95
        elif velocity > 50:
            return 80
        elif velocity > 20:
            return 65
        elif velocity > 10:
            return 50
        else:
            return 35

    def _calculate_engagement_component(self, channel_data: Dict) -> float:
        """Calculate engagement component"""
        total_views = channel_data.get('view_count', 0)

        # Use subscriber ratio as engagement proxy
        subscribers = channel_data.get('subscriber_count', 0)

        if total_views == 0:
            return 40

        ratio = (subscribers / total_views) * 100

        if ratio > 20:
            return 90
        elif ratio > 10:
            return 75
        elif ratio > 5:
            return 60
        elif ratio > 1:
            return 45
        else:
            return 30

    def _calculate_content_component(self, channel_data: Dict) -> float:
        """Calculate content quality component"""
        video_count = channel_data.get('video_count', 0)
        subscribers = channel_data.get('subscriber_count', 0)

        if video_count == 0:
            return 30

        # Videos per 1000 subscribers
        vpk = (video_count / max(1, subscribers / 1000))

        if vpk < 1:
            return 40
        elif vpk < 5:
            return 60
        elif vpk < 20:
            return 75
        else:
            return 85

    def _calculate_consistency_component(self, channel_data: Dict) -> float:
        """Calculate consistency component"""
        # Check published date
        published = channel_data.get('published_at', '')

        try:
            if published:
                created = datetime.fromisoformat(published.replace('Z', '+00:00'))
                age_days = (datetime.now() - created).days

                # Very new channels or very old channels
                if 365 > age_days > 90:
                    return 80
                elif age_days <= 90:
                    return 60  # Too new to establish pattern
                else:
                    return 70
        except (ValueError, TypeError):
            pass

        return 50

    def predict_viral_potential(self, video_data: Optional[Dict]) -> int:
        """
        Predict viral potential for a video (0-100)

        Args:
            video_data: Video statistics

        Returns:
            Viral potential score
        """
        if not video_data:
            return 30

        views = video_data.get('view_count', 0)
        likes = video_data.get('like_count', 0)
        comments = video_data.get('comment_count', 0)

        # Engagement rate
        engagement_rate = 0
        if views > 0:
            engagement_rate = ((likes + comments) / views) * 100

        # Title analysis
        title_score = self._analyze_title_score(video_data.get('title', ''))

        # Content factors
        duration = video_data.get('duration', '0:00')
        duration_score = self._analyze_duration(duration)

        # Calculate composite score
        score = (
            engagement_rate * 3 +
            title_score * 0.3 +
            duration_score * 0.3
        )

        return min(100, max(0, int(score)))

    def _analyze_title_score(self, title: str) -> float:
        """Analyze title for viral elements"""
        if not title:
            return 30

        score = 50  # Base score

        # Check for power words
        title_lower = title.lower()
        for word in self.POWER_WORDS:
            if word in title_lower:
                score += 5

        # Check for numbers
        if any(c.isdigit() for c in title):
            score += 10

        # Check for questions
        if '?' in title:
            score += 8

        # Check for brackets
        if '[' in title or '(' in title:
            score += 5

        # Title length optimization (40-60 chars ideal)
        if 40 <= len(title) <= 60:
            score += 10
        elif len(title) < 30:
            score -= 5

        return min(100, max(0, score))

    def _analyze_duration(self, duration: str) -> float:
        """Analyze video duration for optimal engagement"""
        try:
            parts = duration.split(':')
            if len(parts) == 2:
                minutes, seconds = map(int, parts)
                total_seconds = minutes * 60 + seconds
            elif len(parts) == 3:
                hours, minutes, seconds = map(int, parts)
                total_seconds = hours * 3600 + minutes * 60 + seconds
            else:
                return 50

            minutes = total_seconds / 60

            # Optimal durations
            if 8 <= minutes <= 15:
                return 90  # YouTube sweet spot
            elif 4 <= minutes <= 8:
                return 75
            elif 15 <= minutes <= 20:
                return 70
            elif 20 <= minutes <= 30:
                return 55
            elif minutes < 4:
                return 60  # Shorts territory
            else:
                return 40

        except (ValueError, TypeError):
            return 50

    def get_trending_predictions(self, category: str = 'all') -> Dict:
        """
        Get AI-predicted trending topics and content

        Args:
            category: Content category

        Returns:
            Trending predictions dictionary
        """
        # Use AI engine if available
        if self.ai_engine:
            predictions = self.ai_engine.predict_trends(category)
            return predictions

        # Fallback to predefined trends
        return self._generate_fallback_trends(category)

    def _generate_fallback_trends(self, category: str) -> Dict:
        """Generate fallback trending predictions"""
        if category == 'all':
            topics = [topic for topics in self.TRENDING_TOPICS.values() for topic in topics]
        else:
            topics = self.TRENDING_TOPICS.get(category.lower(), self.TRENDING_TOPICS['general'])

        # Select random trending topics
        trending = random.sample(topics, min(8, len(topics)))

        return {
            'trending_topics': trending,
            'trending_formats': [
                'Short-form content',
                'Tutorial videos',
                'Reaction content',
                'Day in the life',
                'Comparison videos'
            ],
            'hot_keywords': self._generate_hot_keywords(),
            'prediction_confidence': 'medium',
            'time_horizon': '7 days'
        }

    def _generate_hot_keywords(self) -> List[str]:
        """Generate currently hot keywords"""
        hot_keywords = [
            'AI tools', 'productivity', 'side hustle', 'tutorial',
            'beginner guide', '2024 trends', 'tips and tricks',
            'behind the scenes', 'day routine', 'money saving'
        ]
        return random.sample(hot_keywords, 5)

    def detect_hot_topics(self, channel_videos: List[Dict] = None) -> List[Dict]:
        """
        Detect hot topics based on video performance

        Args:
            channel_videos: Optional list of channel videos

        Returns:
            List of hot topic dictionaries
        """
        if not channel_videos:
            return self._get_default_hot_topics()

        # Analyze video titles and descriptions for patterns
        topics = []

        for video in channel_videos:
            title = video.get('title', '')
            views = video.get('view_count', 0)

            # Extract potential topics (simple keyword extraction)
            words = [w for w in title.split() if len(w) > 4]
            for word in words[:3]:  # Take top 3 keywords
                topics.append({
                    'keyword': word,
                    'views': views,
                    'title': title
                })

        # Aggregate by topic
        topic_aggregation = {}
        for topic in topics:
            keyword = topic['keyword'].lower()
            if keyword in topic_aggregation:
                topic_aggregation[keyword]['count'] += 1
                topic_aggregation[keyword]['total_views'] += topic['views']
                topic_aggregation[keyword]['examples'].append(topic['title'])
            else:
                topic_aggregation[keyword] = {
                    'keyword': keyword,
                    'count': 1,
                    'total_views': topic['views'],
                    'examples': [topic['title']]
                }

        # Sort by performance
        hot_topics = sorted(
            topic_aggregation.values(),
            key=lambda x: x['total_views'] / max(1, x['count']),
            reverse=True
        )[:10]

        return [{
            'topic': t['keyword'],
            'avg_views': round(t['total_views'] / max(1, t['count']), 0),
            'video_count': t['count'],
            'examples': t['examples'][:3],
            'hot_score': min(100, int(t['total_views'] / 10000))
        } for t in hot_topics]

    def _get_default_hot_topics(self) -> List[Dict]:
        """Get default hot topics when no data available"""
        return [
            {'topic': 'AI tools', 'hot_score': 95, 'avg_views': 500000},
            {'topic': 'Productivity', 'hot_score': 88, 'avg_views': 350000},
            {'topic': 'Tutorial', 'hot_score': 85, 'avg_views': 280000},
            {'topic': 'Tips and tricks', 'hot_score': 82, 'avg_views': 250000},
            {'topic': 'Beginner guide', 'hot_score': 78, 'avg_views': 200000}
        ]

    def generate_viral_title(self, topic: str, style: str = 'engaging') -> str:
        """
        Generate a viral-optimized title

        Args:
            topic: Main topic/keyword
            style: Title style ('engaging', 'educational', 'controversial')

        Returns:
            Generated title
        """
        templates = {
            'engaging': [
                f"10 {topic} Tips That Will CHANGE Your Life",
                f"The ULTIMATE {topic} Guide (2024)",
                f"I Tried {topic} For 30 Days - Results",
                f"Why {topic} Is Taking Over The Internet",
                f"What NO ONE Tells You About {topic}"
            ],
            'educational': [
                f"Complete {topic} Tutorial for Beginners",
                f"Everything You Need to Know About {topic}",
                f"How to Master {topic} in 30 Days",
                f"{topic}: A Step-by-Step Guide",
                f"The Complete {topic} Course"
            ],
            'controversial': [
                f"Is {topic} Actually Worth It? (Honest Review)",
                f"Why You're Doing {topic} Wrong",
                f"The TRUTH About {topic} Nobody Talks About",
                f"{topic} Is Overrated - Here's Why",
                f"What Happened When I Quit {topic}"
            ]
        }

        selected_templates = templates.get(style, templates['engaging'])
        return random.choice(selected_templates)

    def analyze_competitor_trends(self, competitor_data: List[Dict]) -> Dict:
        """
        Analyze trends from competitor channels

        Args:
            competitor_data: List of competitor channel data

        Returns:
            Competitor trend analysis
        """
        if not competitor_data:
            return {
                'emerging_trends': [],
                'content_gaps': [],
                'opportunities': []
            }

        # Analyze common topics
        all_topics = []
        for competitor in competitor_data:
            videos = competitor.get('recent_videos', [])
            for video in videos:
                title = video.get('title', '')
                all_topics.extend(title.split()[:5])

        # Find trending topics
        topic_counts = Counter(all_topics)
        trending = [
            {'topic': topic, 'count': count}
            for topic, count in topic_counts.most_common(20)
            if len(topic) > 3
        ]

        # Identify content gaps
        content_gaps = [
            'Undercovered subtopics in your niche',
            'Different content format not yet explored',
            'Alternative audience segment',
            'Seasonal content opportunity',
            'Collaboration opportunity'
        ]

        # Identify opportunities
        opportunities = [
            'Create comprehensive guide on trending topic',
            'Add unique perspective to popular format',
            'Improve production quality on trending topics',
            'Leverage competitor weaknesses',
            'Fill content gaps with unique angle'
        ]

        return {
            'emerging_trends': trending[:10],
            'content_gaps': content_gaps,
            'opportunities': opportunities,
            'top_performers': self._identify_top_performers(competitor_data)
        }

    def _identify_top_performers(self, competitor_data: List[Dict]) -> List[Dict]:
        """Identify top performing content from competitors"""
        all_videos = []

        for competitor in competitor_data:
            videos = competitor.get('recent_videos', [])
            for video in videos:
                video['competitor'] = competitor.get('title', 'Unknown')
                all_videos.append(video)

        # Sort by views
        top_videos = sorted(
            all_videos,
            key=lambda x: x.get('view_count', 0),
            reverse=True
        )[:10]

        return [{
            'title': v.get('title', 'Unknown'),
            'views': v.get('view_count', 0),
            'competitor': v.get('competitor'),
            'engagement': round(
                (v.get('like_count', 0) + v.get('comment_count', 0)) /
                max(1, v.get('view_count', 1)) * 100,
                2
            )
        } for v in top_videos]

    def detailed_viral_analysis(self, content_type: str, identifier: str,
                                youtube_api: Any = None) -> Dict:
        """
        Perform detailed viral analysis on content

        Args:
            content_type: 'video' or 'channel'
            identifier: Video ID or Channel ID
            youtube_api: YouTube API instance

        Returns:
            Detailed viral analysis
        """
        if content_type == 'video':
            if youtube_api:
                data = youtube_api.get_video_stats(identifier)
            else:
                data = {'id': identifier, 'view_count': 0}

            viral_score = self.predict_viral_potential(data)
            metrics = self.calculate_viral_metrics(data) if data else {}

        else:  # channel
            if youtube_api:
                data = youtube_api.get_channel_stats(identifier)
            else:
                data = {'id': identifier, 'subscriber_count': 0}

            viral_score = self.calculate_viral_score(data)
            metrics = self._channel_viral_metrics(data) if data else {}

        # Generate predictions
        predictions = self._generate_viral_predictions(viral_score)

        return {
            'content_type': content_type,
            'identifier': identifier,
            'viral_score': viral_score,
            'classification': self._classify_score(viral_score),
            'metrics': metrics,
            'predictions': predictions,
            'recommendations': self._generate_viral_recommendations(viral_score, content_type)
        }

    def calculate_viral_metrics(self, video_data: Dict) -> Dict:
        """Calculate detailed viral metrics for video"""
        from analytics import AnalyticsEngine
        engine = AnalyticsEngine()
        return engine.calculate_viral_metrics(video_data)

    def _channel_viral_metrics(self, channel_data: Dict) -> Dict:
        """Calculate viral metrics for channel"""
        return {
            'subscriber_velocity': channel_data.get('subscriber_count', 0) / 1000,
            'growth_rate': 5.0,  # Placeholder
            'content_score': 70,
            'engagement_proxy': 4.5
        }

    def _generate_viral_predictions(self, score: int) -> Dict:
        """Generate predictions based on viral score"""
        if score >= 80:
            return {
                'virality_likelihood': 'Very High',
                'days_to_viral': random.randint(1, 7),
                'expected_multiplier': '10-50x',
                'recommendation': 'Push this content hard'
            }
        elif score >= 60:
            return {
                'virality_likelihood': 'High',
                'days_to_viral': random.randint(7, 21),
                'expected_multiplier': '5-10x',
                'recommendation': 'Optimize and promote'
            }
        elif score >= 40:
            return {
                'virality_likelihood': 'Moderate',
                'days_to_viral': random.randint(21, 60),
                'expected_multiplier': '2-5x',
                'recommendation': 'Steady growth expected'
            }
        else:
            return {
                'virality_likelihood': 'Low',
                'days_to_viral': None,
                'expected_multiplier': '1-2x',
                'recommendation': 'Focus on audience retention'
            }

    def _classify_score(self, score: int) -> str:
        """Classify viral score"""
        if score >= 80:
            return 'Exceptional'
        elif score >= 60:
            return 'High'
        elif score >= 40:
            return 'Moderate'
        elif score >= 20:
            return 'Low'
        else:
            return 'Minimal'

    def _generate_viral_recommendations(self, score: int, content_type: str) -> List[Dict]:
        """Generate recommendations based on viral score"""
        recommendations = []

        if score < 60:
            recommendations.append({
                'priority': 1,
                'title': 'Optimize Thumbnail',
                'description': 'Create high-contrast thumbnail with emotional trigger'
            })

        if score < 50:
            recommendations.append({
                'priority': 2,
                'title': 'Improve Title',
                'description': 'Add power words and numbers to increase CTR'
            })

        if score < 70:
            recommendations.append({
                'priority': 3,
                'title': 'Add Call-to-Action',
                'description': 'Include engagement CTAs throughout the video'
            })

        recommendations.extend([
            {
                'priority': 4,
                'title': 'Cross-Promote',
                'description': 'Share on social media platforms'
            },
            {
                'priority': 5,
                'title': 'Community Engagement',
                'description': 'Respond to comments early to boost algorithm'
            }
        ])

        return recommendations
