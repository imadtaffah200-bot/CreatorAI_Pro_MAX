"""
CreatorAI Pro MAX 10X - YouTube API Module
YouTube Data API v3 integration for channel and video data
"""

import os
import re
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import isodate

logger = logging.getLogger(__name__)

class YouTubeAPI:
    """
    YouTube Data API v3 client for channel and video analytics
    """

    BASE_URL = "https://www.googleapis.com/youtube/v3"

    def __init__(self):
        """Initialize YouTube API client"""
        self.api_key = os.environ.get('YOUTUBE_API_KEY')
        self.available = bool(self.api_key)

        if self.available:
            logger.info("YouTube API initialized successfully")
        else:
            logger.warning("YouTube API key not found - API features will return mock data")

    def _make_request(self, endpoint: str, params: Dict) -> Optional[Dict]:
        """
        Make authenticated request to YouTube API

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            Response data or None on error
        """
        if not self.available:
            return None

        try:
            import requests

            params['key'] = self.api_key
            response = requests.get(
                f"{self.BASE_URL}/{endpoint}",
                params=params,
                timeout=30
            )

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"YouTube API error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"YouTube request failed: {e}")
            return None

    def extract_video_id(self, url: str) -> Optional[str]:
        """
        Extract video ID from various YouTube URL formats

        Args:
            url: YouTube video URL

        Returns:
            Video ID or None
        """
        patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com/shorts/([a-zA-Z0-9_-]{11})',
            r'youtube\.com/v/([a-zA-Z0-9_-]{11})'
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        # If no pattern matches, assume the URL itself might be the ID
        if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
            return url

        return None

    def extract_channel_id(self, url: str) -> Optional[str]:
        """
        Extract channel ID from YouTube URL

        Args:
            url: YouTube channel URL

        Returns:
            Channel ID or None
        """
        # Handle @username format
        username_match = re.search(r'youtube\.com/@([a-zA-Z0-9_-]+)', url)
        if username_match:
            return self._get_channel_id_by_handle(username_match.group(1))

        # Handle /channel/UCxxx format
        channel_match = re.search(r'youtube\.com/channel/([a-zA-Z0-9_-]{24})', url)
        if channel_match:
            return channel_match.group(1)

        # Handle /c/xxx format
        custom_match = re.search(r'youtube\.com/c/([a-zA-Z0-9_-]+)', url)
        if custom_match:
            return self._get_channel_id_by_handle(custom_match.group(1))

        # Handle /user/xxx format
        user_match = re.search(r'youtube\.com/user/([a-zA-Z0-9_-]+)', url)
        if user_match:
            return self._get_channel_id_by_handle(user_match.group(1))

        # If it looks like a channel ID already
        if url.startswith('UC') and len(url) == 24:
            return url

        return None

    def _get_channel_id_by_handle(self, handle: str) -> Optional[str]:
        """
        Get channel ID from handle/username using API

        Args:
            handle: Channel handle or username

        Returns:
            Channel ID or None
        """
        response = self._make_request('channels', {
            'part': 'id',
            'forHandle': f'@{handle}'
        })

        if response and 'items' in response and len(response['items']) > 0:
            return response['items'][0]['id']

        return None

    def get_channel_stats(self, channel_id: str) -> Optional[Dict]:
        """
        Get comprehensive channel statistics

        Args:
            channel_id: YouTube channel ID

        Returns:
            Dictionary with channel data
        """
        response = self._make_request('channels', {
            'part': 'snippet,contentDetails,statistics,brandingSettings,topicDetails',
            'id': channel_id,
            'maxResults': 1
        })

        if response and 'items' in response and len(response['items']) > 0:
            return self._parse_channel_data(response['items'][0])

        return self._get_mock_channel_data(channel_id)

    def _parse_channel_data(self, channel: Dict) -> Dict:
        """Parse channel data from API response"""
        snippet = channel.get('snippet', {})
        statistics = channel.get('statistics', {})
        branding = channel.get('brandingSettings', {})
        content_details = channel.get('contentDetails', {})

        # Get category from topicDetails if available
        category = 'General'
        topic_details = channel.get('topicDetails', {})
        if topic_details and 'topicCategories' in topic_details:
            categories = topic_details['topicCategories']
            if categories:
                category_url = categories[0]
                category = category_url.split('/')[-1].replace('_', ' ')

        return {
            'id': channel['id'],
            'title': snippet.get('title', 'Unknown'),
            'description': snippet.get('description', ''),
            'custom_url': snippet.get('customUrl', ''),
            'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
            'banner_image': branding.get('image', {}).get('bannerImageUrl', ''),
            'subscriber_count': int(statistics.get('subscriberCount', 0)),
            'view_count': int(statistics.get('viewCount', 0)),
            'video_count': int(statistics.get('videoCount', 0)),
            'hidden_subscriber_count': statistics.get('hiddenSubscriberCount', False),
            'country': snippet.get('country', ''),
            'published_at': snippet.get('publishedAt', ''),
            'keywords': branding.get('keywords', ''),
            'category': category,
            'content_details': {
                'related_playlists': content_details.get('relatedPlaylists', {}),
                'uploads_playlist': content_details.get('relatedPlaylists', {}).get('uploads', '')
            }
        }

    def _get_mock_channel_data(self, channel_id: str) -> Dict:
        """Return mock channel data when API is unavailable"""
        return {
            'id': channel_id,
            'title': 'Sample Channel',
            'description': 'Channel data requires YouTube API configuration',
            'thumbnail': '',
            'subscriber_count': 0,
            'view_count': 0,
            'video_count': 0,
            'category': 'General',
            'published_at': datetime.now().isoformat(),
            'error': 'API key not configured'
        }

    def get_video_stats(self, video_id: str) -> Optional[Dict]:
        """
        Get video statistics and metadata

        Args:
            video_id: YouTube video ID

        Returns:
            Dictionary with video data
        """
        response = self._make_request('videos', {
            'part': 'snippet,contentDetails,statistics,recordingDetails',
            'id': video_id,
            'maxResults': 1
        })

        if response and 'items' in response and len(response['items']) > 0:
            return self._parse_video_data(response['items'][0])

        return self._get_mock_video_data(video_id)

    def _parse_video_data(self, video: Dict) -> Dict:
        """Parse video data from API response"""
        snippet = video.get('snippet', {})
        statistics = video.get('statistics', {})
        content_details = video.get('contentDetails', {})
        recording = video.get('recordingDetails', {})

        # Parse duration from ISO 8601 format
        duration = 'N/A'
        if 'duration' in content_details:
            try:
                duration_seconds = isodate.parse_duration(content_details['duration']).total_seconds()
                duration = self._format_duration(duration_seconds)
            except Exception:
                duration = content_details['duration']

        # Parse tags
        tags = snippet.get('tags', [])

        return {
            'id': video['id'],
            'title': snippet.get('title', 'Unknown'),
            'description': snippet.get('description', ''),
            'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
            'channel_id': snippet.get('channelId', ''),
            'channel_title': snippet.get('channelTitle', ''),
            'published_at': snippet.get('publishedAt', ''),
            'category_id': snippet.get('categoryId', ''),
            'tags': tags,
            'duration': duration,
            'view_count': int(statistics.get('viewCount', 0)),
            'like_count': int(statistics.get('likeCount', 0)),
            'dislike_count': int(statistics.get('dislikeCount', 0)),
            'favorite_count': int(statistics.get('favoriteCount', 0)),
            'comment_count': int(statistics.get('commentCount', 0)),
            'location': recording.get('location', {}),
            'recording_date': recording.get('recordingDate', ''),
            'content_details': {
                'dimension': content_details.get('dimension', ''),
                'definition': content_details.get('definition', ''),
                'caption': content_details.get('caption', ''),
                'licensed_content': content_details.get('licensedContent', False)
            }
        }

    def _get_mock_video_data(self, video_id: str) -> Dict:
        """Return mock video data when API is unavailable"""
        return {
            'id': video_id,
            'title': 'Sample Video',
            'description': 'Video data requires YouTube API configuration',
            'thumbnail': '',
            'view_count': 0,
            'like_count': 0,
            'comment_count': 0,
            'duration': 'N/A',
            'error': 'API key not configured'
        }

    def get_channel_videos(self, channel_id: str, max_results: int = 20) -> List[Dict]:
        """
        Get recent videos from a channel

        Args:
            channel_id: YouTube channel ID
            max_results: Maximum number of videos to return

        Returns:
            List of video dictionaries
        """
        # First get the uploads playlist ID
        channel = self.get_channel_stats(channel_id)
        if not channel or 'error' in channel:
            return []

        uploads_playlist = channel.get('content_details', {}).get('uploads_playlist')
        if not uploads_playlist:
            return []

        response = self._make_request('playlistItems', {
            'part': 'snippet,contentDetails,status',
            'playlistId': uploads_playlist,
            'maxResults': min(max_results, 50)
        })

        videos = []
        if response and 'items' in response:
            for item in response['items']:
                video_id = item.get('contentDetails', {}).get('videoId')
                if video_id:
                    video_data = self.get_video_stats(video_id)
                    if video_data:
                        videos.append(video_data)

        return videos

    def get_video_comments(self, video_id: str, max_results: int = 100) -> List[Dict]:
        """
        Get comments for a video

        Args:
            video_id: YouTube video ID
            max_results: Maximum number of comments

        Returns:
            List of comment dictionaries
        """
        response = self._make_request('commentThreads', {
            'part': 'snippet,replies',
            'videoId': video_id,
            'maxResults': min(max_results, 100),
            'textFormat': 'plainText',
            'order': 'relevance'
        })

        comments = []
        if response and 'items' in response:
            for item in response['items']:
                snippet = item.get('snippet', {}).get('topLevelComment', {}).get('snippet', {})
                comments.append({
                    'id': item['id'],
                    'author': snippet.get('authorDisplayName', ''),
                    'author_channel_id': snippet.get('authorChannelId', {}).get('value', ''),
                    'text': snippet.get('textDisplay', ''),
                    'like_count': snippet.get('likeCount', 0),
                    'published_at': snippet.get('publishedAt', ''),
                    'reply_count': item.get('snippet', {}).get('totalReplyCount', 0)
                })

        return comments

    def search_videos(self, query: str, channel_id: Optional[str] = None,
                      category_id: Optional[str] = None,
                      max_results: int = 20) -> List[Dict]:
        """
        Search for videos

        Args:
            query: Search query
            channel_id: Optional channel filter
            category_id: Optional category filter
            max_results: Maximum results

        Returns:
            List of matching videos
        """
        params = {
            'part': 'snippet',
            'q': query,
            'type': 'video',
            'maxResults': min(max_results, 50)
        }

        if channel_id:
            params['channelId'] = channel_id
        if category_id:
            params['videoCategoryId'] = category_id

        response = self._make_request('search', params)

        videos = []
        if response and 'items' in response:
            for item in response['items']:
                video_id = item.get('id', {}).get('videoId')
                if video_id:
                    videos.append({
                        'id': video_id,
                        'title': item.get('snippet', {}).get('title', ''),
                        'description': item.get('snippet', {}).get('description', ''),
                        'channel_id': item.get('snippet', {}).get('channelId', ''),
                        'channel_title': item.get('snippet', {}).get('channelTitle', ''),
                        'published_at': item.get('snippet', {}).get('publishedAt', ''),
                        'thumbnail': item.get('snippet', {}).get('thumbnails', {}).get('high', {}).get('url', '')
                    })

        return videos

    def get_trending_videos(self, region_code: str = 'US',
                            category_id: Optional[str] = None) -> List[Dict]:
        """
        Get trending videos

        Args:
            region_code: Region code (e.g., 'US', 'GB')
            category_id: Optional video category ID

        Returns:
            List of trending videos
        """
        params = {
            'part': 'snippet,statistics',
            'chart': 'mostPopular',
            'regionCode': region_code,
            'maxResults': 20
        }

        if category_id:
            params['videoCategoryId'] = category_id

        response = self._make_request('videos', params)

        videos = []
        if response and 'items' in response:
            for item in response['items']:
                videos.append({
                    'id': item['id'],
                    'title': item.get('snippet', {}).get('title', ''),
                    'channel_title': item.get('snippet', {}).get('channelTitle', ''),
                    'view_count': int(item.get('statistics', {}).get('viewCount', 0)),
                    'like_count': int(item.get('statistics', {}).get('likeCount', 0)),
                    'comment_count': int(item.get('statistics', {}).get('commentCount', 0)),
                    'published_at': item.get('snippet', {}).get('publishedAt', ''),
                    'thumbnail': item.get('snippet', {}).get('thumbnails', {}).get('high', {}).get('url', '')
                })

        return videos

    def get_video_categories(self, region_code: str = 'US') -> List[Dict]:
        """
        Get video categories for a region

        Args:
            region_code: Region code

        Returns:
            List of category dictionaries
        """
        response = self._make_request('videoCategories', {
            'part': 'snippet',
            'regionCode': region_code
        })

        categories = []
        if response and 'items' in response:
            for item in response['items']:
                categories.append({
                    'id': item['id'],
                    'title': item.get('snippet', {}).get('title', ''),
                    'assignable': item.get('snippet', {}).get('assignable', False)
                })

        return categories

    def _format_duration(self, seconds: float) -> str:
        """Format duration in seconds to HH:MM:SS or MM:SS format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes}:{secs:02d}"

    def calculate_engagement_rate(self, video_data: Dict) -> float:
        """
        Calculate video engagement rate

        Args:
            video_data: Video statistics dictionary

        Returns:
            Engagement rate as percentage
        """
        views = video_data.get('view_count', 0)
        likes = video_data.get('like_count', 0)
        comments = video_data.get('comment_count', 0)

        if views == 0:
            return 0.0

        engagement = (likes + comments) / views * 100
        return round(engagement, 2)

    def estimate_ad_revenue(self, video_data: Dict, cpm: float = 2.0) -> Dict:
        """
        Estimate ad revenue for a video

        Args:
            video_data: Video statistics
            cpm: Cost per mille (default $2.0)

        Returns:
            Revenue estimates dictionary
        """
        views = video_data.get('view_count', 0)

        # Rough estimates based on industry averages
        monetized_views = views * 0.4  # ~40% monetizable
        estimated_earnings = (monetized_views / 1000) * cpm

        return {
            'estimated_views': views,
            'monetized_views': int(monetized_views),
            'gross_revenue': round(estimated_earnings, 2),
            'net_revenue': round(estimated_earnings * 0.55, 2),  # YouTube takes 45%
            'cpm_assumed': cpm
        }
