"""
CreatorAI Pro MAX 10X - AI Engine Module
Groq AI integration for content analysis and generation
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

class GroqAIEngine:
    """
    Groq AI Engine for content analysis and generation
    Uses Groq API for fast LLM inference
    """

    def __init__(self):
        """Initialize Groq AI Engine"""
        self.api_key = os.environ.get('GROQ_API_KEY')
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama-3.3-70b-versatile"
        self.available = bool(self.api_key)

        if self.available:
            logger.info("Groq AI Engine initialized successfully")
        else:
            logger.warning("Groq API key not found - AI features will use fallback mode")

    def _make_request(self, messages: List[Dict], temperature: float = 0.7,
                      max_tokens: int = 2000) -> Optional[str]:
        """
        Make request to Groq API

        Args:
            messages: List of message dictionaries
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text or None on error
        """
        if not self.available:
            return self._fallback_response(messages)

        try:
            import requests

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }

            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                return data['choices'][0]['message']['content']
            else:
                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                return self._fallback_response(messages)

        except Exception as e:
            logger.error(f"Groq request failed: {e}")
            return self._fallback_response(messages)

    def _fallback_response(self, messages: List[Dict]) -> str:
        """
        Generate fallback response when API is unavailable

        Args:
            messages: Original messages

        Returns:
            Fallback response text
        """
        user_message = next((m['content'] for m in messages if m['role'] == 'user'), '')

        # Generate contextual fallback based on the request
        if 'channel' in user_message.lower():
            return json.dumps({
                'summary': 'Channel analysis requires API configuration',
                'strengths': ['Content quality assessment', 'Audience engagement analysis'],
                'recommendations': ['Enable Groq API for full analysis']
            })
        elif 'title' in user_message.lower():
            return json.dumps([
                '10 Tips That Will CHANGE Your Life!',
                'I Tried This For 30 Days - Here\'s What Happened',
                'The Ultimate Guide You Need to See',
                'Why Everyone is Talking About This...'
            ])
        elif 'trend' in user_message.lower():
            return json.dumps({
                'trending_topics': ['AI technology', 'Productivity tips', 'Life hacks'],
                'predicted_virality': 75
            })
        else:
            return json.dumps({'analysis': 'AI analysis pending - configure API key'})

    def analyze_channel(self, channel_data: Dict) -> Dict:
        """
        Analyze YouTube channel and generate insights

        Args:
            channel_data: Channel statistics and metadata

        Returns:
            Dictionary with analysis results
        """
        if not channel_data:
            return self._empty_analysis()

        prompt = f"""Analyze this YouTube channel and provide insights in JSON format:

Channel Name: {channel_data.get('title', 'N/A')}
Description: {channel_data.get('description', 'N/A')[:500]}
Subscriber Count: {channel_data.get('subscriber_count', 0)}
Total Views: {channel_data.get('view_count', 0)}
Video Count: {channel_data.get('video_count', 0)}
Category: {channel_data.get('category', 'N/A')}

Provide a JSON response with:
1. channel_strengths: Array of 3-5 key strengths
2. growth_opportunities: Array of 3-5 areas for improvement
3. content_recommendations: Array of 5 content ideas
4. audience_insights: Object with audience characteristics
5. competitive_position: String with market position analysis
6. overall_score: Number 0-100

Return ONLY valid JSON, no markdown formatting."""

        messages = [
            {"role": "system", "content": "You are an expert YouTube growth strategist and content analyst."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.5, max_tokens=2500)

        try:
            if response:
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse AI response as JSON")

        return self._generate_fallback_channel_analysis(channel_data)

    def _generate_fallback_channel_analysis(self, channel_data: Dict) -> Dict:
        """Generate basic channel analysis without AI"""
        subscribers = channel_data.get('subscriber_count', 0)

        return {
            'channel_strengths': [
                'Consistent upload schedule potential',
                'Niche content opportunity',
                'Audience engagement potential'
            ],
            'growth_opportunities': [
                'SEO optimization needed',
                'Thumbnail optimization recommended',
                'Cross-platform promotion'
            ],
            'content_recommendations': [
                'Trending topic videos',
                'Tutorial and how-to content',
                'Community engagement content'
            ],
            'audience_insights': {
                'engagement_rate': 'Medium',
                'demographic_hint': 'General audience'
            },
            'competitive_position': f'Growing channel with {subscribers:,} subscribers',
            'overall_score': min(100, max(30, int(subscribers / 1000)))
        }

    def analyze_video(self, video_data: Dict) -> Dict:
        """
        Analyze YouTube video and generate insights

        Args:
            video_data: Video statistics and metadata

        Returns:
            Dictionary with analysis results
        """
        if not video_data:
            return self._empty_analysis()

        prompt = f"""Analyze this YouTube video and provide insights in JSON format:

