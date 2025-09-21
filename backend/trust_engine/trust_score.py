"""
Trust Score Ensemble Model
==========================

Implements the core trust scoring system using ensemble methods with SHAP explainability.
Mathematical formulation: S = 100 × (1 - σ(Σ αm*hm(x)))

This module combines text, image, and seller behavior features into a unified trust score.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple, Union
import joblib
import logging
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path

# ML imports
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, roc_auc_score, precision_recall_curve
import shap

# Internal imports
from .text_features import TextFeatureExtractor, TextFeatures
from .image_features import ImageFeatureExtractor, ImageFeatures, MockImageFeatureExtractor
from .seller_behavior import SellerBehaviorAnalyzer, SellerBehaviorFeatures, SellerMetrics

logger = logging.getLogger(__name__)


@dataclass
class TrustScoreResult:
    """Container for trust score results with explainability."""
    trust_score: float  # 0-100 scale
    confidence: float   # 0-1 scale
    risk_level: str     # "low", "medium", "high"
    explanation: Dict[str, float]  # Feature contributions
    component_scores: Dict[str, float]  # Individual component scores
    recommendations: List[str]  # Actionable recommendations


@dataclass
class ProductData:
    """Container for product data used in trust scoring."""
    product_id: str
    title: str
    description: str
    image_path: Optional[str]
    seller_metrics: SellerMetrics
    price: float
    category: str
    additional_features: Optional[Dict[str, Any]] = None


class TrustScoreEnsemble:
    """
    Advanced trust scoring system using ensemble of ML models with SHAP explainability.
    
    Architecture:
    - Multi-modal feature extraction (text, image, seller)
    - Ensemble of complementary ML models
    - SHAP-based explainability
    - Risk level classification
    - Actionable recommendations
    """
    
    def __init__(
        self,
        text_weight: float = 0.3,
        image_weight: float = 0.3,
        seller_weight: float = 0.4,
        ensemble_models: Optional[List[str]] = None,
        use_mock_image: bool = False
    ):
        """
        Initialize the trust score ensemble.
        
        Args:
            text_weight: Weight for text features
            image_weight: Weight for image features  
            seller_weight: Weight for seller features
            ensemble_models: List of models to use in ensemble
            use_mock_image: Whether to use mock image extractor for testing
        """
        # Validate weights
        total_weight = text_weight + image_weight + seller_weight
        if abs(total_weight - 1.0) > 1e-6:
            raise ValueError(f"Weights must sum to 1.0, got {total_weight}")
        
        self.text_weight = text_weight
        self.image_weight = image_weight
        self.seller_weight = seller_weight
        
        # Initialize feature extractors
        self.text_extractor = TextFeatureExtractor()
        if use_mock_image:
            self.image_extractor = MockImageFeatureExtractor()
        else:
            self.image_extractor = ImageFeatureExtractor()
        self.seller_analyzer = SellerBehaviorAnalyzer()
        
        # Initialize ML models
        if ensemble_models is None:
            ensemble_models = ['random_forest', 'gradient_boosting', 'logistic_regression']
        
        self.models = {}
        self.scalers = {}
        self.explainers = {}
        
        for model_name in ensemble_models:
            self.models[model_name] = self._create_model(model_name)
            self.scalers[model_name] = StandardScaler()
        
        self.is_fitted = False
        self.feature_names = []
        
        logger.info(f"Trust score ensemble initialized with models: {ensemble_models}")
    
    def _create_model(self, model_name: str):
        """Create a specific ML model."""
        if model_name == 'random_forest':
            return RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                class_weight='balanced'
            )
        elif model_name == 'gradient_boosting':
            return GradientBoostingClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42
            )
        elif model_name == 'logistic_regression':
            return LogisticRegression(
                random_state=42,
                class_weight='balanced',
                max_iter=1000
            )
        else:
            raise ValueError(f"Unsupported model: {model_name}")
    
    def extract_features(self, product_data: ProductData) -> np.ndarray:
        """
        Extract all features for a product.
        
        Args:
            product_data: Product data container
            
        Returns:
            Combined feature vector
        """
        features = []
        
        # Extract text features
        combined_text = f"{product_data.title} {product_data.description}"
        if self.text_extractor.is_fitted:
            text_features = self.text_extractor.transform([combined_text])[0]
        else:
            # For inference without fitting, create dummy features
            text_features = TextFeatures(
                tfidf_features=np.zeros(100),
                feature_names=[],
                trust_keywords_score=0.0,
                sentiment_indicators={'positive_ratio': 0.0, 'negative_ratio': 0.0, 'neutral_ratio': 1.0},
                readability_score=0.5,
                length_features={'char_count': len(combined_text), 'word_count': len(combined_text.split()), 'sentence_count': 1, 'avg_word_length': 5}
            )
        
        text_vector = self.text_extractor.get_feature_vector(text_features)
        
        # Extract image features
        if product_data.image_path:
            image_features = self.image_extractor.extract_features(product_data.image_path)
        else:
            # Default image features for products without images
            if hasattr(self.image_extractor, 'extract_features'):
                image_features = self.image_extractor.extract_features("default.jpg")
            else:
                from .image_features import ImageFeatures
                image_features = ImageFeatures(
                    cnn_features=np.zeros(512),
                    quality_score=0.5,
                    brightness_score=0.5,
                    contrast_score=0.5,
                    color_diversity=0.5,
                    aspect_ratio=1.0,
                    resolution_score=0.5,
                    trust_visual_indicators={
                        'professional_appearance': 0.5,
                        'background_cleanliness': 0.5,
                        'image_completeness': 0.5,
                        'overall_trust_visual': 0.5
                    }
                )
        
        image_vector = self.image_extractor.get_feature_vector(image_features)
        
        # Extract seller features
        seller_features = self.seller_analyzer.analyze_seller(product_data.seller_metrics)
        seller_vector = self.seller_analyzer.get_feature_vector(seller_features)
        
        # Combine features with weights
        weighted_features = np.concatenate([
            text_vector * self.text_weight,
            image_vector * self.image_weight,
            seller_vector * self.seller_weight
        ])
        
        # Add additional product features
        additional_features = [
            np.log1p(product_data.price),  # Log-scaled price
            len(product_data.category.split()) if product_data.category else 1,  # Category complexity
        ]
        
        # Add custom features if provided
        if product_data.additional_features:
            for key, value in product_data.additional_features.items():
                if isinstance(value, (int, float)):
                    additional_features.append(float(value))
        
        # Combine all features
        all_features = np.concatenate([weighted_features, additional_features])
        
        return all_features
    
    def create_feature_names(self, sample_product: ProductData) -> List[str]:
        """Create feature names for interpretability."""
        names = []
        
        # Text feature names
        text_names = [f"text_tfidf_{i}" for i in range(100)]  # Assuming 100 TF-IDF features
        text_names.extend(['text_trust_keywords', 'text_positive_sentiment', 
                          'text_negative_sentiment', 'text_neutral_sentiment',
                          'text_readability', 'text_char_count', 'text_word_count',
                          'text_sentence_count', 'text_avg_word_length'])
        names.extend(text_names)
        
        # Image feature names
        image_names = [f"image_cnn_{i}" for i in range(512)]  # CNN features
        image_names.extend(['image_quality', 'image_brightness', 'image_contrast',
                           'image_color_diversity', 'image_aspect_ratio', 'image_resolution',
                           'image_professional', 'image_background_clean', 
                           'image_completeness', 'image_trust_visual'])
        names.extend(image_names)
        
        # Seller feature names
        seller_names = ['seller_performance', 'seller_reliability', 'seller_satisfaction', 'seller_maturity']
        seller_names.extend(['seller_verified', 'seller_warranty', 'seller_return_policy',
                            'seller_high_volume', 'seller_low_complaints', 'seller_fast_response',
                            'seller_consistent'])
        seller_names.extend(['risk_refund', 'risk_complaints', 'risk_slow_delivery',
                            'risk_new_seller', 'risk_low_rating', 'risk_cancellations'])
        seller_names.extend(['temporal_tenure', 'temporal_activity', 'temporal_orders_per_day',
                            'temporal_velocity_trend'])
        seller_names.extend(['category_individual', 'category_small_business',
                            'category_enterprise', 'category_brand_authorized'])
        names.extend(seller_names)
        
        # Additional features
        names.extend(['product_price_log', 'category_complexity'])
        
        return names
    
    def fit(self, products: List[ProductData], trust_labels: List[int]) -> 'TrustScoreEnsemble':
        """
        Fit the ensemble models on training data.
        
        Args:
            products: List of product data
            trust_labels: Binary trust labels (1 = trustworthy, 0 = risky)
            
        Returns:
            Self (fitted ensemble)
        """
        logger.info(f"Fitting trust score ensemble on {len(products)} products")
        
        # Extract features for all products
        X = []
        combined_texts = []
        
        for product in products:
            features = self.extract_features(product)
            X.append(features)
            combined_texts.append(f"{product.title} {product.description}")
        
        X = np.array(X)
        y = np.array(trust_labels)
        
        # Fit text extractor
        self.text_extractor.fit(combined_texts)
        
        # Create feature names
        self.feature_names = self.create_feature_names(products[0])
        
        # Re-extract features with fitted text extractor
        X = []
        for product in products:
            features = self.extract_features(product)
            X.append(features)
        X = np.array(X)
        
        # Fit each model in the ensemble
        for model_name, model in self.models.items():
            logger.info(f"Fitting {model_name}")
            
            # Scale features
            X_scaled = self.scalers[model_name].fit_transform(X)
            
            # Fit model
            model.fit(X_scaled, y)
            
            # Create SHAP explainer
            if model_name == 'random_forest':
                self.explainers[model_name] = shap.TreeExplainer(model)
            elif model_name == 'gradient_boosting':
                self.explainers[model_name] = shap.TreeExplainer(model)
            else:
                self.explainers[model_name] = shap.LinearExplainer(model, X_scaled)
        
        self.is_fitted = True
        logger.info("Trust score ensemble fitted successfully")
        
        # Evaluate models
        self._evaluate_models(X, y)
        
        return self
    
    def _evaluate_models(self, X: np.ndarray, y: np.ndarray):
        """Evaluate ensemble models and log performance."""
        logger.info("Evaluating ensemble models:")
        
        for model_name, model in self.models.items():
            X_scaled = self.scalers[model_name].transform(X)
            
            # Cross-validation score
            cv_scores = cross_val_score(model, X_scaled, y, cv=5, scoring='roc_auc')
            
            # Predictions for detailed metrics
            y_pred_proba = model.predict_proba(X_scaled)[:, 1]
            auc_score = roc_auc_score(y, y_pred_proba)
            
            logger.info(f"{model_name}: CV AUC = {cv_scores.mean():.3f} ± {cv_scores.std():.3f}, AUC = {auc_score:.3f}")
    
    def predict_trust_score(self, product_data: ProductData) -> TrustScoreResult:
        """
        Predict trust score for a product with full explainability.
        
        Args:
            product_data: Product data to score
            
        Returns:
            TrustScoreResult with score, confidence, and explanations
        """
        if not self.is_fitted:
            raise ValueError("TrustScoreEnsemble must be fitted before prediction")
        
        # Extract features
        features = self.extract_features(product_data)
        features = features.reshape(1, -1)
        
        # Get predictions from all models
        predictions = {}
        probabilities = {}
        explanations = {}
        
        for model_name, model in self.models.items():
            # Scale features
            features_scaled = self.scalers[model_name].transform(features)
            
            # Get prediction
            pred_proba = model.predict_proba(features_scaled)[0]
            probabilities[model_name] = pred_proba[1]  # Probability of being trustworthy
            
            # Get SHAP explanations
            if model_name in self.explainers:
                try:
                    shap_values = self.explainers[model_name].shap_values(features_scaled)
                    if isinstance(shap_values, list):
                        shap_values = shap_values[1]  # For binary classification
                    explanations[model_name] = shap_values[0]
                except Exception as e:
                    logger.warning(f"Could not generate SHAP explanations for {model_name}: {e}")
                    explanations[model_name] = np.zeros(len(features[0]))
        
        # Ensemble prediction (weighted average)
        ensemble_prob = np.mean(list(probabilities.values()))
        
        # Convert to 0-100 trust score (higher = more trustworthy)
        trust_score = ensemble_prob * 100
        
        # Calculate confidence based on model agreement
        prob_std = np.std(list(probabilities.values()))
        confidence = max(0, 1 - prob_std * 2)  # Lower std = higher confidence
        
        # Determine risk level
        if trust_score >= 75:
            risk_level = "low"
        elif trust_score >= 50:
            risk_level = "medium"
        else:
            risk_level = "high"
        
        # Aggregate explanations
        avg_explanations = np.mean(list(explanations.values()), axis=0)
        
        # Create feature importance dictionary
        feature_importance = {}
        if len(self.feature_names) == len(avg_explanations):
            # Get top contributing features
            top_indices = np.argsort(np.abs(avg_explanations))[-10:]
            for idx in top_indices:
                feature_importance[self.feature_names[idx]] = float(avg_explanations[idx])
        
        # Calculate component scores
        component_scores = self._calculate_component_scores(product_data)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(product_data, trust_score, component_scores)
        
        return TrustScoreResult(
            trust_score=float(trust_score),
            confidence=float(confidence),
            risk_level=risk_level,
            explanation=feature_importance,
            component_scores=component_scores,
            recommendations=recommendations
        )
    
    def _calculate_component_scores(self, product_data: ProductData) -> Dict[str, float]:
        """Calculate individual component scores for transparency."""
        # Text component
        combined_text = f"{product_data.title} {product_data.description}"
        if self.text_extractor.is_fitted:
            text_features = self.text_extractor.transform([combined_text])[0]
            text_score = max(0, min(100, (text_features.trust_keywords_score + 1) * 50))
        else:
            text_score = 50.0
        
        # Image component
        if product_data.image_path:
            image_features = self.image_extractor.extract_features(product_data.image_path)
            image_score = image_features.trust_visual_indicators['overall_trust_visual'] * 100
        else:
            image_score = 50.0
        
        # Seller component
        seller_features = self.seller_analyzer.analyze_seller(product_data.seller_metrics)
        seller_score = self.seller_analyzer.get_overall_seller_score(seller_features) * 100
        
        return {
            'text_score': float(text_score),
            'image_score': float(image_score),
            'seller_score': float(seller_score)
        }
    
    def _generate_recommendations(
        self, 
        product_data: ProductData, 
        trust_score: float,
        component_scores: Dict[str, float]
    ) -> List[str]:
        """Generate actionable recommendations based on trust analysis."""
        recommendations = []
        
        # Low trust score recommendations
        if trust_score < 50:
            recommendations.append("⚠️ Exercise caution - this product has multiple trust concerns")
        
        # Text-based recommendations
        if component_scores['text_score'] < 60:
            recommendations.append("📝 Product description could be more detailed and professional")
        
        # Image-based recommendations
        if component_scores['image_score'] < 60:
            recommendations.append("📸 Product images could be of higher quality or more professional")
        
        # Seller-based recommendations
        if component_scores['seller_score'] < 60:
            recommendations.append("👤 Consider checking seller reviews and return policy carefully")
        
        # Positive recommendations
        if trust_score >= 75:
            recommendations.append("✅ This product shows strong trust indicators across multiple factors")
        
        if product_data.seller_metrics.is_verified:
            recommendations.append("🔒 Seller is verified on the platform")
        
        if product_data.seller_metrics.has_warranty:
            recommendations.append("🛡️ Product comes with warranty protection")
        
        return recommendations
    
    def save_model(self, model_path: str):
        """Save the fitted ensemble model."""
        if not self.is_fitted:
            raise ValueError("Cannot save unfitted model")
        
        model_data = {
            'models': self.models,
            'scalers': self.scalers,
            'text_extractor': self.text_extractor,
            'feature_names': self.feature_names,
            'weights': {
                'text_weight': self.text_weight,
                'image_weight': self.image_weight,
                'seller_weight': self.seller_weight
            },
            'metadata': {
                'version': '1.0.0',
                'trained_at': datetime.now().isoformat(),
                'is_fitted': self.is_fitted
            }
        }
        
        joblib.dump(model_data, model_path)
        logger.info(f"Model saved to {model_path}")
    
    def load_model(self, model_path: str):
        """Load a pre-trained ensemble model."""
        model_data = joblib.load(model_path)
        
        self.models = model_data['models']
        self.scalers = model_data['scalers']
        self.text_extractor = model_data['text_extractor']
        self.feature_names = model_data['feature_names']
        
        weights = model_data['weights']
        self.text_weight = weights['text_weight']
        self.image_weight = weights['image_weight']
        self.seller_weight = weights['seller_weight']
        
        self.is_fitted = model_data['metadata']['is_fitted']
        
        logger.info(f"Model loaded from {model_path}")


# Example usage and testing
if __name__ == "__main__":
    from .seller_behavior import SellerCategory
    
    # Create sample data
    sample_products = [
        ProductData(
            product_id="prod_1",
            title="Authentic Apple iPhone 13 Pro",
            description="Brand new authentic Apple iPhone 13 Pro with warranty. Genuine product with original packaging.",
            image_path="iphone13.jpg",
            seller_metrics=SellerMetrics(
                seller_id="seller_1", total_orders=1000, completed_orders=950,
                cancelled_orders=20, returned_orders=30, avg_rating=4.5,
                total_reviews=500, days_on_platform=730, avg_delivery_time=2.5,
                refund_rate=0.03, complaint_rate=0.01, response_time_hours=2.0,
                category=SellerCategory.ENTERPRISE, is_verified=True,
                has_warranty=True, return_policy_days=30, recent_order_velocity=50
            ),
            price=999.99,
            category="Electronics"
        ),
        ProductData(
            product_id="prod_2",
            title="cheap phone copy",
            description="phone very cheap good deal",
            image_path=None,
            seller_metrics=SellerMetrics(
                seller_id="seller_2", total_orders=10, completed_orders=6,
                cancelled_orders=3, returned_orders=4, avg_rating=2.8,
                total_reviews=8, days_on_platform=30, avg_delivery_time=8.0,
                refund_rate=0.40, complaint_rate=0.30, response_time_hours=24.0,
                category=SellerCategory.INDIVIDUAL, is_verified=False,
                has_warranty=False, return_policy_days=0, recent_order_velocity=2
            ),
            price=99.99,
            category="Electronics"
        )
    ]
    
    # Labels (1 = trustworthy, 0 = risky)
    labels = [1, 0]
    
    # Initialize and test ensemble
    ensemble = TrustScoreEnsemble(use_mock_image=True)
    
    # Fit the model
    ensemble.fit(sample_products, labels)
    
    # Predict trust scores
    for product in sample_products:
        result = ensemble.predict_trust_score(product)
        print(f"\nProduct: {product.product_id}")
        print(f"Trust Score: {result.trust_score:.1f}/100")
        print(f"Risk Level: {result.risk_level}")
        print(f"Confidence: {result.confidence:.3f}")
        print(f"Component Scores: {result.component_scores}")
        print(f"Recommendations: {result.recommendations[:2]}")  # Show first 2