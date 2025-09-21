"""
Isolation Forest-based Fraud Detection
=======================================

Implements real-time delivery fraud detection using Isolation Forest algorithm
with mathematical formulation: a(x) = 2^(-E(h(x))/c(n))

This module detects anomalies in delivery patterns, payment behavior, and order characteristics.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple, Union
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import joblib
from pathlib import Path

# ML imports
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import warnings

logger = logging.getLogger(__name__)


class FraudType(Enum):
    """Types of fraud that can be detected."""
    DELIVERY_FRAUD = "delivery_fraud"
    PAYMENT_FRAUD = "payment_fraud"
    ORDER_MANIPULATION = "order_manipulation"
    FAKE_ORDERS = "fake_orders"
    REFUND_ABUSE = "refund_abuse"


@dataclass
class DeliveryEvent:
    """Container for delivery tracking events."""
    order_id: str
    event_type: str  # "picked_up", "in_transit", "out_for_delivery", "delivered", "failed"
    timestamp: datetime
    location_lat: Optional[float]
    location_lon: Optional[float]
    delivery_partner_id: str
    customer_address_verified: bool
    otp_verified: bool
    photo_proof: bool
    signature_required: bool
    delivery_time_minutes: Optional[int]
    distance_from_hub_km: float
    weather_condition: Optional[str]


@dataclass
class OrderData:
    """Container for order information used in fraud detection."""
    order_id: str
    customer_id: str
    seller_id: str
    product_id: str
    order_amount: float
    payment_method: str
    order_timestamp: datetime
    customer_phone_verified: bool
    customer_email_verified: bool
    shipping_address_matches_billing: bool
    is_first_time_customer: bool
    customer_orders_last_30_days: int
    product_category: str
    discount_percentage: float
    delivery_events: List[DeliveryEvent]
    expected_delivery_time_hours: int
    delivery_charges: float
    cod_order: bool


@dataclass
class FraudDetectionResult:
    """Container for fraud detection results."""
    order_id: str
    fraud_score: float  # 0-1 scale (higher = more fraudulent)
    risk_level: str     # "low", "medium", "high", "critical"
    fraud_types: List[FraudType]
    anomaly_score: float
    feature_contributions: Dict[str, float]
    recommendations: List[str]
    confidence: float
    should_flag: bool


class DeliveryFraudDetector:
    """
    Advanced delivery fraud detection using Isolation Forest and pattern analysis.
    
    Features analyzed:
    - Delivery timing patterns
    - Location anomalies
    - OTP and verification patterns
    - Customer behavior patterns
    - Payment method patterns
    - Delivery partner behavior
    """
    
    def __init__(
        self,
        contamination: float = 0.1,
        n_estimators: int = 100,
        max_samples: int = 256,
        random_state: int = 42,
        fraud_threshold: float = 0.85
    ):
        """
        Initialize the fraud detection system.
        
        Args:
            contamination: Expected proportion of outliers in dataset
            n_estimators: Number of trees in Isolation Forest
            max_samples: Number of samples to draw for each tree
            random_state: Random seed for reproducibility
            fraud_threshold: Threshold above which orders are flagged (0-1)
        """
        self.contamination = contamination
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.random_state = random_state
        self.fraud_threshold = fraud_threshold
        
        # Initialize models
        self.isolation_forest = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            max_samples=max_samples,
            random_state=random_state
        )
        
        self.scaler = RobustScaler()  # Robust to outliers
        
        self.is_fitted = False
        self.feature_names = []
        
        logger.info("Delivery fraud detector initialized")
    
    def extract_delivery_features(self, order_data: OrderData) -> np.ndarray:
        """
        Extract comprehensive features from order and delivery data.
        
        Args:
            order_data: Order data container
            
        Returns:
            Feature vector for fraud detection
        """
        features = []
        
        # === DELIVERY TIMING FEATURES ===
        delivery_events = order_data.delivery_events
        if delivery_events:
            # Total delivery time
            first_event = min(delivery_events, key=lambda x: x.timestamp)
            last_event = max(delivery_events, key=lambda x: x.timestamp)
            total_delivery_hours = (last_event.timestamp - first_event.timestamp).total_seconds() / 3600
            features.append(total_delivery_hours)
            
            # Delivery speed ratio (actual vs expected)
            delivery_speed_ratio = total_delivery_hours / max(order_data.expected_delivery_time_hours, 1)
            features.append(delivery_speed_ratio)
            
            # Number of delivery events
            features.append(len(delivery_events))
            
            # Failed delivery attempts
            failed_attempts = sum(1 for event in delivery_events if event.event_type == "failed")
            features.append(failed_attempts)
            
            # Time between events (average)
            if len(delivery_events) > 1:
                time_diffs = []
                for i in range(1, len(delivery_events)):
                    diff = (delivery_events[i].timestamp - delivery_events[i-1].timestamp).total_seconds() / 3600
                    time_diffs.append(diff)
                avg_time_between_events = np.mean(time_diffs)
                features.append(avg_time_between_events)
            else:
                features.append(0)
            
            # Delivery time variance (unusual patterns)
            delivery_times = [event.delivery_time_minutes or 0 for event in delivery_events]
            features.append(np.std(delivery_times) if delivery_times else 0)
            
        else:
            # No delivery events - suspicious
            features.extend([0, 0, 0, 0, 0, 0])
        
        # === LOCATION FEATURES ===
        if delivery_events:
            # Location consistency
            locations = [(event.location_lat, event.location_lon) for event in delivery_events 
                        if event.location_lat and event.location_lon]
            if len(locations) > 1:
                # Calculate location variance
                lats = [loc[0] for loc in locations]
                lons = [loc[1] for loc in locations]
                location_variance = np.std(lats) + np.std(lons)
                features.append(location_variance)
            else:
                features.append(0)
            
            # Average distance from hub
            distances = [event.distance_from_hub_km for event in delivery_events]
            avg_distance = np.mean(distances) if distances else 0
            features.append(avg_distance)
            
            # Maximum distance from hub
            max_distance = max(distances) if distances else 0
            features.append(max_distance)
            
        else:
            features.extend([0, 0, 0])
        
        # === VERIFICATION FEATURES ===
        if delivery_events:
            # OTP verification rate
            otp_verified_count = sum(1 for event in delivery_events if event.otp_verified)
            otp_verification_rate = otp_verified_count / len(delivery_events)
            features.append(otp_verification_rate)
            
            # Photo proof rate
            photo_proof_count = sum(1 for event in delivery_events if event.photo_proof)
            photo_proof_rate = photo_proof_count / len(delivery_events)
            features.append(photo_proof_rate)
            
            # Address verification rate
            address_verified_count = sum(1 for event in delivery_events if event.customer_address_verified)
            address_verification_rate = address_verified_count / len(delivery_events)
            features.append(address_verification_rate)
            
        else:
            features.extend([0, 0, 0])
        
        # === CUSTOMER BEHAVIOR FEATURES ===
        features.append(1 if order_data.is_first_time_customer else 0)
        features.append(order_data.customer_orders_last_30_days)
        features.append(1 if order_data.customer_phone_verified else 0)
        features.append(1 if order_data.customer_email_verified else 0)
        features.append(1 if order_data.shipping_address_matches_billing else 0)
        
        # === ORDER CHARACTERISTICS ===
        features.append(np.log1p(order_data.order_amount))  # Log-scaled amount
        features.append(order_data.discount_percentage)
        features.append(1 if order_data.cod_order else 0)
        features.append(np.log1p(order_data.delivery_charges))
        
        # === TEMPORAL FEATURES ===
        # Hour of day when order was placed
        order_hour = order_data.order_timestamp.hour
        features.append(order_hour)
        
        # Day of week (0 = Monday)
        order_day = order_data.order_timestamp.weekday()
        features.append(order_day)
        
        # Is weekend order
        features.append(1 if order_day >= 5 else 0)
        
        # === PAYMENT METHOD FEATURES ===
        # One-hot encode payment methods
        payment_methods = ['credit_card', 'debit_card', 'upi', 'wallet', 'cod', 'bank_transfer']
        for method in payment_methods:
            features.append(1 if order_data.payment_method.lower() == method else 0)
        
        # === DELIVERY PARTNER FEATURES ===
        if delivery_events:
            # Number of unique delivery partners
            unique_partners = len(set(event.delivery_partner_id for event in delivery_events))
            features.append(unique_partners)
            
            # Delivery partner consistency (same partner throughout)
            partner_consistency = 1 if unique_partners == 1 else 0
            features.append(partner_consistency)
        else:
            features.extend([0, 0])
        
        return np.array(features)
    
    def create_feature_names(self) -> List[str]:
        """Create feature names for interpretability."""
        names = [
            # Delivery timing
            'total_delivery_hours', 'delivery_speed_ratio', 'num_delivery_events',
            'failed_attempts', 'avg_time_between_events', 'delivery_time_variance',
            
            # Location
            'location_variance', 'avg_distance_from_hub', 'max_distance_from_hub',
            
            # Verification
            'otp_verification_rate', 'photo_proof_rate', 'address_verification_rate',
            
            # Customer behavior
            'is_first_time_customer', 'orders_last_30_days', 'phone_verified',
            'email_verified', 'address_matches_billing',
            
            # Order characteristics
            'order_amount_log', 'discount_percentage', 'is_cod', 'delivery_charges_log',
            
            # Temporal
            'order_hour', 'order_day', 'is_weekend',
            
            # Payment methods
            'payment_credit_card', 'payment_debit_card', 'payment_upi',
            'payment_wallet', 'payment_cod', 'payment_bank_transfer',
            
            # Delivery partner
            'unique_delivery_partners', 'delivery_partner_consistency'
        ]
        
        return names
    
    def fit(self, orders: List[OrderData], fraud_labels: Optional[List[int]] = None) -> 'DeliveryFraudDetector':
        """
        Fit the fraud detection model on training data.
        
        Args:
            orders: List of order data
            fraud_labels: Optional binary labels (1 = fraud, 0 = normal) for evaluation
            
        Returns:
            Self (fitted detector)
        """
        logger.info(f"Fitting fraud detector on {len(orders)} orders")
        
        # Extract features
        X = []
        for order in orders:
            features = self.extract_delivery_features(order)
            X.append(features)
        
        X = np.array(X)
        
        # Create feature names
        self.feature_names = self.create_feature_names()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Fit Isolation Forest
        self.isolation_forest.fit(X_scaled)
        
        self.is_fitted = True
        logger.info("Fraud detector fitted successfully")
        
        # Evaluate if labels are provided
        if fraud_labels is not None:
            self._evaluate_model(X_scaled, fraud_labels)
        
        return self
    
    def _evaluate_model(self, X: np.ndarray, y: List[int]):
        """Evaluate the fraud detection model."""
        # Get anomaly scores
        anomaly_scores = self.isolation_forest.decision_function(X)
        
        # Convert to fraud probabilities (higher score = more normal)
        fraud_probs = 1 - (anomaly_scores - anomaly_scores.min()) / (anomaly_scores.max() - anomaly_scores.min())
        
        # Calculate AUC if we have labels
        if len(set(y)) > 1:  # More than one class
            auc_score = roc_auc_score(y, fraud_probs)
            logger.info(f"Fraud detection AUC: {auc_score:.3f}")
        
        # Get predictions based on threshold
        predictions = (fraud_probs > self.fraud_threshold).astype(int)
        
        logger.info(f"Fraud detection results:")
        logger.info(f"True positives: {sum((predictions == 1) & (np.array(y) == 1))}")
        logger.info(f"False positives: {sum((predictions == 1) & (np.array(y) == 0))}")
        logger.info(f"True negatives: {sum((predictions == 0) & (np.array(y) == 0))}")
        logger.info(f"False negatives: {sum((predictions == 0) & (np.array(y) == 1))}")
    
    def detect_fraud(self, order_data: OrderData) -> FraudDetectionResult:
        """
        Detect fraud for a single order with comprehensive analysis.
        
        Args:
            order_data: Order data to analyze
            
        Returns:
            FraudDetectionResult with detailed analysis
        """
        if not self.is_fitted:
            raise ValueError("DeliveryFraudDetector must be fitted before detection")
        
        # Extract features
        features = self.extract_delivery_features(order_data)
        features_scaled = self.scaler.transform(features.reshape(1, -1))
        
        # Get anomaly score
        anomaly_score = self.isolation_forest.decision_function(features_scaled)[0]
        
        # Convert to fraud probability (0-1 scale)
        # Lower anomaly score = higher fraud probability
        fraud_score = max(0, min(1, 0.5 - anomaly_score * 0.1))
        
        # Determine risk level
        if fraud_score >= 0.9:
            risk_level = "critical"
        elif fraud_score >= 0.7:
            risk_level = "high"
        elif fraud_score >= 0.4:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Determine specific fraud types
        fraud_types = self._identify_fraud_types(order_data, features, fraud_score)
        
        # Calculate feature contributions
        feature_contributions = self._calculate_feature_contributions(features, fraud_score)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(order_data, fraud_types, fraud_score)
        
        # Calculate confidence
        confidence = abs(fraud_score - 0.5) * 2  # Distance from neutral
        
        # Should flag for manual review
        should_flag = fraud_score >= self.fraud_threshold
        
        return FraudDetectionResult(
            order_id=order_data.order_id,
            fraud_score=fraud_score,
            risk_level=risk_level,
            fraud_types=fraud_types,
            anomaly_score=anomaly_score,
            feature_contributions=feature_contributions,
            recommendations=recommendations,
            confidence=confidence,
            should_flag=should_flag
        )
    
    def _identify_fraud_types(self, order_data: OrderData, features: np.ndarray, fraud_score: float) -> List[FraudType]:
        """Identify specific types of fraud based on feature analysis."""
        fraud_types = []
        
        # Extract feature values for analysis
        if len(features) >= 10:  # Ensure we have enough features
            # Delivery fraud indicators
            delivery_speed_ratio = features[1] if len(features) > 1 else 0
            failed_attempts = features[3] if len(features) > 3 else 0
            otp_verification_rate = features[9] if len(features) > 9 else 1
            
            # Check for delivery fraud
            if (delivery_speed_ratio > 2.0 or failed_attempts > 2 or 
                otp_verification_rate < 0.5) and fraud_score > 0.6:
                fraud_types.append(FraudType.DELIVERY_FRAUD)
            
            # Payment fraud indicators
            if order_data.cod_order and order_data.order_amount > 10000 and fraud_score > 0.7:
                fraud_types.append(FraudType.PAYMENT_FRAUD)
            
            # Order manipulation
            discount_percentage = features[16] if len(features) > 16 else 0
            if discount_percentage > 50 and order_data.is_first_time_customer and fraud_score > 0.5:
                fraud_types.append(FraudType.ORDER_MANIPULATION)
            
            # Fake orders
            if (order_data.is_first_time_customer and 
                not order_data.customer_phone_verified and 
                not order_data.customer_email_verified and 
                fraud_score > 0.8):
                fraud_types.append(FraudType.FAKE_ORDERS)
            
            # Refund abuse pattern
            if order_data.customer_orders_last_30_days > 10 and fraud_score > 0.6:
                fraud_types.append(FraudType.REFUND_ABUSE)
        
        return fraud_types
    
    def _calculate_feature_contributions(self, features: np.ndarray, fraud_score: float) -> Dict[str, float]:
        """Calculate feature contributions to fraud score."""
        contributions = {}
        
        if len(self.feature_names) == len(features):
            # Simple heuristic-based contributions
            for i, (name, value) in enumerate(zip(self.feature_names, features)):
                # Normalize contribution based on feature value and fraud score
                if 'verification' in name or 'verified' in name:
                    # Lower verification = higher fraud contribution
                    contribution = (1 - value) * fraud_score * 0.1
                elif 'failed' in name or 'variance' in name:
                    # Higher values = higher fraud contribution
                    contribution = value * fraud_score * 0.05
                else:
                    # General contribution
                    contribution = abs(value) * fraud_score * 0.02
                
                contributions[name] = min(contribution, 1.0)
        
        # Return top 5 contributors
        sorted_contributions = sorted(contributions.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_contributions[:5])
    
    def _generate_recommendations(
        self, 
        order_data: OrderData, 
        fraud_types: List[FraudType], 
        fraud_score: float
    ) -> List[str]:
        """Generate actionable recommendations based on fraud analysis."""
        recommendations = []
        
        if fraud_score >= 0.9:
            recommendations.append("🚨 CRITICAL: Immediately flag for manual review and potential cancellation")
        elif fraud_score >= 0.7:
            recommendations.append("⚠️ HIGH RISK: Require additional verification before delivery")
        elif fraud_score >= 0.4:
            recommendations.append("🔍 MEDIUM RISK: Monitor delivery closely and verify OTP")
        
        # Specific fraud type recommendations
        if FraudType.DELIVERY_FRAUD in fraud_types:
            recommendations.append("📦 Verify delivery address and require photo proof")
            recommendations.append("🔐 Mandate OTP verification for this delivery")
        
        if FraudType.PAYMENT_FRAUD in fraud_types:
            recommendations.append("💳 Verify payment method and customer identity")
            recommendations.append("🏦 Consider requiring additional payment verification")
        
        if FraudType.FAKE_ORDERS in fraud_types:
            recommendations.append("📞 Call customer to verify order authenticity")
            recommendations.append("🆔 Require government ID verification")
        
        if FraudType.REFUND_ABUSE in fraud_types:
            recommendations.append("📊 Review customer's order and refund history")
            recommendations.append("⏱️ Extend refund processing time for verification")
        
        # Customer-specific recommendations
        if order_data.is_first_time_customer:
            recommendations.append("👤 New customer - extra verification recommended")
        
        if not order_data.customer_phone_verified:
            recommendations.append("📱 Verify customer phone number before delivery")
        
        if order_data.cod_order and order_data.order_amount > 5000:
            recommendations.append("💰 High-value COD order - confirm availability of cash")
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def batch_detect_fraud(self, orders: List[OrderData]) -> List[FraudDetectionResult]:
        """
        Detect fraud for multiple orders efficiently.
        
        Args:
            orders: List of orders to analyze
            
        Returns:
            List of fraud detection results
        """
        logger.info(f"Running batch fraud detection on {len(orders)} orders")
        
        results = []
        for order in orders:
            try:
                result = self.detect_fraud(order)
                results.append(result)
            except Exception as e:
                logger.error(f"Error detecting fraud for order {order.order_id}: {e}")
                # Create a default result for failed cases
                results.append(FraudDetectionResult(
                    order_id=order.order_id,
                    fraud_score=0.5,
                    risk_level="unknown",
                    fraud_types=[],
                    anomaly_score=0.0,
                    feature_contributions={},
                    recommendations=["Error in fraud detection - manual review required"],
                    confidence=0.0,
                    should_flag=True
                ))
        
        return results
    
    def save_model(self, model_path: str):
        """Save the fitted fraud detection model."""
        if not self.is_fitted:
            raise ValueError("Cannot save unfitted model")
        
        model_data = {
            'isolation_forest': self.isolation_forest,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'fraud_threshold': self.fraud_threshold,
            'metadata': {
                'version': '1.0.0',
                'trained_at': datetime.now().isoformat(),
                'is_fitted': self.is_fitted
            }
        }
        
        joblib.dump(model_data, model_path)
        logger.info(f"Fraud detection model saved to {model_path}")
    
    def load_model(self, model_path: str):
        """Load a pre-trained fraud detection model."""
        model_data = joblib.load(model_path)
        
        self.isolation_forest = model_data['isolation_forest']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.fraud_threshold = model_data['fraud_threshold']
        self.is_fitted = model_data['metadata']['is_fitted']
        
        logger.info(f"Fraud detection model loaded from {model_path}")


# Example usage and testing
if __name__ == "__main__":
    # Create sample delivery events
    sample_events = [
        DeliveryEvent(
            order_id="order_1",
            event_type="picked_up",
            timestamp=datetime.now() - timedelta(hours=24),
            location_lat=12.9716,
            location_lon=77.5946,
            delivery_partner_id="partner_1",
            customer_address_verified=True,
            otp_verified=True,
            photo_proof=True,
            signature_required=False,
            delivery_time_minutes=30,
            distance_from_hub_km=5.2,
            weather_condition="clear"
        ),
        DeliveryEvent(
            order_id="order_1",
            event_type="delivered",
            timestamp=datetime.now() - timedelta(hours=2),
            location_lat=12.9716,
            location_lon=77.5946,
            delivery_partner_id="partner_1",
            customer_address_verified=True,
            otp_verified=True,
            photo_proof=True,
            signature_required=False,
            delivery_time_minutes=15,
            distance_from_hub_km=5.2,
            weather_condition="clear"
        )
    ]
    
    # Create sample orders
    sample_orders = [
        OrderData(
            order_id="order_1",
            customer_id="customer_1",
            seller_id="seller_1",
            product_id="product_1",
            order_amount=1500.0,
            payment_method="upi",
            order_timestamp=datetime.now() - timedelta(hours=25),
            customer_phone_verified=True,
            customer_email_verified=True,
            shipping_address_matches_billing=True,
            is_first_time_customer=False,
            customer_orders_last_30_days=3,
            product_category="Electronics",
            discount_percentage=10.0,
            delivery_events=sample_events,
            expected_delivery_time_hours=24,
            delivery_charges=50.0,
            cod_order=False
        )
    ]
    
    # Initialize and test detector
    detector = DeliveryFraudDetector()
    detector.fit(sample_orders)
    
    # Detect fraud
    result = detector.detect_fraud(sample_orders[0])
    
    print(f"Fraud Detection Test:")
    print(f"Order ID: {result.order_id}")
    print(f"Fraud Score: {result.fraud_score:.3f}")
    print(f"Risk Level: {result.risk_level}")
    print(f"Should Flag: {result.should_flag}")
    print(f"Fraud Types: {[ft.value for ft in result.fraud_types]}")
    print(f"Recommendations: {result.recommendations[:2]}")