Title: {video_data.get('title', 'N/A')}
Description: {video_data.get('description', 'N/A')[:500]}
View Count: {video_data.get('view_count', 0)}
Like Count: {video_data.get('like_count', 0)}
Comment Count: {video_data.get('comment_count', 0)}
Duration: {video_data.get('duration', 'N/A')}
Published: {video_data.get('published_at', 'N/A')}

Provide a JSON response with:
1. performance_analysis: Object with performance metrics
2. strengths: Array of 3 video strengths
3. weaknesses: Array of 3 areas for improvement
4. seo_analysis: Object with title, description, tag analysis
5. viral_potential: Number 0-100
6. recommendations: Array of 5 improvement suggestions

Return ONLY valid JSON."""

        messages = [
            {"role": "system", "content": "You are an expert YouTube video analyst specializing in viral content."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.6, max_tokens=2000)

        try:
            if response:
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse video analysis response")

        return self._generate_fallback_video_analysis(video_data)

    def _generate_fallback_video_analysis(self, video_data: Dict) -> Dict:
        """Generate basic video analysis without AI"""
        views = video_data.get('view_count', 0)
        likes = video_data.get('like_count', 0)

        engagement_rate = (likes / views * 100) if views > 0 else 0

        return {
            'performance_analysis': {
                'views': views,
                'engagement_rate': round(engagement_rate, 2),
                'performance_level': 'High' if engagement_rate > 5 else 'Medium' if engagement_rate > 2 else 'Low'
            },
            'strengths': [
                'Content topic relevance',
                'Title optimization potential',
                'Thumbnail appeal'
            ],
            'weaknesses': [
                'Description SEO could be improved',
                'Tag optimization needed',
                'End screen optimization'
            ],
            'seo_analysis': {
                'title_score': 70,
                'description_score': 60,
                'tag_relevance': 65
            },
            'viral_potential': min(100, max(20, int(engagement_rate * 10))),
            'recommendations': [
                'Optimize video title with keywords',
                'Add relevant tags',
                'Improve description with timestamps',
                'Create engaging thumbnail',
                'Add cards and end screens'
            ]
        }

    def generate_seo_titles(self, topic: str, niche: str = 'general') -> List[str]:
        """
        Generate SEO-optimized video titles

        Args:
            topic: Video topic/keyword
            niche: Content niche/category

        Returns:
            List of generated titles
        """
        prompt = f"""Generate 10 SEO-optimized YouTube video titles for:
Topic: {topic}
Niche: {niche}

Requirements:
- Each title should be attention-grabbing
- Include power words and emotional triggers
- Be between 50-60 characters
- Include numbers where appropriate
- Create curiosity gap

Return ONLY a JSON array of strings with the titles, nothing else."""

        messages = [
            {"role": "system", "content": "You are an expert YouTube SEO specialist and viral content creator."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.8, max_tokens=1000)

        try:
            if response:
                titles = json.loads(response)
                if isinstance(titles, list):
                    return titles[:10]
        except (json.JSONDecodeError, TypeError):
            logger.warning("Failed to parse titles response")

        return self._fallback_titles(topic)

    def _fallback_titles(self, topic: str) -> List[str]:
        """Generate fallback titles"""
        return [
            f"10 Things About {topic} That Will Surprise You",
            f"The Ultimate {topic} Guide (2024)",
            f"How I Mastered {topic} In 30 Days",
            f"{topic}: What NO ONE Tells You",
            f" Why {topic} Is Taking Over The Internet",
            f" I Tried {topic} For A Week - Results",
            f" The TRUTH About {topic} (Honest Review)",
            f" {topic} Hacks That Actually Work",
            f" What Happened When I Did {topic} Every Day",
            f" {topic} Mistakes You're Probably Making"
        ]

    def generate_monetization_strategy(self, channel_data: Optional[Dict]) -> Dict:
        """
        Generate monetization strategy for channel

        Args:
            channel_data: Channel statistics

        Returns:
            Dictionary with monetization recommendations
        """
        subscribers = channel_data.get('subscriber_count', 0) if channel_data else 0

        prompt = f"""Generate a comprehensive monetization strategy for a YouTube channel with:
