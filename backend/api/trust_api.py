"""
Trust Score API Service
=======================

FastAPI service for real-time trust score inference with <200ms response time.
Provides REST endpoints for trust scoring, fraud detection, and model management.
"""

import asyncio
import logging
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager

# FastAPI imports
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
import uvicorn

# Internal imports
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trust_engine.trust_score import TrustScoreEnsemble, TrustScoreResult, ProductData
from trust_engine.seller_behavior import SellerMetrics, SellerCategory
from fraud_detection.delivery_fraud import DeliveryFraudDetector, OrderData, DeliveryEvent, FraudDetectionResult
import redis
import json
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global variables for models
trust_ensemble: Optional[TrustScoreEnsemble] = None
fraud_detector: Optional[DeliveryFraudDetector] = None
redis_client: Optional[redis.Redis] = None


# Pydantic models for API
class SellerMetricsAPI(BaseModel):
    """API model for seller metrics."""
    seller_id: str
    total_orders: int = Field(ge=0)
    completed_orders: int = Field(ge=0)
    cancelled_orders: int = Field(ge=0)
    returned_orders: int = Field(ge=0)
    avg_rating: float = Field(ge=0, le=5)
    total_reviews: int = Field(ge=0)
    days_on_platform: int = Field(ge=0)
    avg_delivery_time: float = Field(ge=0)
    refund_rate: float = Field(ge=0, le=1)
    complaint_rate: float = Field(ge=0, le=1)
    response_time_hours: float = Field(ge=0)
    category: str
    is_verified: bool
    has_warranty: bool
    return_policy_days: int = Field(ge=0)
    recent_order_velocity: int = Field(ge=0)
    
    @validator('category')
    def validate_category(cls, v):
        valid_categories = ['individual', 'small_business', 'enterprise', 'brand_authorized']
        if v.lower() not in valid_categories:
            raise ValueError(f'Category must be one of: {valid_categories}')
        return v.lower()


class ProductDataAPI(BaseModel):
    """API model for product data."""
    product_id: str
    title: str = Field(min_length=1, max_length=500)
    description: str = Field(min_length=1, max_length=2000)
    image_url: Optional[str] = None
    seller_metrics: SellerMetricsAPI
    price: float = Field(gt=0)
    category: str
    additional_features: Optional[Dict[str, Any]] = None


class DeliveryEventAPI(BaseModel):
    """API model for delivery events."""
    order_id: str
    event_type: str
    timestamp: datetime
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None
    delivery_partner_id: str
    customer_address_verified: bool
    otp_verified: bool
    photo_proof: bool
    signature_required: bool
    delivery_time_minutes: Optional[int] = None
    distance_from_hub_km: float = Field(ge=0)
    weather_condition: Optional[str] = None


class OrderDataAPI(BaseModel):
    """API model for order data."""
    order_id: str
    customer_id: str
    seller_id: str
    product_id: str
    order_amount: float = Field(gt=0)
    payment_method: str
    order_timestamp: datetime
    customer_phone_verified: bool
    customer_email_verified: bool
    shipping_address_matches_billing: bool
    is_first_time_customer: bool
    customer_orders_last_30_days: int = Field(ge=0)
    product_category: str
    discount_percentage: float = Field(ge=0, le=100)
    delivery_events: List[DeliveryEventAPI]
    expected_delivery_time_hours: int = Field(gt=0)
    delivery_charges: float = Field(ge=0)
    cod_order: bool


class TrustScoreResponse(BaseModel):
    """Response model for trust score."""
    product_id: str
    trust_score: float = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)
    risk_level: str
    explanation: Dict[str, float]
    component_scores: Dict[str, float]
    recommendations: List[str]
    processing_time_ms: float
    model_version: str


class FraudDetectionResponse(BaseModel):
    """Response model for fraud detection."""
    order_id: str
    fraud_score: float = Field(ge=0, le=1)
    risk_level: str
    fraud_types: List[str]
    anomaly_score: float
    feature_contributions: Dict[str, float]
    recommendations: List[str]
    confidence: float
    should_flag: bool
    processing_time_ms: float


class BatchTrustScoreRequest(BaseModel):
    """Request model for batch trust scoring."""
    products: List[ProductDataAPI] = Field(max_items=100)  # Limit batch size


class BatchFraudDetectionRequest(BaseModel):
    """Request model for batch fraud detection."""
    orders: List[OrderDataAPI] = Field(max_items=100)  # Limit batch size


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: datetime
    models_loaded: Dict[str, bool]
    redis_connected: bool
    version: str


# Startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - startup and shutdown."""
    # Startup
    logger.info("Starting Trust Score API service...")
    
    # Initialize models
    await initialize_models()
    
    # Initialize Redis
    await initialize_redis()
    
    logger.info("Trust Score API service started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Trust Score API service...")
    
    # Close Redis connection
    if redis_client:
        redis_client.close()
    
    logger.info("Trust Score API service shut down")


# Create FastAPI app
app = FastAPI(
    title="Bharat Trust Engine - Trust Score API",
    description="Real-time AI-powered trust intelligence system for Meesho",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


# Utility functions
async def initialize_models():
    """Initialize ML models."""
    global trust_ensemble, fraud_detector
    
    try:
        # Initialize trust ensemble with mock image extractor for API
        trust_ensemble = TrustScoreEnsemble(use_mock_image=True)
        logger.info("Trust ensemble initialized")
        
        # Initialize fraud detector
        fraud_detector = DeliveryFraudDetector()
        logger.info("Fraud detector initialized")
        
        # TODO: Load pre-trained models if available
        # trust_ensemble.load_model("models/trust_ensemble.pkl")
        # fraud_detector.load_model("models/fraud_detector.pkl")
        
    except Exception as e:
        logger.error(f"Error initializing models: {e}")
        raise


async def initialize_redis():
    """Initialize Redis connection."""
    global redis_client
    
    try:
        redis_client = redis.Redis(
            host=os.getenv('REDIS_HOST', 'localhost'),
            port=int(os.getenv('REDIS_PORT', 6379)),
            db=int(os.getenv('REDIS_DB', 0)),
            decode_responses=True
        )
        
        # Test connection
        await asyncio.to_thread(redis_client.ping)
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")
        redis_client = None


def convert_api_to_internal(product_api: ProductDataAPI) -> ProductData:
    """Convert API model to internal model."""
    seller_category_map = {
        'individual': SellerCategory.INDIVIDUAL,
        'small_business': SellerCategory.SMALL_BUSINESS,
        'enterprise': SellerCategory.ENTERPRISE,
        'brand_authorized': SellerCategory.BRAND_AUTHORIZED
    }
    
    seller_metrics = SellerMetrics(
        seller_id=product_api.seller_metrics.seller_id,
        total_orders=product_api.seller_metrics.total_orders,
        completed_orders=product_api.seller_metrics.completed_orders,
        cancelled_orders=product_api.seller_metrics.cancelled_orders,
        returned_orders=product_api.seller_metrics.returned_orders,
        avg_rating=product_api.seller_metrics.avg_rating,
        total_reviews=product_api.seller_metrics.total_reviews,
        days_on_platform=product_api.seller_metrics.days_on_platform,
        avg_delivery_time=product_api.seller_metrics.avg_delivery_time,
        refund_rate=product_api.seller_metrics.refund_rate,
        complaint_rate=product_api.seller_metrics.complaint_rate,
        response_time_hours=product_api.seller_metrics.response_time_hours,
        category=seller_category_map[product_api.seller_metrics.category],
        is_verified=product_api.seller_metrics.is_verified,
        has_warranty=product_api.seller_metrics.has_warranty,
        return_policy_days=product_api.seller_metrics.return_policy_days,
        recent_order_velocity=product_api.seller_metrics.recent_order_velocity
    )
    
    return ProductData(
        product_id=product_api.product_id,
        title=product_api.title,
        description=product_api.description,
        image_path=product_api.image_url,  # Using URL as path for mock extractor
        seller_metrics=seller_metrics,
        price=product_api.price,
        category=product_api.category,
        additional_features=product_api.additional_features
    )


def convert_order_api_to_internal(order_api: OrderDataAPI) -> OrderData:
    """Convert API order model to internal model."""
    delivery_events = [
        DeliveryEvent(
            order_id=event.order_id,
            event_type=event.event_type,
            timestamp=event.timestamp,
            location_lat=event.location_lat,
            location_lon=event.location_lon,
            delivery_partner_id=event.delivery_partner_id,
            customer_address_verified=event.customer_address_verified,
            otp_verified=event.otp_verified,
            photo_proof=event.photo_proof,
            signature_required=event.signature_required,
            delivery_time_minutes=event.delivery_time_minutes,
            distance_from_hub_km=event.distance_from_hub_km,
            weather_condition=event.weather_condition
        )
        for event in order_api.delivery_events
    ]
    
    return OrderData(
        order_id=order_api.order_id,
        customer_id=order_api.customer_id,
        seller_id=order_api.seller_id,
        product_id=order_api.product_id,
        order_amount=order_api.order_amount,
        payment_method=order_api.payment_method,
        order_timestamp=order_api.order_timestamp,
        customer_phone_verified=order_api.customer_phone_verified,
        customer_email_verified=order_api.customer_email_verified,
        shipping_address_matches_billing=order_api.shipping_address_matches_billing,
        is_first_time_customer=order_api.is_first_time_customer,
        customer_orders_last_30_days=order_api.customer_orders_last_30_days,
        product_category=order_api.product_category,
        discount_percentage=order_api.discount_percentage,
        delivery_events=delivery_events,
        expected_delivery_time_hours=order_api.expected_delivery_time_hours,
        delivery_charges=order_api.delivery_charges,
        cod_order=order_api.cod_order
    )


async def get_cached_result(cache_key: str) -> Optional[Dict]:
    """Get cached result from Redis."""
    if not redis_client:
        return None
    
    try:
        cached = await asyncio.to_thread(redis_client.get, cache_key)
        if cached:
            return json.loads(cached)
    except Exception as e:
        logger.warning(f"Error getting cached result: {e}")
    
    return None


async def cache_result(cache_key: str, result: Dict, expire_seconds: int = 3600):
    """Cache result in Redis."""
    if not redis_client:
        return
    
    try:
        await asyncio.to_thread(
            redis_client.setex, 
            cache_key, 
            expire_seconds, 
            json.dumps(result, default=str)
        )
    except Exception as e:
        logger.warning(f"Error caching result: {e}")


# API Endpoints

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        models_loaded={
            "trust_ensemble": trust_ensemble is not None,
            "fraud_detector": fraud_detector is not None
        },
        redis_connected=redis_client is not None,
        version="1.0.0"
    )


