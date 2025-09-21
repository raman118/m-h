"""
Master Data Pipeline
===================

Orchestrates all data generators to create a comprehensive, realistic dataset
for the Bharat Trust Engine with proper trust scoring and fraud scenarios.
"""

import pandas as pd
import numpy as np
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Tuple
from pathlib import Path
import uuid

from core_data_generator import (
    DataGenerationConfig, SellerGenerator, ProductGenerator, 
    IndianDataConstants
)
from order_generator import CustomerGenerator, OrderGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MasterDataPipeline:
    """Master pipeline for generating complete Meesho-like e-commerce dataset."""
    
    def __init__(self, config: DataGenerationConfig):
        self.config = config
        self.output_dir = Path("c:/Users/Raman/Desktop/m-h/data/generated")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_complete_dataset(self) -> Dict[str, str]:
        """Generate complete dataset with all entities and relationships."""
        logger.info("Starting complete dataset generation for Bharat Trust Engine")
        
        # Step 1: Generate core entities
        logger.info("=== Generating Core Entities ===")
        sellers = self._generate_sellers()
        products = self._generate_products(sellers)
        customers = self._generate_customers()
        
        # Step 2: Generate transactions and events
        logger.info("=== Generating Transactions and Events ===")
        orders, order_items, delivery_events = self._generate_orders(customers, sellers, products)
        
        # Step 3: Generate derived data (reviews, trust scores, fraud alerts)
        logger.info("=== Generating Trust and Fraud Data ===")
        reviews = self._generate_reviews(orders, order_items, customers, products, sellers)
        trust_scores = self._generate_trust_scores(sellers, products, orders, reviews)
        fraud_detections = self._generate_fraud_detections(orders, delivery_events, customers, sellers)
        seller_analytics = self._generate_seller_analytics(sellers, products, orders, reviews, trust_scores)
        
        # Step 4: Save all datasets
        logger.info("=== Saving Generated Data ===")
        file_paths = self._save_datasets({
            'sellers': sellers,
            'products': products,
            'customers': customers,
            'orders': orders,
            'order_items': order_items,
            'delivery_events': delivery_events,
            'reviews': reviews,
            'trust_scores': trust_scores,
            'fraud_detections': fraud_detections,
            'seller_analytics': seller_analytics
        })
        
        # Step 5: Generate summary statistics
        self._generate_summary_report(file_paths)
        
        logger.info("Dataset generation completed successfully!")
        return file_paths
    
    def _generate_sellers(self) -> List[Dict[str, Any]]:
        """Generate seller data."""
        logger.info(f"Generating {self.config.num_sellers} sellers")
        
        seller_gen = SellerGenerator(self.config)
        sellers = seller_gen.generate_sellers()
        
        logger.info(f"Generated {len(sellers)} sellers")
        return sellers
    
    def _generate_products(self, sellers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate product data."""
        logger.info(f"Generating {self.config.num_products} products")
        
        product_gen = ProductGenerator(self.config)
        products = product_gen.generate_products(sellers)
        
        logger.info(f"Generated {len(products)} products")
        return products
    
    def _generate_customers(self) -> List[Dict[str, Any]]:
        """Generate customer data."""
        logger.info(f"Generating {self.config.num_customers} customers")
        
        customer_gen = CustomerGenerator(self.config)
        customers = customer_gen.generate_customers()
        
        logger.info(f"Generated {len(customers)} customers")
        return customers
    
    def _generate_orders(
        self, 
        customers: List[Dict[str, Any]], 
        sellers: List[Dict[str, Any]], 
        products: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Generate order data with delivery events."""
        logger.info(f"Generating {self.config.num_orders} orders")
        
        order_gen = OrderGenerator(self.config)
        orders, order_items, delivery_events = order_gen.generate_orders(customers, sellers, products)
        
        logger.info(f"Generated {len(orders)} orders, {len(order_items)} items, {len(delivery_events)} delivery events")
        return orders, order_items, delivery_events
    
    def _generate_reviews(
        self,
        orders: List[Dict[str, Any]],
        order_items: List[Dict[str, Any]],
        customers: List[Dict[str, Any]],
        products: List[Dict[str, Any]],
        sellers: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate customer reviews and ratings."""
        logger.info("Generating customer reviews")
        
        reviews = []
        
        # Create lookup maps
        customer_map = {c["customer_id"]: c for c in customers}
        product_map = {p["product_id"]: p for p in products}
        seller_map = {s["seller_id"]: s for s in sellers}
        
        # Only delivered orders can have reviews (with some probability)
        delivered_orders = [o for o in orders if o["status"] == "delivered"]
        
        for order in delivered_orders:
            # Probability of leaving review based on customer behavior
            customer = customer_map[order["customer_id"]]
            review_probability = {
                "frequent": 0.6,
                "regular": 0.4,
                "occasional": 0.2,
                "suspicious": 0.1
            }.get(customer["behavior_type"], 0.3)
            
            if np.random.random() > review_probability:
                continue
            
            # Get order items for this order
            order_order_items = [item for item in order_items if item["order_id"] == order["order_id"]]
            
            for item in order_order_items:
                # Skip some items (not all get reviewed)
                if np.random.random() > 0.7:
                    continue
                
                product = product_map[item["product_id"]]
                seller = seller_map[product["seller_id"]]
                
                review = self._generate_single_review(order, item, customer, product, seller)
                reviews.append(review)
        
        logger.info(f"Generated {len(reviews)} reviews")
        return reviews
    
    def _generate_single_review(
        self,
        order: Dict[str, Any],
        item: Dict[str, Any],
        customer: Dict[str, Any],
        product: Dict[str, Any],
        seller: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a single review."""
        
        # Rating influenced by trust levels and order experience
        base_rating = self._determine_review_rating(order, product, seller, customer)
        
        # Review text based on rating and trust level
        review_text = self._generate_review_text(base_rating, product, order["order_trust_level"])
        
        # Review helpfulness and verification
        is_verified = customer.get("phone_verified", False) and customer.get("email_verified", False)
        helpfulness = max(0, np.random.normal(base_rating, 1))
        
        review = {
            "review_id": f"rev_{uuid.uuid4().hex[:8]}",
            "order_id": order["order_id"],
            "product_id": item["product_id"],
            "customer_id": customer["customer_id"],
            "seller_id": product["seller_id"],
            "rating": base_rating,
            "review_text": review_text,
            "is_verified_purchase": True,
            "is_customer_verified": is_verified,
            "helpful_votes": max(0, int(helpfulness * np.random.randint(0, 20))),
            "total_votes": max(0, int(helpfulness * np.random.randint(0, 25))),
            "review_images": np.random.choice([True, False], p=[0.3, 0.7]),
            "review_date": order.get("delivered_at", datetime.now()),
            "seller_response": self._generate_seller_response(base_rating) if np.random.random() < 0.4 else None,
            "created_at": order.get("delivered_at", datetime.now())
        }
        
        return review
    
    def _determine_review_rating(
        self,
        order: Dict[str, Any],
        product: Dict[str, Any],
        seller: Dict[str, Any],
        customer: Dict[str, Any]
    ) -> int:
        """Determine review rating based on multiple factors."""
        
        # Base rating influenced by trust levels
        trust_level_ratings = {
            "high_trust": np.random.choice([4, 5, 5, 5], p=[0.2, 0.8, 0.0, 0.0]),  # Mostly 4-5
            "medium_trust": np.random.choice([2, 3, 4, 5], p=[0.1, 0.3, 0.4, 0.2]),  # Mixed
            "low_trust": np.random.choice([1, 2, 3, 4], p=[0.4, 0.3, 0.2, 0.1])  # Mostly 1-3
        }
        
        base_rating = trust_level_ratings[order["order_trust_level"]]
        
        # Adjust based on delivery experience
        if order.get("actual_delivery_date") and order.get("expected_delivery_date"):
            delivery_delay = (order["actual_delivery_date"] - order["expected_delivery_date"]).days
            if delivery_delay > 2:
                base_rating = max(1, base_rating - 1)
            elif delivery_delay < -1:  # Early delivery
                base_rating = min(5, base_rating + 1)
        
        # Customer behavior influence
        if customer["behavior_type"] == "suspicious":
            # Suspicious customers might give fake extreme ratings
            base_rating = np.random.choice([1, 5], p=[0.7, 0.3])
        
        return base_rating
    
    def _generate_review_text(self, rating: int, product: Dict[str, Any], trust_level: str) -> str:
        """Generate review text based on rating and context."""
        
        positive_phrases = [
            "Great product!", "Excellent quality", "Worth the money", "Fast delivery",
            "Good packaging", "As described", "Satisfied with purchase", "Recommend this",
            "Value for money", "Nice product quality", "Good experience", "Will buy again"
        ]
        
        negative_phrases = [
            "Poor quality", "Not as described", "Waste of money", "Bad packaging",
            "Delayed delivery", "Cheap material", "Not worth it", "Disappointed",
            "Bad experience", "Don't recommend", "Fake product", "Worst purchase"
        ]
        
        neutral_phrases = [
            "Average product", "Okay quality", "Could be better", "As expected",
            "Normal quality", "Standard product", "Nothing special", "Average experience"
        ]
        
        if rating >= 4:
            review_text = f"{np.random.choice(positive_phrases)} {np.random.choice(positive_phrases)}"
        elif rating <= 2:
            review_text = f"{np.random.choice(negative_phrases)} {np.random.choice(negative_phrases)}"
        else:
            review_text = f"{np.random.choice(neutral_phrases)} {np.random.choice(neutral_phrases)}"
        
        # Add trust-level specific elements
        if trust_level == "low_trust" and rating == 1:
            review_text += " " + np.random.choice([
                "Seems like a fake product.",
                "Very poor seller service.",
                "Don't trust this seller."
            ])
        
        return review_text
    
    def _generate_seller_response(self, rating: int) -> str:
        """Generate seller response to review."""
        if rating >= 4:
            responses = [
                "Thank you for the positive feedback!",
                "Glad you liked the product.",
                "Thanks for choosing us!",
                "We appreciate your review."
            ]
        else:
            responses = [
                "Sorry for the inconvenience. Please contact us.",
                "We will improve our service.",
                "Thank you for the feedback.",
                "Sorry for the bad experience."
            ]
        
        return np.random.choice(responses)
    
    def _generate_trust_scores(
        self,
        sellers: List[Dict[str, Any]],
        products: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        reviews: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate trust scores for products and sellers."""
        logger.info("Generating trust scores")
        
        trust_scores = []
        
        # Create lookup maps
        product_map = {p["product_id"]: p for p in products}
        seller_map = {s["seller_id"]: s for s in sellers}
        
        # Calculate trust scores for each product
        for product in products:
            # Get related data
            product_orders = [o for o in orders if any(
                item.get("product_id") == product["product_id"] 
                for item in orders if item.get("order_id") == o["order_id"]
            )]
            product_reviews = [r for r in reviews if r["product_id"] == product["product_id"]]
            seller = seller_map[product["seller_id"]]
            
            # Calculate trust score components
            trust_score_data = self._calculate_trust_score(product, seller, product_orders, product_reviews)
            
            trust_score = {
                "score_id": f"ts_{uuid.uuid4().hex[:8]}",
                "entity_type": "product",
                "entity_id": product["product_id"],
                "seller_id": product["seller_id"],
                "overall_score": trust_score_data["overall_score"],
                "text_quality_score": trust_score_data["text_quality_score"],
                "image_quality_score": trust_score_data["image_quality_score"],
                "seller_reliability_score": trust_score_data["seller_reliability_score"],
                "delivery_performance_score": trust_score_data["delivery_performance_score"],
                "customer_satisfaction_score": trust_score_data["customer_satisfaction_score"],
                "fraud_risk_score": trust_score_data["fraud_risk_score"],
                "confidence_level": trust_score_data["confidence_level"],
                "total_orders": len(product_orders),
                "total_reviews": len(product_reviews),
                "avg_rating": np.mean([r["rating"] for r in product_reviews]) if product_reviews else None,
                "explanation": trust_score_data["explanation"],
                "recommendation": trust_score_data["recommendation"],
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            trust_scores.append(trust_score)
        
        logger.info(f"Generated {len(trust_scores)} trust scores")
        return trust_scores
    
    def _calculate_trust_score(
        self,
        product: Dict[str, Any],
        seller: Dict[str, Any],
        orders: List[Dict[str, Any]],
        reviews: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate comprehensive trust score."""
        
        # Base scores from product and seller trust levels
        trust_level_base_scores = {
            "high_trust": {"min": 75, "max": 95},
            "medium_trust": {"min": 45, "max": 75},
            "low_trust": {"min": 15, "max": 45}
        }
        
        product_trust = product["trust_level"]
        seller_trust = seller["trust_level"]
        
        # Text quality score (based on product description quality)
        if len(product["description"]) > 200 and product_trust == "high_trust":
            text_quality_score = np.random.uniform(80, 95)
        elif product_trust == "medium_trust":
            text_quality_score = np.random.uniform(50, 80)
        else:
            text_quality_score = np.random.uniform(20, 50)
        
        # Image quality score
        num_images = len(product.get("image_urls", []))
        if num_images >= 4 and product_trust == "high_trust":
            image_quality_score = np.random.uniform(80, 95)
        elif num_images >= 2:
            image_quality_score = np.random.uniform(50, 80)
        else:
            image_quality_score = np.random.uniform(20, 50)
        
        # Seller reliability score
        seller_base = trust_level_base_scores[seller_trust]
        seller_reliability_score = np.random.uniform(seller_base["min"], seller_base["max"])
        
        # Delivery performance score
        if orders:
            successful_deliveries = len([o for o in orders if o["status"] == "delivered"])
            delivery_rate = successful_deliveries / len(orders)
            delivery_performance_score = min(95, delivery_rate * 100 + np.random.uniform(-10, 10))
        else:
            delivery_performance_score = np.random.uniform(40, 70)
        
        # Customer satisfaction score
        if reviews:
            avg_rating = np.mean([r["rating"] for r in reviews])
            customer_satisfaction_score = min(95, (avg_rating / 5) * 100 + np.random.uniform(-5, 5))
        else:
            customer_satisfaction_score = np.random.uniform(40, 70)
        
        # Fraud risk score (inverse - lower is better)
        if product_trust == "low_trust" or seller_trust == "low_trust":
            fraud_risk_score = np.random.uniform(60, 90)  # High risk
        elif product_trust == "high_trust" and seller_trust == "high_trust":
            fraud_risk_score = np.random.uniform(5, 25)  # Low risk
        else:
            fraud_risk_score = np.random.uniform(25, 60)  # Medium risk
        
        # Overall score calculation (weighted average)
        weights = {
            "text_quality": 0.15,
            "image_quality": 0.15,
            "seller_reliability": 0.25,
            "delivery_performance": 0.20,
            "customer_satisfaction": 0.20,
            "fraud_risk": 0.05  # Inverse weight
        }
        
        overall_score = (
            text_quality_score * weights["text_quality"] +
            image_quality_score * weights["image_quality"] +
            seller_reliability_score * weights["seller_reliability"] +
            delivery_performance_score * weights["delivery_performance"] +
            customer_satisfaction_score * weights["customer_satisfaction"] +
            (100 - fraud_risk_score) * weights["fraud_risk"]
        )
        
        # Confidence level based on data availability
        confidence_factors = [
            len(orders) > 5,  # Sufficient order history
            len(reviews) > 3,  # Sufficient reviews
            seller.get("business_verified", False),  # Verified seller
            product.get("primary_image_url") is not None  # Has images
        ]
        confidence_level = sum(confidence_factors) / len(confidence_factors)
        
        # Generate explanation and recommendation
        explanation = self._generate_trust_explanation(overall_score, product_trust, seller_trust)
        recommendation = self._generate_trust_recommendation(overall_score, fraud_risk_score)
        
        return {
            "overall_score": round(overall_score, 2),
            "text_quality_score": round(text_quality_score, 2),
            "image_quality_score": round(image_quality_score, 2),
            "seller_reliability_score": round(seller_reliability_score, 2),
            "delivery_performance_score": round(delivery_performance_score, 2),
            "customer_satisfaction_score": round(customer_satisfaction_score, 2),
            "fraud_risk_score": round(fraud_risk_score, 2),
            "confidence_level": round(confidence_level, 2),
            "explanation": explanation,
            "recommendation": recommendation
        }
    
    def _generate_trust_explanation(self, overall_score: float, product_trust: str, seller_trust: str) -> str:
        """Generate explanation for trust score."""
        if overall_score >= 80:
            return f"High trust product from reliable seller. Excellent quality indicators and customer satisfaction."
        elif overall_score >= 60:
            return f"Moderately trustworthy product. Some quality indicators present but room for improvement."
        else:
            return f"Low trust product. Multiple quality concerns identified. Purchase with caution."
    
    def _generate_trust_recommendation(self, overall_score: float, fraud_risk_score: float) -> str:
        """Generate recommendation based on trust score."""
        if overall_score >= 80 and fraud_risk_score < 30:
            return "Recommended - High confidence in product quality and seller reliability"
        elif overall_score >= 60:
            return "Conditionally Recommended - Good product but verify seller credentials"
        elif fraud_risk_score > 70:
            return "Not Recommended - High fraud risk detected"
        else:
            return "Exercise Caution - Multiple quality concerns identified"
    
    def _generate_fraud_detections(
        self,
        orders: List[Dict[str, Any]],
        delivery_events: List[Dict[str, Any]],
        customers: List[Dict[str, Any]],
        sellers: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate fraud detection alerts."""
        logger.info("Generating fraud detection alerts")
        
        fraud_detections = []
        
        # Create lookup maps
        customer_map = {c["customer_id"]: c for c in customers}
        seller_map = {s["seller_id"]: s for s in sellers}
        delivery_events_map = {}
        for event in delivery_events:
            if event["order_id"] not in delivery_events_map:
                delivery_events_map[event["order_id"]] = []
            delivery_events_map[event["order_id"]].append(event)
        
        for order in orders:
            # Generate fraud scenarios based on order trust level
            if order["order_trust_level"] == "low_trust":
                # High probability of fraud for low trust orders
                if np.random.random() < 0.7:  # 70% chance
                    fraud_detection = self._generate_fraud_detection(
                        order, 
                        customer_map[order["customer_id"]], 
                        seller_map[order["seller_id"]],
                        delivery_events_map.get(order["order_id"], [])
                    )
                    fraud_detections.append(fraud_detection)
            
            elif order["order_trust_level"] == "medium_trust":
                # Moderate probability for medium trust
                if np.random.random() < 0.2:  # 20% chance
                    fraud_detection = self._generate_fraud_detection(
                        order, 
                        customer_map[order["customer_id"]], 
                        seller_map[order["seller_id"]],
                        delivery_events_map.get(order["order_id"], [])
                    )
                    fraud_detections.append(fraud_detection)
            
            # Even high trust orders can have occasional fraud (1% chance)
            elif np.random.random() < 0.01:
                fraud_detection = self._generate_fraud_detection(
                    order, 
                    customer_map[order["customer_id"]], 
                    seller_map[order["seller_id"]],
                    delivery_events_map.get(order["order_id"], [])
                )
                fraud_detections.append(fraud_detection)
        
        logger.info(f"Generated {len(fraud_detections)} fraud detection alerts")
        return fraud_detections
    
    def _generate_fraud_detection(
        self,
        order: Dict[str, Any],
        customer: Dict[str, Any],
        seller: Dict[str, Any],
        delivery_events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate a single fraud detection alert."""
        
        # Determine fraud type based on context
        fraud_types = []
        
        # Delivery-related fraud
        if order["status"] == "delivered" and delivery_events:
            delivered_events = [e for e in delivery_events if e["event_type"] == "delivered"]
            if delivered_events:
                delivered_event = delivered_events[0]
                if not delivered_event.get("otp_verified") or not delivered_event.get("customer_address_verified"):
                    fraud_types.append("ghost_delivery")
                if not delivered_event.get("photo_proof"):
                    fraud_types.append("fake_delivery_proof")
        
        # Customer behavior fraud
        if customer["behavior_type"] == "suspicious":
            fraud_types.extend(["fake_customer", "address_fraud"])
        
        # Order pattern fraud
        if order["total_amount"] > 10000 and order["payment_method"] == "cod":
            fraud_types.append("high_value_cod")
        
        if not order["shipping_address_matches_billing"]:
            fraud_types.append("address_mismatch")
        
        # Seller fraud
        if seller["trust_level"] == "low_trust":
            fraud_types.extend(["seller_fraud", "fake_product"])
        
        # Select primary fraud type
        fraud_type = np.random.choice(fraud_types) if fraud_types else "suspicious_activity"
        
        # Calculate fraud score
        if order["order_trust_level"] == "low_trust":
            fraud_score = np.random.uniform(70, 95)
        elif order["order_trust_level"] == "medium_trust":
            fraud_score = np.random.uniform(40, 70)
        else:
            fraud_score = np.random.uniform(20, 40)
        
        # Generate detection details
        detection_details = self._generate_fraud_details(fraud_type, order, customer, seller, delivery_events)
        
        fraud_detection = {
            "detection_id": f"fraud_{uuid.uuid4().hex[:8]}",
            "order_id": order["order_id"],
            "customer_id": order["customer_id"],
            "seller_id": order["seller_id"],
            "fraud_type": fraud_type,
            "fraud_score": round(fraud_score, 2),
            "confidence_level": round(np.random.uniform(0.6, 0.95), 2),
            "detection_method": "ml_anomaly_detection",
            "risk_factors": detection_details["risk_factors"],
            "evidence": detection_details["evidence"],
            "recommendations": detection_details["recommendations"],
            "status": np.random.choice(["active", "investigating", "resolved", "false_positive"], p=[0.5, 0.3, 0.15, 0.05]),
            "priority": "high" if fraud_score > 80 else "medium" if fraud_score > 60 else "low",
            "financial_impact": round(order["total_amount"] * np.random.uniform(0.8, 1.2), 2),
            "detection_timestamp": datetime.now(),
            "created_at": datetime.now()
        }
        
        return fraud_detection
    
    def _generate_fraud_details(
        self,
        fraud_type: str,
        order: Dict[str, Any],
        customer: Dict[str, Any],
        seller: Dict[str, Any],
        delivery_events: List[Dict[str, Any]]
    ) -> Dict[str, List[str]]:
        """Generate detailed fraud analysis."""
        
        risk_factors = []
        evidence = []
        recommendations = []
        
        if fraud_type == "ghost_delivery":
            risk_factors = [
                "Delivery marked complete without proper verification",
                "No OTP verification recorded",
                "Customer address not verified by delivery partner"
            ]
            evidence = [
                f"Order {order['order_id']} marked delivered at {order.get('delivered_at')}",
                "Missing delivery verification data",
                "No customer confirmation recorded"
            ]
            recommendations = [
                "Contact customer to verify delivery",
                "Review delivery partner verification process",
                "Implement mandatory OTP for high-value orders"
            ]
        
        elif fraud_type == "fake_customer":
            risk_factors = [
                "Unverified customer credentials",
                "Suspicious ordering patterns",
                "Limited customer history"
            ]
            evidence = [
                f"Customer {customer['customer_id']} has minimal verification",
                f"Phone verified: {customer.get('phone_verified', False)}",
                f"Email verified: {customer.get('email_verified', False)}"
            ]
            recommendations = [
                "Require additional customer verification",
                "Monitor customer ordering patterns",
                "Implement enhanced KYC for new customers"
            ]
        
        elif fraud_type == "seller_fraud":
            risk_factors = [
                "Low trust seller",
                "Questionable business practices",
                "Poor seller verification"
            ]
            evidence = [
                f"Seller {seller['seller_id']} has trust level: {seller['trust_level']}",
                f"Business verified: {seller.get('business_verified', False)}",
                "Multiple customer complaints recorded"
            ]
            recommendations = [
                "Audit seller business practices",
                "Enhance seller verification requirements",
                "Monitor seller performance closely"
            ]
        
        elif fraud_type == "high_value_cod":
            risk_factors = [
                "High-value cash-on-delivery order",
                "Potential payment fraud risk",
                "Delivery verification concerns"
            ]
            evidence = [
                f"Order value ₹{order['total_amount']} with COD payment",
                f"Customer behavior: {customer['behavior_type']}",
                "High financial risk exposure"
            ]
            recommendations = [
                "Require prepayment for high-value orders",
                "Enhanced delivery verification",
                "Contact customer for payment confirmation"
            ]
        
        else:  # Default suspicious activity
            risk_factors = [
                "Anomalous order patterns detected",
                "Multiple risk indicators present",
                "Requires manual investigation"
            ]
            evidence = [
                f"Order {order['order_id']} flagged by ML algorithms",
                "Multiple risk factors identified",
                "Confidence level requires review"
            ]
            recommendations = [
                "Manual review required",
                "Contact customer for verification",
                "Monitor for similar patterns"
            ]
        
        return {
            "risk_factors": risk_factors,
            "evidence": evidence,
            "recommendations": recommendations
        }
    
    def _generate_seller_analytics(
        self,
        sellers: List[Dict[str, Any]],
        products: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        reviews: List[Dict[str, Any]],
        trust_scores: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate seller analytics data."""
        logger.info("Generating seller analytics")
        
        analytics = []
        
        # Create lookup maps
        products_by_seller = {}
        orders_by_seller = {}
        reviews_by_seller = {}
        trust_scores_by_seller = {}
        
        for product in products:
            seller_id = product["seller_id"]
            if seller_id not in products_by_seller:
                products_by_seller[seller_id] = []
            products_by_seller[seller_id].append(product)
        
        for order in orders:
            seller_id = order["seller_id"]
            if seller_id not in orders_by_seller:
                orders_by_seller[seller_id] = []
            orders_by_seller[seller_id].append(order)
        
        for review in reviews:
            seller_id = review["seller_id"]
            if seller_id not in reviews_by_seller:
                reviews_by_seller[seller_id] = []
            reviews_by_seller[seller_id].append(review)
        
        for score in trust_scores:
            seller_id = score["seller_id"]
            if seller_id not in trust_scores_by_seller:
                trust_scores_by_seller[seller_id] = []
            trust_scores_by_seller[seller_id].append(score)
        
        for seller in sellers:
            seller_id = seller["seller_id"]
            
            seller_products = products_by_seller.get(seller_id, [])
            seller_orders = orders_by_seller.get(seller_id, [])
            seller_reviews = reviews_by_seller.get(seller_id, [])
            seller_trust_scores = trust_scores_by_seller.get(seller_id, [])
            
            # Calculate analytics
            total_revenue = sum(order["total_amount"] for order in seller_orders)
            avg_order_value = total_revenue / len(seller_orders) if seller_orders else 0
            
            delivered_orders = [o for o in seller_orders if o["status"] == "delivered"]
            delivery_success_rate = len(delivered_orders) / len(seller_orders) if seller_orders else 0
            
            avg_rating = np.mean([r["rating"] for r in seller_reviews]) if seller_reviews else 0
            avg_trust_score = np.mean([s["overall_score"] for s in seller_trust_scores]) if seller_trust_scores else 0
            
            analytics_entry = {
                "analytics_id": f"analytics_{seller_id}",
                "seller_id": seller_id,
                "total_products": len(seller_products),
                "total_orders": len(seller_orders),
                "total_revenue": round(total_revenue, 2),
                "avg_order_value": round(avg_order_value, 2),
                "delivery_success_rate": round(delivery_success_rate, 2),
                "total_reviews": len(seller_reviews),
                "avg_rating": round(avg_rating, 2),
                "avg_trust_score": round(avg_trust_score, 2),
                "revenue_trend": "stable",  # Could be calculated based on time series
                "performance_grade": self._calculate_performance_grade(avg_trust_score, delivery_success_rate, avg_rating),
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            analytics.append(analytics_entry)
        
        logger.info(f"Generated analytics for {len(analytics)} sellers")
        return analytics
    
    def _calculate_performance_grade(self, trust_score: float, delivery_rate: float, avg_rating: float) -> str:
        """Calculate seller performance grade."""
        combined_score = (trust_score + delivery_rate * 100 + avg_rating * 20) / 3
        
        if combined_score >= 85:
            return "A+"
        elif combined_score >= 75:
            return "A"
        elif combined_score >= 65:
            return "B+"
        elif combined_score >= 55:
            return "B"
        elif combined_score >= 45:
            return "C+"
        elif combined_score >= 35:
            return "C"
        else:
            return "D"
    
    def _save_datasets(self, datasets: Dict[str, List[Dict[str, Any]]]) -> Dict[str, str]:
        """Save all datasets to CSV and JSON files."""
        file_paths = {}
        
        for name, data in datasets.items():
            if not data:
                logger.warning(f"No data generated for {name}")
                continue
            
            # Save as CSV
            csv_path = self.output_dir / f"{name}.csv"
            df = pd.DataFrame(data)
            
            # Handle datetime columns
            for col in df.columns:
                if df[col].dtype == 'object':
                    # Check if it contains datetime objects
                    sample_val = df[col].dropna().iloc[0] if not df[col].dropna().empty else None
                    if isinstance(sample_val, datetime):
                        df[col] = df[col].astype(str)
            
            df.to_csv(csv_path, index=False)
            
            # Save as JSON
            json_path = self.output_dir / f"{name}.json"
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str, ensure_ascii=False)
            
            file_paths[name] = str(csv_path)
            logger.info(f"Saved {len(data)} {name} records to {csv_path}")
        
        return file_paths
    
    def _generate_summary_report(self, file_paths: Dict[str, str]) -> None:
        """Generate summary report of the dataset."""
        summary = {
            "generation_timestamp": datetime.now().isoformat(),
            "config": {
                "num_sellers": self.config.num_sellers,
                "num_products": self.config.num_products,
                "num_customers": self.config.num_customers,
                "num_orders": self.config.num_orders
            },
            "files_generated": file_paths,
            "statistics": {}
        }
        
        # Calculate statistics for each dataset
        for name, file_path in file_paths.items():
            try:
                df = pd.read_csv(file_path)
                summary["statistics"][name] = {
                    "total_records": len(df),
                    "columns": list(df.columns),
                    "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
                }
            except Exception as e:
                logger.error(f"Error calculating statistics for {name}: {e}")
        
        # Save summary report
        summary_path = self.output_dir / "generation_summary.json"
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Generated summary report: {summary_path}")
        
        # Print summary to console
        print("\n" + "="*60)
        print("🚀 BHARAT TRUST ENGINE - DATASET GENERATION COMPLETE")
        print("="*60)
        print(f"📊 Generated comprehensive e-commerce dataset with:")
        for name, stats in summary["statistics"].items():
            print(f"   • {stats['total_records']:,} {name}")
        
        print(f"\n📁 Files saved to: {self.output_dir}")
        print(f"📋 Summary report: {summary_path}")
        print("="*60)


if __name__ == "__main__":
    # Generate complete dataset
    config = DataGenerationConfig(
        num_sellers=1000,
        num_products=10000,
        num_customers=5000,
        num_orders=50000
    )
    
    pipeline = MasterDataPipeline(config)
    file_paths = pipeline.generate_complete_dataset()