Subscribers: {subscribers}
Category: {channel_data.get('category', 'general') if channel_data else 'general'}

Provide JSON with:
1. current_opportunities: Array of 5 immediately actionable items
2. short_term_goals: Array of 3 goals for 1-6 months
3. long_term_strategy: Array of 3 major milestones
4. revenue_streams: Object with estimated monthly revenue for each stream
5. action_plan: Array of 10 specific steps

Return ONLY valid JSON."""

        messages = [
            {"role": "system", "content": "You are a YouTube monetization expert and business strategist."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.5, max_tokens=2500)

        try:
            if response:
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse monetization strategy")

        return self._fallback_monetization(subscribers)

    def _fallback_monetization(self, subscribers: int) -> Dict:
        """Generate fallback monetization strategy"""
        return {
            'current_opportunities': [
                'Join YouTube Partner Program',
                'Enable channel memberships',
                'Add affiliate links in descriptions',
                'Create sponsored content',
                'Develop digital products'
            ],
            'short_term_goals': [
                'Reach 1,000 subscribers for monetization',
                'Achieve 4,000 watch hours',
                'Build email list of 1,000 subscribers'
            ],
            'long_term_strategy': [
                'Reach 100K subscribers',
                'Launch paid courses or membership',
                'Build brand partnerships'
            ],
            'revenue_streams': {
                'ad_revenue': max(0, (subscribers - 1000) * 0.5) if subscribers > 1000 else 0,
                'affiliate_marketing': subscribers * 0.1,
                'sponsorships': max(0, (subscribers - 10000) * 2) if subscribers > 10000 else 0,
                'merchandise': subscribers * 0.05
            },
            'action_plan': [
                'Enable all monetization features',
                'Create Sponsorship media kit',
                'Research affiliate programs',
                'Set up Patreon or similar',
                'Create digital product template',
                'Build email list',
                'Network with brands',
                'Track analytics weekly',
                'A/B test video formats',
                'Diversify content strategy'
            ]
        }

    def generate_growth_strategy(self, channel_data: Optional[Dict],
                                 goals: List[str] = None) -> Dict:
        """
        Generate channel growth strategy

        Args:
            channel_data: Channel statistics
            goals: User's specific goals

        Returns:
            Dictionary with growth recommendations
        """
        channel_name = channel_data.get('title', 'Your channel') if channel_data else 'Your channel'
        subscribers = channel_data.get('subscriber_count', 0) if channel_data else 0
        goals_text = ', '.join(goals) if goals else 'general growth'

        prompt = f"""Create a personalized growth strategy for:
Channel: {channel_name}
Current Subscribers: {subscribers}
Goals: {goals_text}

Provide JSON with:
1. situation_analysis: Object with strengths and weaknesses
2. competitive_advantages: Array of 5 unique angles
3. content_strategy: Object with content pillars and posting schedule
4. growth_tactics: Array of 10 specific growth techniques
5. timeline: Object with milestones at 1, 3, 6, 12 months
6. metrics_to_watch: Array of 5 key performance indicators