@app.post("/trust-score", response_model=TrustScoreResponse)
async def predict_trust_score(product: ProductDataAPI):
    """
    Predict trust score for a single product.
    
    This endpoint provides real-time trust scoring with <200ms target response time.
    """
    start_time = time.time()
    
    if not trust_ensemble:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Trust scoring model not available"
        )
    
    # Check cache first
    cache_key = f"trust_score:{product.product_id}:{hash(product.json())}"
    cached_result = await get_cached_result(cache_key)
    
    if cached_result:
        logger.info(f"Returning cached trust score for product {product.product_id}")
        cached_result["processing_time_ms"] = (time.time() - start_time) * 1000
        return TrustScoreResponse(**cached_result)
    
    try:
        # Convert API model to internal model
        product_data = convert_api_to_internal(product)
        
        # Generate mock training data for this request (in production, use pre-trained model)
        mock_products = [product_data]
        mock_labels = [1]  # Assume trustworthy for mock training
        
        # Fit model if not already fitted (for demo purposes)
        if not trust_ensemble.is_fitted:
            await asyncio.to_thread(trust_ensemble.fit, mock_products, mock_labels)
        
        # Predict trust score
        result = await asyncio.to_thread(trust_ensemble.predict_trust_score, product_data)
        
        processing_time = (time.time() - start_time) * 1000
        
        # Create response
        response = TrustScoreResponse(
            product_id=product.product_id,
            trust_score=result.trust_score,
            confidence=result.confidence,
            risk_level=result.risk_level,
            explanation=result.explanation,
            component_scores=result.component_scores,
            recommendations=result.recommendations,
            processing_time_ms=processing_time,
            model_version="1.0.0"
        )
        
        # Cache result
        await cache_result(cache_key, response.dict())
        
        logger.info(f"Trust score calculated for product {product.product_id} in {processing_time:.2f}ms")
        
        return response
        
    except Exception as e:
        logger.error(f"Error calculating trust score: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating trust score: {str(e)}"
        )


