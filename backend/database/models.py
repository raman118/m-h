"""
Database Models and Schema
===========================

SQLAlchemy models for PostgreSQL database schema with proper indexing
for products, sellers, transactions, and trust metrics.
"""

from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, JSON, 
    ForeignKey, Index, UniqueConstraint, CheckConstraint
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, Dict, Any
import enum

Base = declarative_base()


class SellerCategoryEnum(enum.Enum):
    """Seller category enumeration."""
    INDIVIDUAL = "individual"
    SMALL_BUSINESS = "small_business" 
    ENTERPRISE = "enterprise"
    BRAND_AUTHORIZED = "brand_authorized"


class PaymentMethodEnum(enum.Enum):
    """Payment method enumeration."""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    UPI = "upi"
    WALLET = "wallet"
    COD = "cod"
    BANK_TRANSFER = "bank_transfer"


class OrderStatusEnum(enum.Enum):
    """Order status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"
    REFUNDED = "refunded"


class FraudTypeEnum(enum.Enum):
    """Fraud type enumeration."""
    DELIVERY_FRAUD = "delivery_fraud"
    PAYMENT_FRAUD = "payment_fraud"
    ORDER_MANIPULATION = "order_manipulation"
    FAKE_ORDERS = "fake_orders"
    REFUND_ABUSE = "refund_abuse"


# Core Tables

class Seller(Base):
    """Seller information and metrics table."""
    __tablename__ = 'sellers'
    
    # Primary key
    seller_id = Column(String(50), primary_key=True)
    
    # Basic information
    name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(20))
    business_name = Column(String(300))
    category = Column(String(50), nullable=False)  # SellerCategoryEnum
    
    # Address information
    address_line1 = Column(String(500))
    address_line2 = Column(String(500))
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100), default="India")
    postal_code = Column(String(20))
    
    # Verification and trust
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_date = Column(DateTime)
    has_gst_number = Column(Boolean, default=False)
    gst_number = Column(String(20))
    
    # Business details
    has_warranty = Column(Boolean, default=False, nullable=False)
    return_policy_days = Column(Integer, default=7, nullable=False)
    response_time_hours = Column(Float, default=24.0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    products = relationship("Product", back_populates="seller")
    orders = relationship("Order", back_populates="seller")
    seller_metrics = relationship("SellerMetrics", back_populates="seller", uselist=False)
    analytics = relationship("SellerAnalytics", back_populates="seller", uselist=False)
    
    # Indexes
    __table_args__ = (
        Index('idx_seller_category', 'category'),
        Index('idx_seller_verified', 'is_verified'),
        Index('idx_seller_city', 'city'),
        Index('idx_seller_created', 'created_at'),
    )


class Customer(Base):
    """Customer information table."""
    __tablename__ = 'customers'
    
    # Primary key
    customer_id = Column(String(50), primary_key=True)
    
    # Basic information
    name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(20))
    
    # Verification
    phone_verified = Column(Boolean, default=False, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)
    
    # Address information
    address_line1 = Column(String(500))
    address_line2 = Column(String(500))
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100), default="India")
    postal_code = Column(String(20))
    
    # Customer metrics
    total_orders = Column(Integer, default=0, nullable=False)
    total_spent = Column(Float, default=0.0, nullable=False)
    avg_rating_given = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    last_login = Column(DateTime)
    
    # Relationships
    orders = relationship("Order", back_populates="customer")
    reviews = relationship("Review", back_populates="customer")
    
    # Indexes
    __table_args__ = (
        Index('idx_customer_email', 'email'),
        Index('idx_customer_phone', 'phone'),
        Index('idx_customer_verified', 'phone_verified', 'email_verified'),
        Index('idx_customer_city', 'city'),
    )


class Product(Base):
    """Product catalog table."""
    __tablename__ = 'products'
    
    # Primary key
    product_id = Column(String(50), primary_key=True)
    
    # Basic information
    title = Column(String(500), nullable=False)
    description = Column(Text)
    short_description = Column(String(1000))
    
    # Categorization
    category = Column(String(100), nullable=False)
    subcategory = Column(String(100))
    brand = Column(String(200))
    
    # Pricing
    price = Column(Float, nullable=False)
    original_price = Column(Float)
    discount_percentage = Column(Float, default=0.0)
    
    # Inventory
    stock_quantity = Column(Integer, default=0, nullable=False)
    min_order_quantity = Column(Integer, default=1)
    max_order_quantity = Column(Integer)
    
    # Product attributes
    weight_grams = Column(Float)
    dimensions_json = Column(JSON)  # {length, width, height}
    color = Column(String(100))
    size = Column(String(100))
    material = Column(String(200))
    
    # Images and media
    primary_image_url = Column(String(1000))
    additional_images_json = Column(JSON)  # Array of image URLs
    video_url = Column(String(1000))
    
    # SEO and search
    tags_json = Column(JSON)  # Array of tags
    search_keywords = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_featured = Column(Boolean, default=False)
    
    # Foreign keys
    seller_id = Column(String(50), ForeignKey('sellers.seller_id'), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    seller = relationship("Seller", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")
    reviews = relationship("Review", back_populates="product")
    trust_scores = relationship("TrustScore", back_populates="product")
    
    # Indexes
    __table_args__ = (
        Index('idx_product_seller', 'seller_id'),
        Index('idx_product_category', 'category'),
        Index('idx_product_brand', 'brand'),
        Index('idx_product_price', 'price'),
        Index('idx_product_active', 'is_active'),
        Index('idx_product_featured', 'is_featured'),
        Index('idx_product_created', 'created_at'),
        # Full-text search index for title and description
        Index('idx_product_search', 'title', postgresql_using='gin'),
    )


class Order(Base):
    """Order information table."""
    __tablename__ = 'orders'
    
    # Primary key
    order_id = Column(String(50), primary_key=True)
    
    # Foreign keys
    customer_id = Column(String(50), ForeignKey('customers.customer_id'), nullable=False)
    seller_id = Column(String(50), ForeignKey('sellers.seller_id'), nullable=False)
    
    # Order details
    order_number = Column(String(100), unique=True, nullable=False)
    status = Column(String(50), nullable=False)  # OrderStatusEnum
    
    # Amounts
    subtotal = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0.0)
    delivery_charges = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    total_amount = Column(Float, nullable=False)
    
    # Payment
    payment_method = Column(String(50), nullable=False)  # PaymentMethodEnum
    payment_status = Column(String(50), default="pending")
    payment_transaction_id = Column(String(200))
    is_cod = Column(Boolean, default=False, nullable=False)
    
    # Delivery
    delivery_address_json = Column(JSON, nullable=False)
    billing_address_json = Column(JSON)
    expected_delivery_date = Column(DateTime)
    actual_delivery_date = Column(DateTime)
    
    # Customer behavior
    is_first_time_customer = Column(Boolean, default=False, nullable=False)
    shipping_address_matches_billing = Column(Boolean, default=True)
    
    # Special flags
    is_gift = Column(Boolean, default=False)
    special_instructions = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    confirmed_at = Column(DateTime)
    shipped_at = Column(DateTime)
    delivered_at = Column(DateTime)
    
    # Relationships
    customer = relationship("Customer", back_populates="orders")
    seller = relationship("Seller", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order")
    delivery_events = relationship("DeliveryEvent", back_populates="order")
    fraud_detections = relationship("FraudDetection", back_populates="order")
    
    # Indexes
    __table_args__ = (
        Index('idx_order_customer', 'customer_id'),
        Index('idx_order_seller', 'seller_id'),
        Index('idx_order_status', 'status'),
        Index('idx_order_payment_method', 'payment_method'),
        Index('idx_order_date', 'created_at'),
        Index('idx_order_delivery_date', 'expected_delivery_date'),
        Index('idx_order_total', 'total_amount'),
        CheckConstraint('total_amount >= 0', name='check_positive_total'),
    )


class OrderItem(Base):
    """Order items table (products in each order)."""
    __tablename__ = 'order_items'
    
    # Primary key
    item_id = Column(String(50), primary_key=True)
    
    # Foreign keys
    order_id = Column(String(50), ForeignKey('orders.order_id'), nullable=False)
    product_id = Column(String(50), ForeignKey('products.product_id'), nullable=False)
    
    # Item details
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    
    # Product snapshot (at time of order)
    product_title = Column(String(500))
    product_description = Column(Text)
    product_image_url = Column(String(1000))
    
    # Item status
    status = Column(String(50), default="pending")
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")
    
    # Indexes
    __table_args__ = (
        Index('idx_order_item_order', 'order_id'),
        Index('idx_order_item_product', 'product_id'),
        CheckConstraint('quantity > 0', name='check_positive_quantity'),
        CheckConstraint('unit_price >= 0', name='check_positive_unit_price'),
    )


# Trust and Analytics Tables

class SellerMetrics(Base):
    """Seller performance metrics table."""
    __tablename__ = 'seller_metrics'
    
    # Primary key
    seller_id = Column(String(50), ForeignKey('sellers.seller_id'), primary_key=True)
    
    # Order metrics
    total_orders = Column(Integer, default=0, nullable=False)
    completed_orders = Column(Integer, default=0, nullable=False)
    cancelled_orders = Column(Integer, default=0, nullable=False)
    returned_orders = Column(Integer, default=0, nullable=False)
    
    # Rating metrics
    total_reviews = Column(Integer, default=0, nullable=False)
    avg_rating = Column(Float)
    rating_1_count = Column(Integer, default=0)
    rating_2_count = Column(Integer, default=0)
    rating_3_count = Column(Integer, default=0)
    rating_4_count = Column(Integer, default=0)
    rating_5_count = Column(Integer, default=0)
    
    # Performance metrics
    avg_delivery_time_hours = Column(Float)
    on_time_delivery_rate = Column(Float)
    refund_rate = Column(Float, default=0.0)
    complaint_rate = Column(Float, default=0.0)
    
    # Recent activity (last 30 days)
    recent_orders = Column(Integer, default=0)
    recent_reviews = Column(Integer, default=0)
    recent_complaints = Column(Integer, default=0)
    
    # Revenue metrics
    total_revenue = Column(Float, default=0.0)
    avg_order_value = Column(Float)
    
    # Timestamps
    calculated_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Relationships
    seller = relationship("Seller", back_populates="seller_metrics")
    
    # Indexes
    __table_args__ = (
        Index('idx_seller_metrics_rating', 'avg_rating'),
        Index('idx_seller_metrics_orders', 'total_orders'),
        Index('idx_seller_metrics_calculated', 'calculated_at'),
    )


class TrustScore(Base):
    """Trust scores for products."""
    __tablename__ = 'trust_scores'
    
    # Primary key
    score_id = Column(String(50), primary_key=True)
    
    # Foreign keys
    product_id = Column(String(50), ForeignKey('products.product_id'), nullable=False)
    
    # Trust scores
    overall_trust_score = Column(Float, nullable=False)  # 0-100
    confidence = Column(Float, nullable=False)  # 0-1
    risk_level = Column(String(20), nullable=False)  # low, medium, high
    
    # Component scores
    text_score = Column(Float)
    image_score = Column(Float)
    seller_score = Column(Float)
    
    # Feature contributions (JSON)
    explanation_json = Column(JSON)
    
    # Model information
    model_version = Column(String(50), nullable=False)
    
    # Timestamps
    calculated_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Relationships
    product = relationship("Product", back_populates="trust_scores")
    
    # Indexes
    __table_args__ = (
        Index('idx_trust_score_product', 'product_id'),
        Index('idx_trust_score_overall', 'overall_trust_score'),
        Index('idx_trust_score_risk', 'risk_level'),
        Index('idx_trust_score_calculated', 'calculated_at'),
    )


class FraudDetection(Base):
    """Fraud detection results for orders."""
    __tablename__ = 'fraud_detections'
    
    # Primary key
    detection_id = Column(String(50), primary_key=True)
    
    # Foreign keys
    order_id = Column(String(50), ForeignKey('orders.order_id'), nullable=False)
    
    # Fraud scores
    fraud_score = Column(Float, nullable=False)  # 0-1
    anomaly_score = Column(Float)
    risk_level = Column(String(20), nullable=False)  # low, medium, high, critical
    
    # Fraud types (JSON array)
    fraud_types_json = Column(JSON)
    
    # Analysis details
    feature_contributions_json = Column(JSON)
    confidence = Column(Float)
    should_flag = Column(Boolean, default=False, nullable=False)
    
    # Actions taken
    action_taken = Column(String(100))  # flagged, approved, manual_review
    reviewed_by = Column(String(100))
    review_notes = Column(Text)
    
    # Timestamps
    detected_at = Column(DateTime, default=func.now(), nullable=False)
    reviewed_at = Column(DateTime)
    
    # Relationships
    order = relationship("Order", back_populates="fraud_detections")
    
    # Indexes
    __table_args__ = (
        Index('idx_fraud_detection_order', 'order_id'),
        Index('idx_fraud_detection_score', 'fraud_score'),
        Index('idx_fraud_detection_risk', 'risk_level'),
        Index('idx_fraud_detection_flagged', 'should_flag'),
        Index('idx_fraud_detection_detected', 'detected_at'),
    )


class DeliveryEvent(Base):
    """Delivery tracking events."""
    __tablename__ = 'delivery_events'
    
    # Primary key
    event_id = Column(String(50), primary_key=True)
    
    # Foreign keys
    order_id = Column(String(50), ForeignKey('orders.order_id'), nullable=False)
    
    # Event details
    event_type = Column(String(50), nullable=False)  # picked_up, in_transit, delivered, etc.
    event_description = Column(String(500))
    
    # Location
    location_lat = Column(Float)
    location_lon = Column(Float)
    location_address = Column(String(1000))
    
    # Delivery partner
    delivery_partner_id = Column(String(50))
    delivery_partner_name = Column(String(200))
    
    # Verification
    customer_address_verified = Column(Boolean, default=False)
    otp_verified = Column(Boolean, default=False)
    photo_proof = Column(Boolean, default=False)
    signature_required = Column(Boolean, default=False)
    signature_url = Column(String(1000))
    
    # Timing
    delivery_time_minutes = Column(Integer)
    distance_from_hub_km = Column(Float)
    
    # Environment
    weather_condition = Column(String(100))
    traffic_condition = Column(String(100))
    
    # Timestamps
    event_timestamp = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="delivery_events")
    
    # Indexes
    __table_args__ = (
        Index('idx_delivery_event_order', 'order_id'),
        Index('idx_delivery_event_type', 'event_type'),
        Index('idx_delivery_event_partner', 'delivery_partner_id'),
        Index('idx_delivery_event_timestamp', 'event_timestamp'),
        Index('idx_delivery_event_verified', 'otp_verified', 'photo_proof'),
    )


class Review(Base):
    """Product reviews and ratings."""
    __tablename__ = 'reviews'
    
    # Primary key
    review_id = Column(String(50), primary_key=True)
    
    # Foreign keys
    product_id = Column(String(50), ForeignKey('products.product_id'), nullable=False)
    customer_id = Column(String(50), ForeignKey('customers.customer_id'), nullable=False)
    order_id = Column(String(50), ForeignKey('orders.order_id'))
    
    # Review content
    rating = Column(Integer, nullable=False)  # 1-5 stars
    title = Column(String(200))
    comment = Column(Text)
    
    # Review attributes
    is_verified_purchase = Column(Boolean, default=False, nullable=False)
    is_helpful_votes = Column(Integer, default=0)
    is_reported = Column(Boolean, default=False)
    
    # Media
    review_images_json = Column(JSON)  # Array of image URLs
    review_videos_json = Column(JSON)  # Array of video URLs
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    product = relationship("Product", back_populates="reviews")
    customer = relationship("Customer", back_populates="reviews")
    
    # Indexes
    __table_args__ = (
        Index('idx_review_product', 'product_id'),
        Index('idx_review_customer', 'customer_id'),
        Index('idx_review_rating', 'rating'),
        Index('idx_review_verified', 'is_verified_purchase'),
        Index('idx_review_created', 'created_at'),
        CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating_range'),
    )


class SellerAnalytics(Base):
    """Seller analytics table for dashboard API."""
    __tablename__ = 'seller_analytics'
    
    # Primary key
    analytics_id = Column(String(100), primary_key=True)
    seller_id = Column(String(50), ForeignKey('sellers.seller_id'), nullable=False)
    
    # Core metrics
    total_products = Column(Integer, default=0, nullable=False)
    total_orders = Column(Integer, default=0, nullable=False)
    total_revenue = Column(Float, default=0.0, nullable=False)
    avg_order_value = Column(Float, default=0.0, nullable=False)
    delivery_success_rate = Column(Float, default=0.0, nullable=False)
    
    # Quality metrics
    total_reviews = Column(Integer, default=0, nullable=False)
    avg_rating = Column(Float, default=0.0, nullable=False)
    avg_trust_score = Column(Float, default=0.0, nullable=False)
    
    # Performance indicators
    revenue_trend = Column(String(20), default="stable")  # growing, stable, declining
    performance_grade = Column(String(5), default="C")  # A+, A, B+, B, C+, C, D
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    seller = relationship("Seller", back_populates="analytics")
    
    # Indexes
    __table_args__ = (
        Index('idx_analytics_seller', 'seller_id'),
        Index('idx_analytics_performance', 'performance_grade'),
        Index('idx_analytics_trust', 'avg_trust_score'),
        Index('idx_analytics_updated', 'updated_at'),
    )


# Analytical Views (Materialized Views in PostgreSQL)

class DailyMetrics(Base):
    """Daily aggregated metrics for analytics."""
    __tablename__ = 'daily_metrics'
    
    # Primary key
    metric_date = Column(DateTime, primary_key=True)
    metric_type = Column(String(50), primary_key=True)  # orders, revenue, trust_scores, etc.
    
    # Metrics
    total_count = Column(Integer, default=0)
    total_value = Column(Float, default=0.0)
    avg_value = Column(Float)
    min_value = Column(Float)
    max_value = Column(Float)
    
    # Additional context (JSON)
    breakdown_json = Column(JSON)
    
    # Timestamps
    calculated_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Indexes
    __table_args__ = (
        Index('idx_daily_metrics_date', 'metric_date'),
        Index('idx_daily_metrics_type', 'metric_type'),
    )


# Database utility functions

def create_database_url(
    username: str = "trust_user",
    password: str = "trust_password", 
    host: str = "localhost",
    port: int = 5432,
    database: str = "bharat_trust"
) -> str:
    """Create PostgreSQL database URL."""
    return f"postgresql://{username}:{password}@{host}:{port}/{database}"


def get_session_factory(database_url: str):
    """Create SQLAlchemy session factory."""
    from sqlalchemy import create_engine
    
    engine = create_engine(
        database_url,
        pool_size=20,
        max_overflow=30,
        pool_pre_ping=True,
        echo=False  # Set to True for SQL debugging
    )
    
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Database initialization script
if __name__ == "__main__":
    from sqlalchemy import create_engine
    
    # Create database engine
    database_url = create_database_url()
    engine = create_engine(database_url, echo=True)
    
    # Create all tables
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    
    # Create indexes
    print("Creating additional indexes...")
    
    # You can add custom SQL commands here for advanced indexes
    with engine.connect() as conn:
        # Example: Full-text search index for products
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_product_fulltext_search 
            ON products USING gin(to_tsvector('english', title || ' ' || description));
        """)
        
        # Example: Partial index for active products
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_active_products 
            ON products (price, category) WHERE is_active = true;
        """)
        
        # Example: Composite index for order analytics
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_order_analytics 
            ON orders (status, created_at, total_amount) 
            WHERE status IN ('delivered', 'completed');
        """)
    
    print("Database setup completed!")


# Database session management
from sqlalchemy.orm import sessionmaker

# Global session maker (will be configured by the application)
SessionLocal = None

def configure_database(database_url: str):
    """Configure database connection and session maker."""
    global SessionLocal
    from sqlalchemy import create_engine
    
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    return engine

def get_db():
    """Dependency to get database session."""
    if SessionLocal is None:
        raise RuntimeError("Database not configured. Call configure_database() first.")
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()