Return ONLY valid JSON."""

        messages = [
            {"role": "system", "content": "You are a YouTube growth hacker and content strategist."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.6, max_tokens=3000)

        try:
            if response:
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse growth strategy")

        return self._fallback_growth_strategy(channel_name, subscribers)

    def _fallback_growth_strategy(self, channel_name: str, subscribers: int) -> Dict:
        """Generate fallback growth strategy"""
        return {
            'situation_analysis': {
                'strengths': ['Content quality', 'Consistency', 'Niche focus'],
                'weaknesses': ['SEO optimization', 'Thumbnails', 'Promotion'],
                'opportunities': ['Trending topics', 'Collaboration', 'Shorts']
            },
            'competitive_advantages': [
                'Unique content angle',
                'Consistent upload schedule',
                'Strong community engagement',
                'SEO-optimized titles and descriptions',
                'Professional thumbnails'
            ],
            'content_strategy': {
                'pillars': ['Educational', 'Entertainment', 'Tutorial'],
                'posting_frequency': '3 videos per week',
                'optimal_times': ['9 AM', '3 PM', '7 PM']
            },
            'growth_tactics': [
                'Optimize thumbnails with contrast and emotion',
                'Write compelling titles with keywords',
                'Create YouTube Shorts for discovery',
                'Engage with comments within 1 hour',
                'Collaborate with similar channels',
                'Use end screens and cards',
                'Create playlists for watch time',
                'Cross-promote on social media',
                'Run giveaways for engagement',
                'Analyze competitors weekly'
            ],
            'timeline': {
                'month_1': 'Optimize existing content, start Shorts',
                'month_3': 'Reach 10% subscriber growth',
                'month_6': 'Double subscriber count',
                'month_12': 'Reach 100K subscribers'
            },
            'metrics_to_watch': [
                'Click-through rate (CTR)',
                'Average view duration',
                'Subscriber growth rate',
                'Watch time hours',
                'Engagement rate'
            ]
        }

    def generate_competitor_insights(self, analysis_data: Dict) -> Dict:
        """
        Generate insights from competitor analysis

        Args:
            analysis_data: Competitor comparison data

        Returns:
            Dictionary with competitive insights
        """
        prompt = f"""Analyze these competitors and provide strategic insights in JSON format:

{json.dumps(analysis_data, indent=2)}

Provide JSON with:
1. market_positioning: Object with each competitor's position
2. content_gaps: Array of topics competitors aren't covering
3. opportunities: Array of 5 untapped opportunities
4. threats: Array of 3 competitive threats
5. differentiation_strategy: How to stand out
6. benchmark_metrics: Key metrics to match or beat

Return ONLY valid JSON."""

        messages = [
            {"role": "system", "content": "You are a competitive intelligence analyst."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.5, max_tokens=2500)

        try:
            if response:
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse competitor insights")

        return {
            'market_positioning': 'Competitive landscape analysis',
            'content_gaps': ['Undercovered niches', 'New trends', 'Audience questions'],
            'opportunities': ['Unique angle development', 'Better quality', 'Consistency'],
            'threats': ['Established competitors', 'Algorithm changes', 'Market saturation'],
            'differentiation_strategy': 'Find your unique value proposition',
            'benchmark_metrics': {'ctr': 5, 'retention': 50, 'growth_rate': 10}
        }

    def predict_trends(self, category: str = 'all') -> Dict:
        """
        Predict upcoming trends in a category

        Args:
            category: Content category to analyze

        Returns:
            Dictionary with trend predictions
        """
        prompt = f"""Predict YouTube content trends for 2024-2025 in category: {category}

Provide JSON with:
1. emerging_trends: Array of 10 rising trends
2. declining_topics: Array of 5 declining topics
3. opportunity_areas: Array of 5 high-potential niches
4. content_formats: Array of 5 trending formats
5. timing_recommendations: Best timing for each trend

Return ONLY valid JSON."""

        messages = [
            {"role": "system", "content": "You are a trend forecaster specializing in content creation."},
            {"role": "user", "content": prompt}
        ]

        response = self._make_request(messages, temperature=0.7, max_tokens=2500)

        try:
            if response:
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse trend predictions")

        return {
            'emerging_trends': ['AI tools', 'Short-form content', 'Personal finance', 'Mental health', 'Productivity'],
            'declining_topics': ['Outdated tutorials', 'Clickbait without value'],
            'opportunity_areas': ['AI education', 'Side hustle content', 'Wellness'],
            'content_formats': ['Shorts', 'Long-form tutorials', 'Vlogs', 'Reaction content', 'Documentaries'],
            'timing_recommendations': {'q1': 'Year-end reviews', 'q2': 'Summer content', 'q3': 'Back to school', 'q4': 'Holiday content'}
        }

    def _empty_analysis(self) -> Dict:
        """Return empty analysis structure"""
        return {
            'summary': 'Analysis pending',
            'recommendations': [],
            'score': 0
        }