@app.post("/fraud-detection", response_model=FraudDetectionResponse)
async def detect_fraud(order: OrderDataAPI):
    """
    Detect fraud for a single order.
    
    This endpoint provides real-time fraud detection with comprehensive analysis.
    """
    start_time = time.time()
    
    if not fraud_detector:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Fraud detection model not available"
        )
    
    # Check cache first
    cache_key = f"fraud_detection:{order.order_id}:{hash(order.json())}"
    cached_result = await get_cached_result(cache_key)
    
    if cached_result:
        logger.info(f"Returning cached fraud detection for order {order.order_id}")
        cached_result["processing_time_ms"] = (time.time() - start_time) * 1000
        return FraudDetectionResponse(**cached_result)
    
    try:
        # Convert API model to internal model
        order_data = convert_order_api_to_internal(order)
        
        # Generate mock training data if needed
        mock_orders = [order_data]
        
        # Fit model if not already fitted (for demo purposes)
        if not fraud_detector.is_fitted:
            await asyncio.to_thread(fraud_detector.fit, mock_orders)
        
        # Detect fraud
        result = await asyncio.to_thread(fraud_detector.detect_fraud, order_data)
        
        processing_time = (time.time() - start_time) * 1000
        
        # Create response
        response = FraudDetectionResponse(
            order_id=order.order_id,
            fraud_score=result.fraud_score,
            risk_level=result.risk_level,
            fraud_types=[ft.value for ft in result.fraud_types],
            anomaly_score=result.anomaly_score,
            feature_contributions=result.feature_contributions,
            recommendations=result.recommendations,
            confidence=result.confidence,
            should_flag=result.should_flag,
            processing_time_ms=processing_time
        )
        
        # Cache result
        await cache_result(cache_key, response.dict(), expire_seconds=1800)  # 30 min cache
        
        logger.info(f"Fraud detection completed for order {order.order_id} in {processing_time:.2f}ms")
        
        return response
        
    except Exception as e:
        logger.error(f"Error in fraud detection: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in fraud detection: {str(e)}"
        )


@app.post("/batch/trust-score")
async def batch_trust_score(request: BatchTrustScoreRequest):
    """
    Batch trust scoring for multiple products.
    
    Limited to 100 products per request for performance.
    """
    start_time = time.time()
    
    if not trust_ensemble:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Trust scoring model not available"
        )
    
    try:
        results = []
        
        # Process each product
        for product_api in request.products:
            product_data = convert_api_to_internal(product_api)
            
            # Generate mock training data if needed
            if not trust_ensemble.is_fitted:
                mock_products = [product_data]
                mock_labels = [1]
                await asyncio.to_thread(trust_ensemble.fit, mock_products, mock_labels)
            
            # Get trust score
            result = await asyncio.to_thread(trust_ensemble.predict_trust_score, product_data)
            
            results.append({
                "product_id": product_api.product_id,
                "trust_score": result.trust_score,
                "confidence": result.confidence,
                "risk_level": result.risk_level,
                "component_scores": result.component_scores
            })
        
        processing_time = (time.time() - start_time) * 1000
        
        logger.info(f"Batch trust scoring completed for {len(request.products)} products in {processing_time:.2f}ms")
        
        return {
            "results": results,
            "total_products": len(request.products),
            "processing_time_ms": processing_time,
            "model_version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Error in batch trust scoring: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in batch trust scoring: {str(e)}"
        )


@app.post("/batch/fraud-detection")
async def batch_fraud_detection(request: BatchFraudDetectionRequest):
    """
    Batch fraud detection for multiple orders.
    
    Limited to 100 orders per request for performance.
    """
    start_time = time.time()
    
    if not fraud_detector:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Fraud detection model not available"
        )
    
    try:
        results = []
        
        # Convert API models to internal models
        orders_data = [convert_order_api_to_internal(order_api) for order_api in request.orders]
        
        # Fit model if needed
        if not fraud_detector.is_fitted:
            await asyncio.to_thread(fraud_detector.fit, orders_data)
        
        # Batch fraud detection
        detection_results = await asyncio.to_thread(fraud_detector.batch_detect_fraud, orders_data)
        
        # Convert results
        for result in detection_results:
            results.append({
                "order_id": result.order_id,
                "fraud_score": result.fraud_score,
                "risk_level": result.risk_level,
                "should_flag": result.should_flag,
                "fraud_types": [ft.value for ft in result.fraud_types],
                "confidence": result.confidence
            })
        
        processing_time = (time.time() - start_time) * 1000
        
        logger.info(f"Batch fraud detection completed for {len(request.orders)} orders in {processing_time:.2f}ms")
        
        return {
            "results": results,
            "total_orders": len(request.orders),
            "processing_time_ms": processing_time,
            "flagged_orders": sum(1 for r in results if r["should_flag"])
        }
        
    except Exception as e:
        logger.error(f"Error in batch fraud detection: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in batch fraud detection: {str(e)}"
        )


@app.get("/metrics")
async def get_metrics():
    """Get API metrics and statistics."""
    # TODO: Implement proper metrics collection
    return {
        "total_requests": "N/A",
        "average_response_time": "N/A",
        "error_rate": "N/A",
        "cache_hit_rate": "N/A",
        "models_status": {
            "trust_ensemble": "loaded" if trust_ensemble else "not_loaded",
            "fraud_detector": "loaded" if fraud_detector else "not_loaded"
        }
    }


# Error handlers
@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid input", "detail": str(exc)}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": "Please try again later"}
    )


if __name__ == "__main__":
    # Run the API server
    uvicorn.run(
        "trust_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )