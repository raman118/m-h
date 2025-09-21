"""
Seller Behavior Analysis
========================

Implements seller behavior feature extraction and scoring based on historical
performance, trust indicators, and business metrics.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class SellerCategory(Enum):
    """Seller category classifications."""
    INDIVIDUAL = "individual"
    SMALL_BUSINESS = "small_business"
    ENTERPRISE = "enterprise"
    BRAND_AUTHORIZED = "brand_authorized"


@dataclass
class SellerBehaviorFeatures:
    """Container for seller behavior features."""
    performance_score: float
    reliability_score: float
    customer_satisfaction_score: float
    business_maturity_score: float
    trust_indicators: Dict[str, float]
    risk_factors: Dict[str, float]
    temporal_features: Dict[str, float]
    category_features: Dict[str, float]


@dataclass
class SellerMetrics:
    """Raw seller metrics data."""
    seller_id: str
    total_orders: int
    completed_orders: int
    cancelled_orders: int
    returned_orders: int
    avg_rating: float
    total_reviews: int
    days_on_platform: int
    avg_delivery_time: float
    refund_rate: float
    complaint_rate: float
    response_time_hours: float
    category: SellerCategory
    is_verified: bool
    has_warranty: bool
    return_policy_days: int
    recent_order_velocity: int  # Orders in last 30 days


class SellerBehaviorAnalyzer:
    """
    Advanced seller behavior analysis and scoring system.
    
    Features analyzed:
    - Performance metrics (completion rate, delivery time)
    - Customer satisfaction (ratings, reviews, complaints)
    - Business maturity (time on platform, verification status)
    - Risk indicators (refund rate, cancellations)
    - Temporal patterns (recent activity, consistency)
    """
    
    def __init__(
        self,
        performance_weight: float = 0.3,
        satisfaction_weight: float = 0.25,
        maturity_weight: float = 0.2,
        reliability_weight: float = 0.25
    ):
        """
        Initialize the seller behavior analyzer.
        
        Args:
            performance_weight: Weight for performance score
            satisfaction_weight: Weight for customer satisfaction
            maturity_weight: Weight for business maturity
            reliability_weight: Weight for reliability score
        """
        self.performance_weight = performance_weight
        self.satisfaction_weight = satisfaction_weight
        self.maturity_weight = maturity_weight
        self.reliability_weight = reliability_weight
        
        # Validation
        total_weight = sum([performance_weight, satisfaction_weight, 
                           maturity_weight, reliability_weight])
        if abs(total_weight - 1.0) > 1e-6:
            raise ValueError(f"Weights must sum to 1.0, got {total_weight}")
        
        logger.info("Seller behavior analyzer initialized")
    
    def calculate_performance_score(self, metrics: SellerMetrics) -> float:
        """
        Calculate seller performance score based on order completion and delivery.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Performance score (0 to 1)
        """
        if metrics.total_orders == 0:
            return 0.0
        
        # Order completion rate
        completion_rate = metrics.completed_orders / metrics.total_orders
        
        # Cancellation penalty
        cancellation_rate = metrics.cancelled_orders / metrics.total_orders
        cancellation_penalty = min(cancellation_rate * 2, 0.5)  # Max 50% penalty
        
        # Delivery speed score (assuming 5 days is average, 1 day is excellent)
        delivery_score = max(0, 1 - (metrics.avg_delivery_time - 1) / 10)
        delivery_score = min(delivery_score, 1.0)
        
        # Recent activity boost
        activity_boost = min(metrics.recent_order_velocity / 100, 0.2)  # Max 20% boost
        
        # Combined performance score
        performance = (
            completion_rate * 0.4 +
            (1 - cancellation_penalty) * 0.3 +
            delivery_score * 0.3 +
            activity_boost
        )
        
        return max(min(performance, 1.0), 0.0)
    
    def calculate_customer_satisfaction_score(self, metrics: SellerMetrics) -> float:
        """
        Calculate customer satisfaction score based on ratings and feedback.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Customer satisfaction score (0 to 1)
        """
        if metrics.total_reviews == 0:
            return 0.5  # Neutral score for new sellers
        
        # Rating score (assuming 5-point scale)
        rating_score = metrics.avg_rating / 5.0
        
        # Review volume confidence boost
        review_confidence = min(np.log1p(metrics.total_reviews) / 10, 0.3)
        
        # Complaint rate penalty
        complaint_penalty = min(metrics.complaint_rate * 3, 0.4)  # Max 40% penalty
        
        # Return rate impact (moderate penalty)
        return_penalty = min(metrics.refund_rate * 2, 0.3)  # Max 30% penalty
        
        # Combined satisfaction score
        satisfaction = (
            rating_score * 0.5 +
            review_confidence +
            (1 - complaint_penalty) * 0.25 +
            (1 - return_penalty) * 0.25
        )
        
        return max(min(satisfaction, 1.0), 0.0)
    
    def calculate_business_maturity_score(self, metrics: SellerMetrics) -> float:
        """
        Calculate business maturity score based on platform tenure and verification.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Business maturity score (0 to 1)
        """
        # Platform tenure score (logarithmic, 365 days = ~0.8 score)
        tenure_score = min(np.log1p(metrics.days_on_platform) / 8, 0.8)
        
        # Verification status bonus
        verification_bonus = 0.2 if metrics.is_verified else 0.0
        
        # Category maturity
        category_scores = {
            SellerCategory.INDIVIDUAL: 0.3,
            SellerCategory.SMALL_BUSINESS: 0.6,
            SellerCategory.ENTERPRISE: 0.9,
            SellerCategory.BRAND_AUTHORIZED: 1.0
        }
        category_score = category_scores.get(metrics.category, 0.3)
        
        # Warranty and policies
        warranty_bonus = 0.1 if metrics.has_warranty else 0.0
        return_policy_bonus = min(metrics.return_policy_days / 30, 0.1)  # Max 10% for 30+ days
        
        # Combined maturity score
        maturity = (
            tenure_score * 0.4 +
            category_score * 0.3 +
            verification_bonus +
            warranty_bonus +
            return_policy_bonus
        )
        
        return max(min(maturity, 1.0), 0.0)
    
    def calculate_reliability_score(self, metrics: SellerMetrics) -> float:
        """
        Calculate reliability score based on consistency and responsiveness.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Reliability score (0 to 1)
        """
        # Response time score (24 hours = good, 1 hour = excellent)
        response_score = max(0, 1 - metrics.response_time_hours / 24)
        response_score = min(response_score, 1.0)
        
        # Consistency in delivery (low variance in delivery times is good)
        # For now, use a proxy based on performance
        if metrics.total_orders > 10:
            consistency_score = min(metrics.completed_orders / metrics.total_orders, 1.0)
        else:
            consistency_score = 0.5  # Neutral for new sellers
        
        # Low cancellation rate indicates reliability
        cancellation_reliability = 1 - min(metrics.cancelled_orders / max(metrics.total_orders, 1), 0.5)
        
        # Combined reliability score
        reliability = (
            response_score * 0.4 +
            consistency_score * 0.3 +
            cancellation_reliability * 0.3
        )
        
        return max(min(reliability, 1.0), 0.0)
    
    def calculate_trust_indicators(self, metrics: SellerMetrics) -> Dict[str, float]:
        """
        Calculate various trust indicators for the seller.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Dictionary of trust indicator scores
        """
        return {
            'verification_status': 1.0 if metrics.is_verified else 0.0,
            'has_warranty': 1.0 if metrics.has_warranty else 0.0,
            'return_policy_score': min(metrics.return_policy_days / 30, 1.0),
            'high_volume_seller': 1.0 if metrics.total_orders > 1000 else 0.0,
            'low_complaint_rate': 1.0 if metrics.complaint_rate < 0.05 else 0.0,
            'fast_responder': 1.0 if metrics.response_time_hours < 4 else 0.0,
            'consistent_performer': 1.0 if metrics.completed_orders / max(metrics.total_orders, 1) > 0.95 else 0.0
        }
    
    def calculate_risk_factors(self, metrics: SellerMetrics) -> Dict[str, float]:
        """
        Calculate risk factors for the seller.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Dictionary of risk factor scores (higher = more risky)
        """
        return {
            'high_refund_rate': min(metrics.refund_rate * 10, 1.0),
            'high_complaint_rate': min(metrics.complaint_rate * 20, 1.0),
            'slow_delivery': min(max(metrics.avg_delivery_time - 3, 0) / 7, 1.0),
            'new_seller_risk': 1.0 if metrics.days_on_platform < 30 else 0.0,
            'low_rating_risk': max(0, (3.0 - metrics.avg_rating) / 2.0),
            'high_cancellation_rate': min(metrics.cancelled_orders / max(metrics.total_orders, 1) * 5, 1.0)
        }
    
    def calculate_temporal_features(self, metrics: SellerMetrics) -> Dict[str, float]:
        """
        Calculate temporal patterns and features.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Dictionary of temporal features
        """
        return {
            'platform_tenure_months': metrics.days_on_platform / 30.0,
            'recent_activity_score': min(metrics.recent_order_velocity / 50, 1.0),
            'orders_per_day': metrics.total_orders / max(metrics.days_on_platform, 1),
            'velocity_trend': min(metrics.recent_order_velocity / max(metrics.total_orders / max(metrics.days_on_platform / 30, 1), 1), 2.0)
        }
    
    def calculate_category_features(self, metrics: SellerMetrics) -> Dict[str, float]:
        """
        Calculate category-based features using one-hot encoding.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            Dictionary of category features
        """
        return {
            'is_individual': 1.0 if metrics.category == SellerCategory.INDIVIDUAL else 0.0,
            'is_small_business': 1.0 if metrics.category == SellerCategory.SMALL_BUSINESS else 0.0,
            'is_enterprise': 1.0 if metrics.category == SellerCategory.ENTERPRISE else 0.0,
            'is_brand_authorized': 1.0 if metrics.category == SellerCategory.BRAND_AUTHORIZED else 0.0
        }
    
    def analyze_seller(self, metrics: SellerMetrics) -> SellerBehaviorFeatures:
        """
        Perform complete seller behavior analysis.
        
        Args:
            metrics: Seller metrics data
            
        Returns:
            SellerBehaviorFeatures containing all analyzed features
        """
        # Calculate main scores
        performance_score = self.calculate_performance_score(metrics)
        satisfaction_score = self.calculate_customer_satisfaction_score(metrics)
        maturity_score = self.calculate_business_maturity_score(metrics)
        reliability_score = self.calculate_reliability_score(metrics)
        
        # Calculate additional features
        trust_indicators = self.calculate_trust_indicators(metrics)
        risk_factors = self.calculate_risk_factors(metrics)
        temporal_features = self.calculate_temporal_features(metrics)
        category_features = self.calculate_category_features(metrics)
        
        return SellerBehaviorFeatures(
            performance_score=performance_score,
            reliability_score=reliability_score,
            customer_satisfaction_score=satisfaction_score,
            business_maturity_score=maturity_score,
            trust_indicators=trust_indicators,
            risk_factors=risk_factors,
            temporal_features=temporal_features,
            category_features=category_features
        )
    
    def get_overall_seller_score(self, features: SellerBehaviorFeatures) -> float:
        """
        Calculate overall seller score using weighted combination.
        
        Args:
            features: SellerBehaviorFeatures object
            
        Returns:
            Overall seller score (0 to 1)
        """
        overall_score = (
            features.performance_score * self.performance_weight +
            features.customer_satisfaction_score * self.satisfaction_weight +
            features.business_maturity_score * self.maturity_weight +
            features.reliability_score * self.reliability_weight
        )
        
        return max(min(overall_score, 1.0), 0.0)
    
    def get_feature_vector(self, features: SellerBehaviorFeatures) -> np.ndarray:
        """
        Convert SellerBehaviorFeatures to a single feature vector for ML models.
        
        Args:
            features: SellerBehaviorFeatures object
            
        Returns:
            Combined feature vector
        """
        feature_list = []
        
        # Main scores
        feature_list.extend([
            features.performance_score,
            features.reliability_score,
            features.customer_satisfaction_score,
            features.business_maturity_score
        ])
        
        # Trust indicators
        feature_list.extend(features.trust_indicators.values())
        
        # Risk factors
        feature_list.extend(features.risk_factors.values())
        
        # Temporal features
        feature_list.extend(features.temporal_features.values())
        
        # Category features
        feature_list.extend(features.category_features.values())
        
        return np.array(feature_list)


# Example usage and testing
if __name__ == "__main__":
    # Create sample seller metrics
    sample_sellers = [
        SellerMetrics(
            seller_id="seller_1",
            total_orders=500,
            completed_orders=475,
            cancelled_orders=15,
            returned_orders=25,
            avg_rating=4.3,
            total_reviews=200,
            days_on_platform=365,
            avg_delivery_time=3.2,
            refund_rate=0.05,
            complaint_rate=0.02,
            response_time_hours=2.5,
            category=SellerCategory.SMALL_BUSINESS,
            is_verified=True,
            has_warranty=True,
            return_policy_days=15,
            recent_order_velocity=25
        ),
        SellerMetrics(
            seller_id="seller_2",
            total_orders=50,
            completed_orders=40,
            cancelled_orders=8,
            returned_orders=10,
            avg_rating=3.8,
            total_reviews=30,
            days_on_platform=90,
            avg_delivery_time=5.1,
            refund_rate=0.20,
            complaint_rate=0.15,
            response_time_hours=12.0,
            category=SellerCategory.INDIVIDUAL,
            is_verified=False,
            has_warranty=False,
            return_policy_days=7,
            recent_order_velocity=5
        )
    ]
    
    # Initialize analyzer
    analyzer = SellerBehaviorAnalyzer()
    
    # Analyze sellers
    for seller_metrics in sample_sellers:
        features = analyzer.analyze_seller(seller_metrics)
        overall_score = analyzer.get_overall_seller_score(features)
        feature_vector = analyzer.get_feature_vector(features)
        
        print(f"\nSeller {seller_metrics.seller_id}:")
        print(f"Overall Score: {overall_score:.3f}")
        print(f"Performance: {features.performance_score:.3f}")
        print(f"Satisfaction: {features.customer_satisfaction_score:.3f}")
        print(f"Maturity: {features.business_maturity_score:.3f}")
        print(f"Reliability: {features.reliability_score:.3f}")
        print(f"Feature vector length: {len(feature_vector)}")