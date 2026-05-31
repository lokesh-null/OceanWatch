"""
OceanWatch — Fake Detection Service

Mock AI scoring for report authenticity analysis.
"""

import hashlib
import logging
import random
from typing import Dict

logger = logging.getLogger("oceanwatch.fake_detection")


class FakeDetectionService:
    """
    Intelligent fake report detection engine.
    Uses heuristic scoring with mock AI endpoints.
    In production, integrate with ML models.
    """

    @staticmethod
    def compute_duplicate_score(title: str, description: str) -> float:
        """Check for duplicate content (placeholder for image similarity)."""
        content_hash = hashlib.md5(f"{title}{description}".encode()).hexdigest()
        # Mock: return low score (no duplicates in prototype)
        return round(random.uniform(0.0, 0.15), 3)

    @staticmethod
    def compute_frequency_score(user_report_count: int, hours_since_last: float) -> float:
        """Score based on reporting frequency (spam detection)."""
        if hours_since_last < 0.5 and user_report_count > 5:
            return 0.8
        elif hours_since_last < 1 and user_report_count > 10:
            return 0.7
        elif user_report_count > 20:
            return 0.5
        return round(random.uniform(0.0, 0.2), 3)

    @staticmethod
    def compute_reputation_score(reputation: float, verified_count: int, fake_count: int) -> float:
        """Score based on user reputation history."""
        if fake_count > 3:
            return 0.7
        if reputation < 20:
            return 0.5
        if reputation > 80 and verified_count > 5:
            return 0.05
        return round(max(0, 1 - (reputation / 100)), 3)

    @staticmethod
    def compute_keyword_anomaly_score(text: str) -> float:
        """Check for suspicious keywords."""
        suspicious = ["test", "lorem ipsum", "asdf", "xxx", "dummy", "fake"]
        text_lower = text.lower()
        hits = sum(1 for s in suspicious if s in text_lower)
        return min(1.0, hits * 0.3)

    @staticmethod
    def compute_location_clustering_score(lat: float, lon: float) -> float:
        """Check for suspicious location patterns. Mock implementation."""
        # In production: check against known spam locations
        return round(random.uniform(0.0, 0.1), 3)

    def analyze_report(
        self,
        title: str,
        description: str,
        latitude: float,
        longitude: float,
        user_reputation: float = 50.0,
        user_report_count: int = 0,
        user_verified_count: int = 0,
        user_fake_count: int = 0,
        hours_since_last: float = 24.0,
    ) -> Dict:
        """
        Comprehensive fake report analysis.
        Returns probability score, confidence, and trust rating.
        """
        scores = {
            "duplicate": self.compute_duplicate_score(title, description),
            "frequency": self.compute_frequency_score(user_report_count, hours_since_last),
            "reputation": self.compute_reputation_score(
                user_reputation, user_verified_count, user_fake_count
            ),
            "keyword_anomaly": self.compute_keyword_anomaly_score(f"{title} {description}"),
            "location_clustering": self.compute_location_clustering_score(latitude, longitude),
        }

        # Weighted composite
        weights = {
            "duplicate": 0.15,
            "frequency": 0.20,
            "reputation": 0.30,
            "keyword_anomaly": 0.25,
            "location_clustering": 0.10,
        }

        fake_probability = sum(scores[k] * weights[k] for k in scores)
        confidence = 0.85 + random.uniform(-0.1, 0.1)  # Mock confidence
        trust_rating = max(0, min(100, 100 - (fake_probability * 100)))

        return {
            "fake_probability_score": round(fake_probability, 4),
            "confidence_score": round(confidence, 4),
            "trust_rating": round(trust_rating, 1),
            "component_scores": scores,
            "recommendation": (
                "flag" if fake_probability > 0.6
                else "review" if fake_probability > 0.3
                else "pass"
            ),
        }


fake_detector = FakeDetectionService()
