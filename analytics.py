"""
CreatorAI Pro MAX 10X - Analytics Engine Module (IMPROVED)
Robust + Production Ready + Error Safe
"""

import logging
from typing import Dict, List, Any
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    """Advanced YouTube Analytics Engine (Safe Version)"""

    def __init__(self):
        logger.info("Analytics Engine initialized")

    # =========================
    # MAIN ANALYSIS
    # =========================
    def analyze_channel_performance(
        self,
        channel_data: Dict,
        video_history: List[Dict] = None
    ) -> Dict:

        if not isinstance(channel_data, dict):
            return self._empty_analysis()

        video_history = video_history or []

        subscribers = self._safe_int(channel_data.get('subscriber_count'))
        total_views = self._safe_int(channel_data.get('view_count'))
        video_count = self._safe_int(channel_data.get('video_count'))

        avg_views_per_video = total_views / max(video_count, 1)
        subscriber_ratio = (subscribers / max(total_views, 1)) * 100

        growth_potential = self._calculate_growth_potential(channel_data)
        engagement = self._analyze_engagement(video_history)

        return {
            "overview": {
                "total_subscribers": subscribers,
                "total_views": total_views,
                "total_videos": video_count,
                "avg_views_per_video": round(avg_views_per_video, 0),
                "subscriber_ratio": round(subscriber_ratio, 2),
                "channel_category": channel_data.get("category", "General"),
            },
            "performance_score": {
                "overall": round(
                    (growth_potential + engagement.get("score", 50)) / 2, 1
                ),
                "growth_potential": growth_potential,
                "engagement_score": engagement.get("score", 50),
                "consistency_score": self._calculate_consistency_score(video_history),
            },
            "recommendations": self._generate_recommendations(
                channel_data, engagement
            ),
            "detailed_metrics": {
                "views_analysis": self._analyze_views_distribution(video_history),
                "engagement_details": engagement,
                "upload_pattern": self._analyze_upload_pattern(video_history),
            },
        }

    # =========================
    # SAFE UTIL
    # =========================
    def _safe_int(self, value):
        try:
            return int(value or 0)
        except Exception:
            return 0

    # =========================
    # GROWTH
    # =========================
    def _calculate_growth_potential(self, channel_data: Dict) -> float:
        subs = self._safe_int(channel_data.get("subscriber_count"))
        views = self._safe_int(channel_data.get("view_count"))
        videos = self._safe_int(channel_data.get("video_count"))

        ratio_score = min(40, (subs / max(views, 1)) * 1000)

        output_score = min(30, (videos / max(subs, 1)) * 100)

        velocity_score = min(30, (views / max(videos, 1)) / 1000)

        return round(ratio_score + output_score + velocity_score, 1)

    # =========================
    # ENGAGEMENT
    # =========================
    def _analyze_engagement(self, video_history: List[Dict]) -> Dict:
        if not video_history:
            return {"score": 50, "avg_rate": 0}

        rates = []

        for v in video_history:
            views = self._safe_int(v.get("view_count"))
            likes = self._safe_int(v.get("like_count"))
            comments = self._safe_int(v.get("comment_count"))

            if views <= 0:
                continue

            rate = ((likes + comments) / views) * 100
            rates.append(rate)

        if not rates:
            return {"score": 50, "avg_rate": 0}

        avg = sum(rates) / len(rates)

        if avg >= 10:
            score = 90
        elif avg >= 5:
            score = 75
        elif avg >= 3:
            score = 60
        elif avg >= 1:
            score = 40
        else:
            score = 20

        return {
            "score": score,
            "avg_rate": round(avg, 2),
            "min_rate": round(min(rates), 2),
            "max_rate": round(max(rates), 2),
            "videos": len(rates),
        }

    # =========================
    # CONSISTENCY FIXED
    # =========================
    def _calculate_consistency_score(self, video_history: List[Dict]) -> int:
        if len(video_history or []) < 2:
            return 50

        dates = []

        for v in video_history:
            try:
                d = v.get("published_at")
                if not d:
                    continue
                dates.append(datetime.fromisoformat(d.replace("Z", "+00:00")))
            except:
                continue

        if len(dates) < 2:
            return 50

        dates.sort(reverse=True)

        intervals = [
            (dates[i] - dates[i + 1]).days
            for i in range(len(dates) - 1)
        ]

        if not intervals:
            return 50

        avg = sum(intervals) / len(intervals)

        if avg <= 3:
            return 95
        elif avg <= 7:
            return 85
        elif avg <= 14:
            return 70
        elif avg <= 30:
            return 55
        return 35

    # =========================
    # SAFE VIEWS
    # =========================
    def _analyze_views_distribution(self, video_history: List[Dict]) -> Dict:
        if not video_history:
            return {}

        views = sorted(
            [self._safe_int(v.get("view_count")) for v in video_history],
            reverse=True
        )

        if not views:
            return {}

        return {
            "total_views": sum(views),
            "average_views": sum(views) / len(views),
            "median_views": views[len(views) // 2],
            "top_views": views[0],
            "lowest_views": views[-1],
            "disparity": views[0] / max(views[-1], 1),
        }

    # =========================
    # UPLOAD PATTERN SAFE
    # =========================
    def _analyze_upload_pattern(self, video_history: List[Dict]) -> Dict:
        if not video_history:
            return {}

        days = defaultdict(int)

        for v in video_history:
            try:
                d = v.get("published_at")
                if not d:
                    continue

                dt = datetime.fromisoformat(d.replace("Z", "+00:00"))
                days[dt.strftime("%A")] += 1
            except:
                continue

        return {
            "best_days": sorted(days, key=days.get, reverse=True)[:3],
            "distribution": dict(days),
        }

    # =========================
    # RECOMMENDATIONS FIXED
    # =========================
    def _generate_recommendations(self, channel_data: Dict, engagement: Dict):
        subs = self._safe_int(channel_data.get("subscriber_count"))
        views = self._safe_int(channel_data.get("view_count"))
        videos = self._safe_int(channel_data.get("video_count"))

        recs = []

        if engagement.get("avg_rate", 0) < 3:
            recs.append({
                "type": "engagement",
                "priority": "high",
                "message": "Improve engagement (likes + comments)"
            })

        if subs < 1000:
            recs.append({
                "type": "growth",
                "priority": "high",
                "message": "Focus on gaining subscribers"
            })

        if videos > 0 and (views / videos) < 1000:
            recs.append({
                "type": "seo",
                "priority": "medium",
                "message": "Improve titles, thumbnails, SEO"
            })

        return recs

    # =========================
    # EMPTY SAFE
    # =========================
    def _empty_analysis(self):
        return {
            "overview": {},
            "performance_score": {"overall": 0},
            "recommendations": [],
            "detailed_metrics": {},
        }