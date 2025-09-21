"""
Pydantic Schemas for API Responses
=================================

Data models for API request/response serialization.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Any, Optional


class SellerDashboardResponse(BaseModel):
    """Comprehensive seller dashboard summary."""
    seller_id: str
    seller_name: str
    performance_grade: str
    trust_score: float
    total_products: int
    total_orders: int
    total_revenue: float
    recent_orders_30d: int
    recent_revenue_30d: float
    delivery_success_rate: float
    avg_rating: float
    active_fraud_alerts: int
    last_updated: datetime

    class Config:
        from_attributes = True


class SellerPerformanceMetrics(BaseModel):
    """Detailed seller performance metrics."""
    seller_id: str
    period_days: int
    total_orders: int
    delivered_orders: int
    cancelled_orders: int
    returned_orders: int
    delivery_rate: float
    cancellation_rate: float
    return_rate: float
    avg_delivery_time_days: float
    total_revenue: float
    avg_order_value: float
    avg_rating: float
    total_reviews: int
    calculated_at: datetime

    class Config:
        from_attributes = True


class TrustScoreInsights(BaseModel):
    """Trust score breakdown and insights."""
    seller_id: str
    overall_trust_score: float
    text_quality_score: float
    image_quality_score: float
    seller_reliability_score: float
    delivery_performance_score: float
    customer_satisfaction_score: float
    fraud_risk_score: float
    total_products_analyzed: int
    high_trust_products: int
    medium_trust_products: int
    low_trust_products: int
    recommendations: List[Dict[str, str]]
    last_updated: datetime

    class Config:
        from_attributes = True


class FraudAlertSummary(BaseModel):
    """Fraud alerts and security summary."""
    seller_id: str
    period_days: int
    total_alerts: int
    active_alerts: int
    high_priority_alerts: int
    total_financial_impact: float
    fraud_type_distribution: Dict[str, int]
    recent_alerts: List[Dict[str, Any]]
    security_recommendations: List[Dict[str, str]]
    generated_at: datetime

    class Config:
        from_attributes = True


class ProductPerformance(BaseModel):
    """Individual product performance metrics."""
    product_id: str
    product_title: str
    trust_score: float
    total_orders: int
    total_revenue: float
    avg_rating: float
    total_reviews: int
    price: float
    created_at: datetime

    class Config:
        from_attributes = True


class RevenueAnalytics(BaseModel):
    """Revenue analytics and trends."""
    seller_id: str
    period_days: int
    total_revenue: float
    avg_order_value: float
    revenue_growth_rate: float
    top_products_by_revenue: List[Dict[str, Any]]
    monthly_revenue_trend: List[Dict[str, float]]
    payment_method_distribution: Dict[str, float]
    calculated_at: datetime

    class Config:
        from_attributes = True


class CustomerInsights(BaseModel):
    """Customer behavior and demographics insights."""
    seller_id: str
    period_days: int
    total_customers: int
    new_customers: int
    repeat_customers: int
    customer_retention_rate: float
    avg_customer_lifetime_value: float
    top_customer_cities: List[Dict[str, Any]]
    customer_satisfaction_distribution: Dict[str, int]
    calculated_at: datetime

    class Config:
        from_attributes = True


# Trust API Schemas (from previous trust_api.py)
class TrustScoreRequest(BaseModel):
    """Request model for trust score calculation."""
    product_id: str
    title: str
    description: str
    price: float
    seller_id: str
    image_urls: List[str] = []
    category: str
    subcategory: str

    class Config:
        from_attributes = True


class TrustScoreResponse(BaseModel):
    """Response model for trust score calculation."""
    product_id: str
    trust_score: float
    confidence: float
    risk_level: str
    explanation: str
    recommendations: List[str]
    processing_time_ms: float
    timestamp: datetime

    class Config:
        from_attributes = True


class FraudDetectionRequest(BaseModel):
    """Request model for fraud detection."""
    order_id: str
    customer_id: str
    seller_id: str
    order_amount: float
    payment_method: str
    delivery_address: Dict[str, str]
    is_first_time_customer: bool
    delivery_speed_requested: str

    class Config:
        from_attributes = True


class FraudDetectionResponse(BaseModel):
    """Response model for fraud detection."""
    order_id: str
    fraud_risk_score: float
    risk_level: str
    fraud_indicators: List[str]
    recommendations: List[str]
    requires_manual_review: bool
    processing_time_ms: float
    timestamp: datetime

    class Config:
        from_attributes = True


class BatchProcessingRequest(BaseModel):
    """Request model for batch processing."""
    product_ids: List[str] = Field(..., max_items=100)
    processing_type: str = Field(..., regex="^(trust_score|fraud_detection)$")
    priority: str = Field(default="normal", regex="^(low|normal|high)$")

    class Config:
        from_attributes = True


class BatchProcessingResponse(BaseModel):
    """Response model for batch processing."""
    batch_id: str
    total_items: int
    processing_status: str
    estimated_completion_minutes: int
    results_url: str
    timestamp: datetime

    class Config:
        from_attributes = True


class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    version: str
    dependencies: Dict[str, str]

    class Config:
        from_attributes = True