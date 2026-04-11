"""
CreatorAI Pro MAX 10X - Analytics Engine Module
Comprehensive analytics and competitor analysis system
"""

import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)

class AnalyticsEngine:
    """
    Analytics engine for YouTube channel and video performance analysis
    """

    def __init__(self):
        """Initialize analytics engine"""
        logger.info("Analytics Engine initialized")

    def analyze_channel_performance(self, channel_data: Dict,
                                     video_history: List[Dict] = None) -> Dict:
        """
        Analyze overall channel performance

        Args:
            channel_data: Channel statistics
            video_history: Optional list of video data

        Returns:
            Comprehensive performance analysis
        """
        if not channel_data:
            return self._empty_analysis()

        subscribers = channel_data.get('subscriber_count', 0)
        total_views = channel_data.get('view_count', 0)
        video_count = channel_data.get('video_count', 0)

        # Calculate key metrics
        avg_views_per_video = total_views / video_count if video_count > 0 else 0
        subscriber_ratio = subscribers / total_views if total_views > 0 else 0

        # Calculate growth potential score
        growth_potential = self._calculate_growth_potential(channel_data)

        # Engagement analysis
        engagement = self._analyze_engagement(video_history) if video_history else {}

        return {
            'overview': {
                'total_subscribers': subscribers,
                'total_views': total_views,
                'total_videos': video_count,
                'avg_views_per_video': round(avg_views_per_video, 0),
                'subscriber_ratio': round(subscriber_ratio * 100, 2),
                'channel_category': channel_data.get('category', 'General')
            },
            'performance_score': {
                'overall': round((growth_potential + engagement.get('score', 50)) / 2, 1),
                'growth_potential': growth_potential,
                'engagement_score': engagement.get('score', 50),
                'consistency_score': self._calculate_consistency_score(video_history)
            },
            'recommendations': self._generate_recommendations(channel_data, engagement),
            'detailed_metrics': {
                'views_analysis': self._analyze_views_distribution(video_history),
                'engagement_details': engagement,
                'upload_pattern': self._analyze_upload_pattern(video_history)
            }
        }

    def _calculate_growth_potential(self, channel_data: Dict) -> float:
        """Calculate channel growth potential score (0-100)"""
        subscribers = channel_data.get('subscriber_count', 0)
        total_views = channel_data.get('view_count', 0)
        video_count = channel_data.get('video_count', 0)

        # Factor 1: Subscriber to view ratio (higher is better)
        if total_views > 0:
            sub_ratio = (subscribers / total_views) * 100
            ratio_score = min(40, sub_ratio * 10)  # Max 40 points
        else:
            ratio_score = 0

        # Factor 2: Content output consistency
        if video_count > 0 and subscribers > 0:
            vpr = video_count / (subscribers / 1000)  # Videos per 1K subscribers
            output_score = min(30, vpr * 5)  # Max 30 points
        else:
            output_score = 10

        # Factor 3: View velocity (views per video per time)
        if video_count > 0:
            avg_views = total_views / video_count
            velocity_score = min(30, avg_views / 1000)  # Max 30 points
        else:
            velocity_score = 0

        return round(ratio_score + output_score + velocity_score, 1)

    def _analyze_engagement(self, video_history: List[Dict]) -> Dict:
        """Analyze engagement metrics across videos"""
        if not video_history:
            return {'score': 50, 'details': {}}

        total_engagement = 0
        engagement_rates = []

        for video in video_history:
            views = video.get('view_count', 0)
            likes = video.get('like_count', 0)
            comments = video.get('comment_count', 0)

            if views > 0:
                rate = ((likes + comments) / views) * 100
                engagement_rates.append(rate)
                total_engagement += rate

        avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0

        # Score engagement (industry average is ~3-5%)
        if avg_engagement >= 10:
            score = 90
        elif avg_engagement >= 5:
            score = 75
        elif avg_engagement >= 3:
            score = 60
        elif avg_engagement >= 1:
            score = 40
        else:
            score = 20

        return {
            'score': score,
            'avg_rate': round(avg_engagement, 2),
            'min_rate': round(min(engagement_rates) if engagement_rates else 0, 2),
            'max_rate': round(max(engagement_rates) if engagement_rates else 0, 2),
            'total_videos_analyzed': len(video_history)
        }

    def _calculate_consistency_score(self, video_history: List[Dict]) -> int:
        """Calculate upload consistency score"""
        if not video_history or len(video_history) < 2:
            return 50

        # Sort by publish date
        sorted_videos = sorted(
            video_history,
            key=lambda x: x.get('published_at', ''),
            reverse=True
        )

        # Calculate intervals between uploads
        intervals = []
        for i in range(len(sorted_videos) - 1):
            try:
                date1 = datetime.fromisoformat(sorted_videos[i].get('published_at', '').replace('Z', '+00:00'))
                date2 = datetime.fromisoformat(sorted_videos[i + 1].get('published_at', '').replace('Z', '+00:00'))
                interval = abs((date1 - date2).days)
                intervals.append(interval)
            except (ValueError, TypeError):
                continue

        if not intervals:
            return 50

        avg_interval = sum(intervals) / len(intervals)

        # Score based on consistency
        if avg_interval <= 3:
            return 95
        elif avg_interval <= 7:
            return 85
        elif avg_interval <= 14:
            return 70
        elif avg_interval <= 30:
            return 55
        else:
            return 35

    def _analyze_views_distribution(self, video_history: List[Dict]) -> Dict:
        """Analyze views distribution across videos"""
        if not video_history:
            return {}

        views = [v.get('view_count', 0) for v in video_history]
        views.sort(reverse=True)

        total_views = sum(views)
        count = len(views)

        return {
            'total_views': total_views,
            'average_views': round(total_views / count if count > 0 else 0, 0),
            'median_views': views[count // 2] if count > 0 else 0,
            'top_10_percent_avg': round(sum(views[:max(1, count // 10)]) / max(1, count // 10), 0) if views else 0,
            'bottom_50_percent_avg': round(sum(views[count // 2:]) / max(1, count // 2), 0) if views else 0,
            'views_disparity_ratio': round(views[0] / views[-1], 1) if views and views[-1] > 0 else 0
        }

    def _analyze_upload_pattern(self, video_history: List[Dict]) -> Dict:
        """Analyze optimal upload times and patterns"""
        if not video_history:
            return {}

        # Day of week analysis
        day_counts = defaultdict(int)
        hour_counts = defaultdict(int)

        for video in video_history:
            try:
                pub_date = datetime.fromisoformat(
                    video.get('published_at', '').replace('Z', '+00:00')
                )
                day_counts[pub_date.strftime('%A')] += 1
                hour_counts[pub_date.hour] += 1
            except (ValueError, TypeError):
                continue

        # Find best days and hours
        best_days = sorted(day_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        best_hours = sorted(hour_counts.items(), key=lambda x: x[1], reverse=True)[:3]

        return {
            'total_videos': len(video_history),
            'best_upload_days': [day for day, _ in best_days],
            'best_upload_hours': [hour for hour, _ in best_hours],
            'day_distribution': dict(day_counts),
            'hour_distribution': dict(hour_counts)
        }

    def _generate_recommendations(self, channel_data: Dict, engagement: Dict) -> List[Dict]:
        """Generate actionable recommendations"""
        recommendations = []
        subscribers = channel_data.get('subscriber_count', 0)
        total_views = channel_data.get('view_count', 0)
        video_count = channel_data.get('video_count', 0)

        # Engagement recommendations
        if engagement.get('avg_rate', 0) < 3:
            recommendations.append({
                'category': 'engagement',
                'priority': 'high',
                'title': 'Boost Engagement Rate',
                'description': 'Your engagement rate is below industry average. Focus on creating more interactive content and CTAs.'
            })

        # Growth recommendations
        if subscribers < 1000:
            recommendations.append({
                'category': 'growth',
                'priority': 'high',
                'title': 'Focus on Subscribers',
                'description': 'Work on building your subscriber base. Ask viewers to subscribe in every video.'
            })

        # Content recommendations
        if video_count > 0:
            avg_views = total_views / video_count
            if avg_views < 1000:
                recommendations.append({
                    'category': 'content',
                    'priority': 'medium',
                    'title': 'Improve Video Discovery',
                    'description': 'Your average views are low. Focus on SEO, thumbnails, and titles.'
                })

        # Consistency recommendations
        recommendations.append({
            'category': 'consistency',
            'priority': 'medium',
            'title': 'Maintain Upload Schedule',
            'description': 'Consistency is key. Stick to a regular upload schedule your audience can expect.'
        })

        return recommendations

    def compare_channels(self, channel_ids: List[str],
                        youtube_api: Any = None) -> Dict:
        """
        Compare multiple channels side by side

        Args:
            channel_ids: List of channel IDs
            youtube_api: Optional YouTube API instance

        Returns:
            Comparison analysis
        """
        channels_data = []

        if youtube_api:
            for channel_id in channel_ids:
                channel = youtube_api.get_channel_stats(channel_id)
                if channel:
                    channels_data.append(channel)
        else:
            # Generate comparison with minimal data
            for i, channel_id in enumerate(channel_ids):
                channels_data.append({
                    'id': channel_id,
                    'title': f'Channel {i + 1}',
                    'subscriber_count': 0,
                    'view_count': 0,
                    'video_count': 0
                })

        if len(channels_data) < 2:
            return {'error': 'Need at least 2 channels to compare'}

        # Find leaders in each category
        comparison = {
            'channels': [],
            'leaders': {},
            'rankings': {
                'subscribers': [],
                'views': [],
                'videos': [],
                'avg_views': []
            },
            'benchmarks': {}
        }

        # Sort and rank each metric
        subscribers_ranked = sorted(
            channels_data,
            key=lambda x: x.get('subscriber_count', 0),
            reverse=True
        )
        comparison['rankings']['subscribers'] = [
            {'id': c['id'], 'name': c.get('title', 'Unknown'), 'value': c.get('subscriber_count', 0)}
            for c in subscribers_ranked
        ]

        views_ranked = sorted(
            channels_data,
            key=lambda x: x.get('view_count', 0),
            reverse=True
        )
        comparison['rankings']['views'] = [
            {'id': c['id'], 'name': c.get('title', 'Unknown'), 'value': c.get('view_count', 0)}
            for c in views_ranked
        ]

        videos_ranked = sorted(
            channels_data,
            key=lambda x: x.get('video_count', 0),
            reverse=True
        )
        comparison['rankings']['videos'] = [
            {'id': c['id'], 'name': c.get('title', 'Unknown'), 'value': c.get('video_count', 0)}
            for c in videos_ranked
        ]

        # Calculate average views per video
        avg_views_data = []
        for c in channels_data:
            avg = c.get('view_count', 0) / max(1, c.get('video_count', 1))
            avg_views_data.append({
                'id': c['id'],
                'name': c.get('title', 'Unknown'),
                'value': round(avg, 0)
            })

        avg_views_ranked = sorted(avg_views_data, key=lambda x: x['value'], reverse=True)
        comparison['rankings']['avg_views'] = avg_views_ranked

        # Calculate benchmarks
        all_subs = [c.get('subscriber_count', 0) for c in channels_data]
        all_views = [c.get('view_count', 0) for c in channels_data]

        comparison['benchmarks'] = {
            'avg_subscribers': round(sum(all_subs) / len(all_subs), 0),
            'avg_views': round(sum(all_views) / len(all_views), 0),
            'top_performer': subscribers_ranked[0].get('title', 'Unknown') if subscribers_ranked else None
        }

        # Add full channel data
        for channel in channels_data:
            comparison['channels'].append({
                'id': channel.get('id'),
                'title': channel.get('title', 'Unknown'),
                'thumbnail': channel.get('thumbnail', ''),
                'subscribers': channel.get('subscriber_count', 0),
                'views': channel.get('view_count', 0),
                'videos': channel.get('video_count', 0),
                'avg_views_per_video': round(
                    channel.get('view_count', 0) / max(1, channel.get('video_count', 1)),
                    0
                ),
                'category': channel.get('category', 'Unknown')
            })

        return comparison

    def generate_performance_report(self, channel_data: Dict,
                                    video_history: List[Dict] = None) -> Dict:
        """
        Generate comprehensive performance report

        Args:
            channel_data: Channel statistics
            video_history: Optional video data

        Returns:
            Complete performance report
        """
        performance = self.analyze_channel_performance(channel_data, video_history)

        # Add additional report sections
        report = {
            'generated_at': datetime.now().isoformat(),
            'channel': {
                'id': channel_data.get('id', 'Unknown'),
                'name': channel_data.get('title', 'Unknown')
            },
            'performance': performance,
            'swot': self._generate_swot(channel_data, video_history),
            'action_plan': self._generate_action_plan(performance)
        }

        return report

    def _generate_swot(self, channel_data: Dict,
                       video_history: List[Dict] = None) -> Dict:
        """Generate SWOT analysis"""
        subscribers = channel_data.get('subscriber_count', 0)

        swot = {
            'strengths': [
                'Dedicated audience' if subscribers > 10000 else 'Growing community',
                'Consistent content quality',
                'Clear niche positioning'
            ],
            'weaknesses': [
                'Limited discoverability' if subscribers < 1000 else 'Scaling challenges',
                'Resource constraints',
                'Content diversification needed'
            ],
            'opportunities': [
                'YouTube Shorts discovery',
                'Cross-platform expansion',
                'Collaboration potential',
                'Emerging trends to capitalize on'
            ],
            'threats': [
                'Algorithm changes',
                'Increased competition',
                'Audience fatigue',
                'Market saturation in niche'
            ]
        }

        return swot

    def _generate_action_plan(self, performance: Dict) -> List[Dict]:
        """Generate prioritized action plan"""
        score = performance.get('performance_score', {})

        actions = []

        # High priority based on score
        if score.get('growth_potential', 50) < 50:
            actions.append({
                'priority': 1,
                'action': 'Focus on subscriber growth',
                'timeline': '0-3 months',
                'kpis': ['Subscriber count', 'Click-through rate']
            })

        if score.get('engagement_score', 50) < 50:
            actions.append({
                'priority': 2,
                'action': 'Improve engagement through CTAs and community',
                'timeline': '0-1 month',
                'kpis': ['Like ratio', 'Comment count', 'Watch time']
            })

        if score.get('consistency_score', 50) < 50:
            actions.append({
                'priority': 3,
                'action': 'Establish consistent upload schedule',
                'timeline': 'Immediate',
                'kpis': ['Upload frequency', 'Views per video']
            })

        # Always include these
        actions.extend([
            {
                'priority': 4,
                'action': 'Optimize SEO and thumbnails',
                'timeline': '1-2 months',
                'kpis': ['Search impressions', 'Click-through rate']
            },
            {
                'priority': 5,
                'action': 'Analyze top performing content',
                'timeline': 'Ongoing',
                'kpis': ['Top video metrics', 'Content patterns']
            }
        ])

        return sorted(actions, key=lambda x: x['priority'])

    def _empty_analysis(self) -> Dict:
        """Return empty analysis structure"""
        return {
            'overview': {},
            'performance_score': {'overall': 0},
            'recommendations': [],
            'detailed_metrics': {}
        }

    def calculate_viral_metrics(self, video_data: Dict) -> Dict:
        """
        Calculate metrics that contribute to viral potential

        Args:
            video_data: Video statistics

        Returns:
            Viral metrics analysis
        """
        views = video_data.get('view_count', 0)
        likes = video_data.get('like_count', 0)
        comments = video_data.get('comment_count', 0)
        shares = video_data.get('share_count', 0) if 'share_count' in video_data else 0

        if views == 0:
            return {'viral_score': 0, 'factors': {}}

        # Calculate various viral factors
        factors = {
            'velocity_score': self._calculate_velocity_score(video_data),
            'engagement_score': round(((likes + comments) / views) * 100, 2),
            'share_ratio': round((shares / views) * 100, 2) if views > 0 else 0,
            'comment_density': round((comments / views) * 100, 2) if views > 0 else 0
        }

        # Calculate overall viral score (0-100)
        viral_score = min(100, (
            factors['velocity_score'] * 0.3 +
            (factors['engagement_score'] * 5) * 0.3 +
            (factors['share_ratio'] * 10) * 0.2 +
            (factors['comment_density'] * 5) * 0.2
        ))

        return {
            'viral_score': round(viral_score, 1),
            'factors': factors,
            'classification': self._classify_virality(viral_score)
        }

    def _calculate_velocity_score(self, video_data: Dict) -> float:
        """Calculate view velocity score"""
        views = video_data.get('view_count', 0)

        try:
            published = datetime.fromisoformat(
                video_data.get('published_at', '').replace('Z', '+00:00')
            )
            days_since_publish = (datetime.now() - published).days or 1
            daily_views = views / days_since_publish

            if daily_views > 100000:
                return 100
            elif daily_views > 50000:
                return 85
            elif daily_views > 10000:
                return 70
            elif daily_views > 1000:
                return 50
            elif daily_views > 100:
                return 30
            else:
                return 15

        except (ValueError, TypeError):
            return 50

    def _classify_virality(self, score: float) -> str:
        """Classify viral level"""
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
