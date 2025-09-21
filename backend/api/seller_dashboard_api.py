"""
Seller Dashboard API
===================

FastAPI endpoints for seller analytics, insights, and performance metrics.
Provides comprehensive data for seller dashboard frontend.
"""

from fastapi import FastAPI, HTTPException, Depends, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, or_
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging

from database.models import (
    Seller, Product, Customer, Order, OrderItem, Review, 
    TrustScore, FraudDetection, SellerAnalytics,
    DeliveryEvent, get_db
)
from api.schemas import (
    SellerDashboardResponse, SellerPerformanceMetrics,
    TrustScoreInsights, FraudAlertSummary, ProductPerformance,
    RevenueAnalytics, CustomerInsights
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Bharat Trust Engine - Seller Dashboard API",
    description="Analytics and insights API for sellers on the Meesho platform",
    version="1.0.0"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Bharat Trust Engine - Seller Dashboard API",
        "version": "1.0.0",
        "description": "Analytics and insights for sellers",
        "endpoints": {
            "seller_dashboard": "/sellers/{seller_id}/dashboard",
            "performance_metrics": "/sellers/{seller_id}/performance",
            "trust_insights": "/sellers/{seller_id}/trust-insights",
            "fraud_alerts": "/sellers/{seller_id}/fraud-alerts",
            "product_analytics": "/sellers/{seller_id}/products/analytics",
            "revenue_analytics": "/sellers/{seller_id}/revenue",
            "customer_insights": "/sellers/{seller_id}/customers"
        }
    }


@app.get("/sellers/{seller_id}/dashboard", response_model=SellerDashboardResponse)
async def get_seller_dashboard(
    seller_id: str = Path(..., description="Unique seller identifier"),
    db: Session = Depends(get_db)
):
    """Get comprehensive seller dashboard data."""
    try:
        # Verify seller exists
        seller = db.query(Seller).filter(Seller.seller_id == seller_id).first()
        if not seller:
            raise HTTPException(status_code=404, detail="Seller not found")
        
        # Get current analytics
        analytics = db.query(SellerAnalytics).filter(
            SellerAnalytics.seller_id == seller_id
        ).first()
        
        if not analytics:
            # Generate basic analytics if not available
            analytics = await _generate_basic_analytics(seller_id, db)
        
        # Get recent performance data
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        recent_orders = db.query(Order).filter(
            and_(
                Order.seller_id == seller_id,
                Order.created_at >= thirty_days_ago
            )
        ).count()
        
        recent_revenue = db.query(func.sum(Order.total_amount)).filter(
            and_(
                Order.seller_id == seller_id,
                Order.created_at >= thirty_days_ago,
                Order.status == "delivered"
            )
        ).scalar() or 0
        
        # Get trust score summary
        avg_trust_score = db.query(func.avg(TrustScore.overall_score)).filter(
            TrustScore.seller_id == seller_id
        ).scalar() or 0
        
        # Get active fraud alerts
        active_fraud_alerts = db.query(FraudDetection).filter(
            and_(
                FraudDetection.seller_id == seller_id,
                FraudDetection.status == "active"
            )
        ).count()
        
        # Build dashboard response
        dashboard_data = SellerDashboardResponse(
            seller_id=seller_id,
            seller_name=seller.business_name,
            performance_grade=analytics.performance_grade,
            trust_score=round(avg_trust_score, 2),
            total_products=analytics.total_products,
            total_orders=analytics.total_orders,
            total_revenue=analytics.total_revenue,
            recent_orders_30d=recent_orders,
            recent_revenue_30d=round(recent_revenue, 2),
            delivery_success_rate=analytics.delivery_success_rate,
            avg_rating=analytics.avg_rating,
            active_fraud_alerts=active_fraud_alerts,
            last_updated=analytics.updated_at
        )
        
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Error getting seller dashboard for {seller_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/sellers/{seller_id}/performance", response_model=SellerPerformanceMetrics)
async def get_performance_metrics(
    seller_id: str = Path(..., description="Unique seller identifier"),
    days: int = Query(30, description="Number of days for metrics calculation"),
    db: Session = Depends(get_db)
):
    """Get detailed seller performance metrics."""
    try:
        # Verify seller exists
        seller = db.query(Seller).filter(Seller.seller_id == seller_id).first()
        if not seller:
            raise HTTPException(status_code=404, detail="Seller not found")
        
        date_threshold = datetime.now() - timedelta(days=days)
        
        # Calculate performance metrics
        total_orders = db.query(Order).filter(
            and_(
                Order.seller_id == seller_id,
                Order.created_at >= date_threshold
            )
        ).count()
        
        delivered_orders = db.query(Order).filter(
            and_(
                Order.seller_id == seller_id,
                Order.created_at >= date_threshold,
                Order.status == "delivered"
            )
        ).count()
        
        cancelled_orders = db.query(Order).filter(
            and_(
                Order.seller_id == seller_id,
                Order.created_at >= date_threshold,
                Order.status == "cancelled"
            )
        ).count()
        
        returned_orders = db.query(Order).filter(
            and_(
                Order.seller_id == seller_id,
                Order.created_at >= date_threshold,
                Order.status == "returned"
            )
        ).count()
        
        # Calculate rates
        delivery_rate = (delivered_orders / total_orders * 100) if total_orders > 0 else 0
        cancellation_rate = (cancelled_orders / total_orders * 100) if total_orders > 0 else 0
        return_rate = (returned_orders / total_orders * 100) if total_orders > 0 else 0
        
        # Average delivery time
        avg_delivery_time = db.query(
            func.avg(
                func.extract('epoch', Order.delivered_at - Order.created_at) / 86400
            )
        ).filter(
            and_(
                Order.seller_id == seller_id,
                Order.status == "delivered",
                Order.created_at >= date_threshold,
                Order.delivered_at.isnot(None)
            )
        ).scalar() or 0
        
        # Customer satisfaction metrics
        avg_rating = db.query(func.avg(Review.rating)).filter(
            and_(
                Review.seller_id == seller_id,
                Review.created_at >= date_threshold
            )
        ).scalar() or 0
        
        total_reviews = db.query(Review).filter(
            and_(
                Review.seller_id == seller_id,
                Review.created_at >= date_threshold
            )
        ).count()
        
        # Revenue metrics
        total_revenue = db.query(func.sum(Order.total_amount)).filter(
            and_(
                Order.seller_id == seller_id,
                Order.status == "delivered",
                Order.created_at >= date_threshold
            )
        ).scalar() or 0
        
        avg_order_value = db.query(func.avg(Order.total_amount)).filter(
            and_(
                Order.seller_id == seller_id,
                Order.status == "delivered",
                Order.created_at >= date_threshold
            )
        ).scalar() or 0
        
        performance_metrics = SellerPerformanceMetrics(
            seller_id=seller_id,
            period_days=days,
            total_orders=total_orders,
            delivered_orders=delivered_orders,
            cancelled_orders=cancelled_orders,
            returned_orders=returned_orders,
            delivery_rate=round(delivery_rate, 2),
            cancellation_rate=round(cancellation_rate, 2),
            return_rate=round(return_rate, 2),
            avg_delivery_time_days=round(avg_delivery_time, 1),
            total_revenue=round(total_revenue, 2),
            avg_order_value=round(avg_order_value, 2),
            avg_rating=round(avg_rating, 2),
            total_reviews=total_reviews,
            calculated_at=datetime.now()
        )
        
        return performance_metrics
        
    except Exception as e:
        logger.error(f"Error getting performance metrics for {seller_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/sellers/{seller_id}/trust-insights", response_model=TrustScoreInsights)
async def get_trust_insights(
    seller_id: str = Path(..., description="Unique seller identifier"),
    db: Session = Depends(get_db)
):
    """Get detailed trust score insights and recommendations."""
    try:
        # Verify seller exists
        seller = db.query(Seller).filter(Seller.seller_id == seller_id).first()
        if not seller:
            raise HTTPException(status_code=404, detail="Seller not found")
        
        # Get trust scores for seller's products
        trust_scores = db.query(TrustScore).filter(
            TrustScore.seller_id == seller_id
        ).all()
        
        if not trust_scores:
            raise HTTPException(status_code=404, detail="No trust scores found for seller")
        
        # Calculate average scores
        avg_overall_score = sum(ts.overall_score for ts in trust_scores) / len(trust_scores)
        avg_text_quality = sum(ts.text_quality_score for ts in trust_scores) / len(trust_scores)
        avg_image_quality = sum(ts.image_quality_score for ts in trust_scores) / len(trust_scores)
        avg_seller_reliability = sum(ts.seller_reliability_score for ts in trust_scores) / len(trust_scores)
        avg_delivery_performance = sum(ts.delivery_performance_score for ts in trust_scores) / len(trust_scores)
        avg_customer_satisfaction = sum(ts.customer_satisfaction_score for ts in trust_scores) / len(trust_scores)
        avg_fraud_risk = sum(ts.fraud_risk_score for ts in trust_scores) / len(trust_scores)
        
        # Score distribution
        high_trust_products = len([ts for ts in trust_scores if ts.overall_score >= 80])
        medium_trust_products = len([ts for ts in trust_scores if 60 <= ts.overall_score < 80])
        low_trust_products = len([ts for ts in trust_scores if ts.overall_score < 60])
        
        # Generate improvement recommendations
        recommendations = []
        
        if avg_text_quality < 70:
            recommendations.append({
                "category": "product_content",
                "priority": "high",
                "title": "Improve Product Descriptions",
                "description": "Enhance product titles and descriptions with detailed, accurate information",
                "impact": "Better search visibility and customer trust"
            })
        
        if avg_image_quality < 70:
            recommendations.append({
                "category": "product_images",
                "priority": "high",
                "title": "Upload High-Quality Images",
                "description": "Add clear, high-resolution product images from multiple angles",
                "impact": "Increased customer confidence and reduced returns"
            })
        
        if avg_delivery_performance < 80:
            recommendations.append({
                "category": "logistics",
                "priority": "medium",
                "title": "Improve Delivery Performance",
                "description": "Focus on timely order processing and reliable delivery",
                "impact": "Higher customer satisfaction and trust scores"
            })
        
        if avg_fraud_risk > 50:
            recommendations.append({
                "category": "security",
                "priority": "high",
                "title": "Address Security Concerns",
                "description": "Review and improve business verification and order processing",
                "impact": "Reduced fraud risk and increased platform trust"
            })
        
        trust_insights = TrustScoreInsights(
            seller_id=seller_id,
            overall_trust_score=round(avg_overall_score, 2),
            text_quality_score=round(avg_text_quality, 2),
            image_quality_score=round(avg_image_quality, 2),
            seller_reliability_score=round(avg_seller_reliability, 2),
            delivery_performance_score=round(avg_delivery_performance, 2),
            customer_satisfaction_score=round(avg_customer_satisfaction, 2),
            fraud_risk_score=round(avg_fraud_risk, 2),
            total_products_analyzed=len(trust_scores),
            high_trust_products=high_trust_products,
            medium_trust_products=medium_trust_products,
            low_trust_products=low_trust_products,
            recommendations=recommendations,
            last_updated=max(ts.updated_at for ts in trust_scores)
        )
        
        return trust_insights
        
    except Exception as e:
        logger.error(f"Error getting trust insights for {seller_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/sellers/{seller_id}/fraud-alerts", response_model=FraudAlertSummary)
async def get_fraud_alerts(
    seller_id: str = Path(..., description="Unique seller identifier"),
    status: Optional[str] = Query(None, description="Filter by alert status"),
    days: int = Query(30, description="Number of days to look back"),
    db: Session = Depends(get_db)
):
    """Get fraud alerts and security insights for seller."""
    try:
        # Verify seller exists
        seller = db.query(Seller).filter(Seller.seller_id == seller_id).first()
        if not seller:
            raise HTTPException(status_code=404, detail="Seller not found")
        
        date_threshold = datetime.now() - timedelta(days=days)
        
        # Build query filters
        filters = [
            FraudDetection.seller_id == seller_id,
            FraudDetection.created_at >= date_threshold
        ]
        
        if status:
            filters.append(FraudDetection.status == status)
        
        # Get fraud detections
        fraud_detections = db.query(FraudDetection).filter(
            and_(*filters)
        ).order_by(desc(FraudDetection.created_at)).all()
        
        # Calculate summary statistics
        total_alerts = len(fraud_detections)
        active_alerts = len([fd for fd in fraud_detections if fd.status == "active"])
        high_priority_alerts = len([fd for fd in fraud_detections if fd.priority == "high"])
        
        # Calculate financial impact
        total_financial_impact = sum(fd.financial_impact for fd in fraud_detections)
        
        # Fraud type distribution
        fraud_types = {}
        for fd in fraud_detections:
            fraud_types[fd.fraud_type] = fraud_types.get(fd.fraud_type, 0) + 1
        
        # Recent alerts (top 10)
        recent_alerts = []
        for fd in fraud_detections[:10]:
            recent_alerts.append({
                "alert_id": fd.detection_id,
                "order_id": fd.order_id,
                "fraud_type": fd.fraud_type,
                "fraud_score": fd.fraud_score,
                "priority": fd.priority,
                "status": fd.status,
                "financial_impact": fd.financial_impact,
                "created_at": fd.created_at
            })
        
        # Security recommendations
        security_recommendations = []
        
        if high_priority_alerts > 0:
            security_recommendations.append({
                "priority": "urgent",
                "title": "Address High-Priority Alerts",
                "description": f"You have {high_priority_alerts} high-priority fraud alerts requiring immediate attention",
                "action": "Review and investigate flagged orders"
            })
        
        if fraud_types.get("ghost_delivery", 0) > 0:
            security_recommendations.append({
                "priority": "high",
                "title": "Improve Delivery Verification",
                "description": "Multiple ghost delivery incidents detected",
                "action": "Implement stricter delivery verification processes"
            })
        
        if fraud_types.get("fake_customer", 0) > 0:
            security_recommendations.append({
                "priority": "medium",
                "title": "Enhanced Customer Verification",
                "description": "Suspicious customer activity patterns detected",
                "action": "Require additional verification for high-value orders"
            })
        
        fraud_alert_summary = FraudAlertSummary(
            seller_id=seller_id,
            period_days=days,
            total_alerts=total_alerts,
            active_alerts=active_alerts,
            high_priority_alerts=high_priority_alerts,
            total_financial_impact=round(total_financial_impact, 2),
            fraud_type_distribution=fraud_types,
            recent_alerts=recent_alerts,
            security_recommendations=security_recommendations,
            generated_at=datetime.now()
        )
        
        return fraud_alert_summary
        
    except Exception as e:
        logger.error(f"Error getting fraud alerts for {seller_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/sellers/{seller_id}/products/analytics", response_model=List[ProductPerformance])
async def get_product_analytics(
    seller_id: str = Path(..., description="Unique seller identifier"),
    limit: int = Query(20, description="Number of products to return"),
    sort_by: str = Query("trust_score", description="Sort by: trust_score, revenue, orders"),
    db: Session = Depends(get_db)
):
    """Get performance analytics for seller's products."""
    try:
        # Verify seller exists
        seller = db.query(Seller).filter(Seller.seller_id == seller_id).first()
        if not seller:
            raise HTTPException(status_code=404, detail="Seller not found")
        
        # Get products with their analytics
        products = db.query(Product).filter(Product.seller_id == seller_id).all()
        
        product_analytics = []
        
        for product in products:
            # Get trust score
            trust_score = db.query(TrustScore).filter(
                TrustScore.entity_id == product.product_id
            ).first()
            
            # Get order statistics
            product_orders = db.query(Order).join(OrderItem).filter(
                OrderItem.product_id == product.product_id
            ).all()
            
            total_orders = len(product_orders)
            total_revenue = sum(order.total_amount for order in product_orders if order.status == "delivered")
            
            # Get reviews
            reviews = db.query(Review).filter(Review.product_id == product.product_id).all()
            avg_rating = sum(review.rating for review in reviews) / len(reviews) if reviews else 0
            
            product_performance = ProductPerformance(
                product_id=product.product_id,
                product_title=product.title,
                trust_score=trust_score.overall_score if trust_score else 0,
                total_orders=total_orders,
                total_revenue=round(total_revenue, 2),
                avg_rating=round(avg_rating, 2),
                total_reviews=len(reviews),
                price=product.price,
                created_at=product.created_at
            )
            
            product_analytics.append(product_performance)
        
        # Sort products
        if sort_by == "trust_score":
            product_analytics.sort(key=lambda x: x.trust_score, reverse=True)
        elif sort_by == "revenue":
            product_analytics.sort(key=lambda x: x.total_revenue, reverse=True)
        elif sort_by == "orders":
            product_analytics.sort(key=lambda x: x.total_orders, reverse=True)
        
        return product_analytics[:limit]
        
    except Exception as e:
        logger.error(f"Error getting product analytics for {seller_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


async def _generate_basic_analytics(seller_id: str, db: Session) -> SellerAnalytics:
    """Generate basic analytics for a seller if not available."""
    # Get basic counts
    total_products = db.query(Product).filter(Product.seller_id == seller_id).count()
    total_orders = db.query(Order).filter(Order.seller_id == seller_id).count()
    
    # Calculate basic metrics
    total_revenue = db.query(func.sum(Order.total_amount)).filter(
        and_(Order.seller_id == seller_id, Order.status == "delivered")
    ).scalar() or 0
    
    delivered_orders = db.query(Order).filter(
        and_(Order.seller_id == seller_id, Order.status == "delivered")
    ).count()
    
    delivery_success_rate = (delivered_orders / total_orders) if total_orders > 0 else 0
    
    avg_rating = db.query(func.avg(Review.rating)).filter(
        Review.seller_id == seller_id
    ).scalar() or 0
    
    avg_trust_score = db.query(func.avg(TrustScore.overall_score)).filter(
        TrustScore.seller_id == seller_id
    ).scalar() or 0
    
    # Create analytics record
    analytics = SellerAnalytics(
        analytics_id=f"analytics_{seller_id}",
        seller_id=seller_id,
        total_products=total_products,
        total_orders=total_orders,
        total_revenue=total_revenue,
        avg_order_value=total_revenue / delivered_orders if delivered_orders > 0 else 0,
        delivery_success_rate=delivery_success_rate,
        total_reviews=db.query(Review).filter(Review.seller_id == seller_id).count(),
        avg_rating=avg_rating,
        avg_trust_score=avg_trust_score,
        revenue_trend="stable",
        performance_grade="B",
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    # Save to database
    db.add(analytics)
    db.commit()
    
    return analytics


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)