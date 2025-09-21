"""
Customer and Order Data Generator
=================================

Generates realistic customer profiles and order transactions with delivery events
to simulate various trust and fraud scenarios for the Bharat Trust Engine.
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional
import json
import uuid
from dataclasses import dataclass
import logging

from core_data_generator import DataGenerationConfig, IndianDataConstants

logger = logging.getLogger(__name__)


class CustomerGenerator:
    """Generates realistic customer data with varying behavior patterns."""
    
    def __init__(self, config: DataGenerationConfig):
        self.config = config
        self.indian_names = self._load_customer_names()
    
    def _load_customer_names(self) -> List[str]:
        """Generate diverse Indian customer names."""
        first_names = [
            # Male names
            "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
            "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav", "Vedant", "Aadhya",
            # Female names  
            "Saanvi", "Ananya", "Diya", "Aadhya", "Kiara", "Myra", "Pihu", "Anika",
            "Kavya", "Priya", "Riya", "Shreya", "Tanvi", "Divya", "Nisha", "Pooja",
            # Traditional names
            "Rajesh", "Suresh", "Ramesh", "Mahesh", "Dinesh", "Ritesh", "Mukesh", "Naresh",
            "Sunita", "Geeta", "Seeta", "Rita", "Neeta", "Meeta", "Kavita", "Sangita"
        ]
        
        last_names = [
            "Kumar", "Singh", "Sharma", "Patel", "Shah", "Gupta", "Jain", "Agarwal",
            "Bansal", "Mittal", "Goyal", "Joshi", "Mehta", "Sinha", "Verma", "Yadav",
            "Reddy", "Nair", "Pillai", "Iyer", "Menon", "Bhat", "Rao", "Krishnan",
            "Das", "Ghosh", "Roy", "Chakraborty", "Mukherjee", "Banerjee", "Chatterjee"
        ]
        
        names = []
        for first in first_names:
            for last in last_names[:15]:  # Limit combinations
                names.append(f"{first} {last}")
        
        return names
    
    def generate_customers(self) -> List[Dict[str, Any]]:
        """Generate diverse customer profiles."""
        customers = []
        
        logger.info(f"Generating {self.config.num_customers} customers")
        
        for i in range(self.config.num_customers):
            customer = self._generate_customer(i + 1)
            customers.append(customer)
        
        return customers
    
    def _generate_customer(self, index: int) -> Dict[str, Any]:
        """Generate individual customer profile."""
        customer_id = f"cust_{index:08d}"
        
        # Basic info
        name = random.choice(self.indian_names)
        city = random.choice(IndianDataConstants.CITIES)
        state = random.choice(IndianDataConstants.STATES)
        
        # Customer behavior type (affects verification, ordering patterns)
        behavior_type = random.choices(
            ["regular", "frequent", "occasional", "suspicious"],
            weights=[0.6, 0.2, 0.15, 0.05]
        )[0]
        
        # Verification based on behavior
        if behavior_type == "regular":
            phone_verified = random.choice([True, True, True, False])  # 75%
            email_verified = random.choice([True, True, False])  # 67%
        elif behavior_type == "frequent":
            phone_verified = True
            email_verified = True
        elif behavior_type == "occasional":
            phone_verified = random.choice([True, False])  # 50%
            email_verified = random.choice([True, False, False])  # 33%
        else:  # suspicious
            phone_verified = random.choice([True, False, False])  # 33%
            email_verified = random.choice([True, False, False, False])  # 25%
        
        # Generate activity metrics based on behavior
        if behavior_type == "frequent":
            total_orders = random.randint(20, 200)
            total_spent = random.uniform(10000, 100000)
            avg_rating_given = random.uniform(4.0, 5.0)
        elif behavior_type == "regular":
            total_orders = random.randint(5, 50)
            total_spent = random.uniform(2000, 25000)
            avg_rating_given = random.uniform(3.5, 4.8)
        elif behavior_type == "occasional":
            total_orders = random.randint(1, 10)
            total_spent = random.uniform(500, 5000)
            avg_rating_given = random.uniform(3.0, 4.5) if random.random() > 0.3 else None
        else:  # suspicious
            total_orders = random.randint(0, 5)
            total_spent = random.uniform(0, 2000)
            avg_rating_given = random.uniform(1.0, 3.0) if random.random() > 0.5 else None
        
        # Create customer data
        customer = {
            "customer_id": customer_id,
            "name": name,
            "email": f"{customer_id}@{random.choice(['gmail', 'yahoo', 'outlook', 'rediffmail'])}.com",
            "phone": f"+91{random.randint(7000000000, 9999999999)}",
            "phone_verified": phone_verified,
            "email_verified": email_verified,
            "address_line1": f"{random.randint(1, 999)} {random.choice(['Street', 'Road', 'Lane', 'Colony', 'Nagar'])}",
            "city": city,
            "state": state,
            "country": "India",
            "postal_code": f"{random.randint(100000, 999999)}",
            "total_orders": total_orders,
            "total_spent": round(total_spent, 2),
            "avg_rating_given": round(avg_rating_given, 1) if avg_rating_given else None,
            "created_at": self._random_date(30, 730),  # Customer for 1 month to 2 years
            "last_login": self._random_date(0, 30),
            "behavior_type": behavior_type  # For generation reference
        }
        
        return customer
    
    def _random_date(self, min_days_ago: int = 1, max_days_ago: int = 365) -> datetime:
        """Generate random date within range."""
        days_ago = random.randint(min_days_ago, max_days_ago)
        return datetime.now() - timedelta(days=days_ago)


class OrderGenerator:
    """Generates realistic order data with delivery events and fraud scenarios."""
    
    def __init__(self, config: DataGenerationConfig):
        self.config = config
    
    def generate_orders(
        self, 
        customers: List[Dict[str, Any]], 
        sellers: List[Dict[str, Any]], 
        products: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Generate orders with order items and delivery events."""
        orders = []
        order_items = []
        delivery_events = []
        
        logger.info(f"Generating {self.config.num_orders} orders")
        
        for i in range(self.config.num_orders):
            # Select customer with probability based on behavior type
            customer = self._select_customer_by_behavior(customers)
            
            # Generate order
            order, items, events = self._generate_order(customer, sellers, products, i + 1)
            
            orders.append(order)
            order_items.extend(items)
            delivery_events.extend(events)
        
        return orders, order_items, delivery_events
    
    def _select_customer_by_behavior(self, customers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select customer with weighted probability based on behavior type."""
        # Frequent customers order more often
        behavior_weights = {
            "frequent": 0.5,
            "regular": 0.3,
            "occasional": 0.15,
            "suspicious": 0.05
        }
        
        # Create weighted list
        weighted_customers = []
        for customer in customers:
            behavior = customer["behavior_type"]
            weight = behavior_weights.get(behavior, 0.1)
            weighted_customers.extend([customer] * int(weight * 100))
        
        return random.choice(weighted_customers)
    
    def _generate_order(
        self, 
        customer: Dict[str, Any], 
        sellers: List[Dict[str, Any]], 
        products: List[Dict[str, Any]], 
        index: int
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Generate single order with items and delivery events."""
        order_id = f"order_{index:08d}"
        
        # Determine if this is customer's first order
        is_first_time = customer["total_orders"] == 0 or random.random() < 0.1
        
        # Select products for this order (1-3 items typically)
        num_items = random.choices([1, 2, 3, 4], weights=[0.6, 0.25, 0.1, 0.05])[0]
        selected_products = random.sample(products, min(num_items, len(products)))
        
        # Determine order characteristics based on customer and product trust levels
        order_trust_level = self._determine_order_trust_level(customer, selected_products)
        
        # Generate order details
        order_timestamp = self._random_order_date()
        payment_method = self._select_payment_method(customer["behavior_type"], order_trust_level)
        
        # Calculate amounts
        subtotal = 0
        order_items = []
        
        for i, product in enumerate(selected_products):
            quantity = random.randint(1, 3)
            unit_price = product["price"]
            total_price = unit_price * quantity
            subtotal += total_price
            
            order_item = {
                "item_id": f"{order_id}_item_{i + 1}",
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": unit_price,
                "total_price": total_price,
                "product_title": product["title"],
                "product_description": product["description"][:500],
                "product_image_url": product["primary_image_url"],
                "status": "pending",
                "created_at": order_timestamp
            }
            order_items.append(order_item)
        
        # Calculate final amounts
        tax_amount = round(subtotal * 0.18, 2)  # 18% GST
        delivery_charges = self._calculate_delivery_charges(subtotal, customer["behavior_type"])
        discount_amount = self._calculate_discount(subtotal, customer["behavior_type"], order_trust_level)
        total_amount = subtotal + tax_amount + delivery_charges - discount_amount
        
        # Determine order status and timeline
        status, timeline = self._generate_order_status_timeline(order_trust_level, order_timestamp)
        
        # Create order
        order = {
            "order_id": order_id,
            "customer_id": customer["customer_id"],
            "seller_id": selected_products[0]["seller_id"],  # Primary seller
            "order_number": f"MH{random.randint(1000000, 9999999)}",
            "status": status,
            "subtotal": round(subtotal, 2),
            "tax_amount": tax_amount,
            "delivery_charges": delivery_charges,
            "discount_amount": discount_amount,
            "total_amount": round(total_amount, 2),
            "payment_method": payment_method,
            "payment_status": self._determine_payment_status(payment_method, status),
            "payment_transaction_id": f"TXN{random.randint(100000000, 999999999)}" if payment_method != "cod" else None,
            "is_cod": payment_method == "cod",
            "delivery_address_json": self._generate_address(customer),
            "billing_address_json": self._generate_address(customer, is_billing=True),
            "expected_delivery_date": timeline.get("expected_delivery"),
            "actual_delivery_date": timeline.get("actual_delivery"),
            "is_first_time_customer": is_first_time,
            "shipping_address_matches_billing": random.choice([True, True, True, False]),  # 75% match
            "is_gift": random.choice([True, False, False, False, False]),  # 20% gifts
            "special_instructions": self._generate_special_instructions() if random.random() < 0.3 else None,
            "created_at": order_timestamp,
            "confirmed_at": timeline.get("confirmed"),
            "shipped_at": timeline.get("shipped"),
            "delivered_at": timeline.get("delivered"),
            "order_trust_level": order_trust_level  # For generation reference
        }
        
        # Generate delivery events
        delivery_events = self._generate_delivery_events(order, order_trust_level)
        
        return order, order_items, delivery_events
    
    def _determine_order_trust_level(
        self, 
        customer: Dict[str, Any], 
        products: List[Dict[str, Any]]
    ) -> str:
        """Determine overall trust level for the order."""
        customer_trust = self._get_customer_trust_level(customer)
        product_trust_levels = [p["trust_level"] for p in products]
        
        # Calculate weighted trust level
        trust_scores = {"high_trust": 3, "medium_trust": 2, "low_trust": 1}
        
        customer_score = trust_scores[customer_trust]
        avg_product_score = np.mean([trust_scores[level] for level in product_trust_levels])
        
        combined_score = (customer_score + avg_product_score) / 2
        
        if combined_score >= 2.5:
            return "high_trust"
        elif combined_score >= 1.5:
            return "medium_trust"
        else:
            return "low_trust"
    
    def _get_customer_trust_level(self, customer: Dict[str, Any]) -> str:
        """Determine customer trust level based on behavior."""
        behavior = customer["behavior_type"]
        
        if behavior == "frequent" or (behavior == "regular" and customer["phone_verified"] and customer["email_verified"]):
            return "high_trust"
        elif behavior == "regular" or behavior == "occasional":
            return "medium_trust"
        else:
            return "low_trust"
    
    def _select_payment_method(self, customer_behavior: str, order_trust_level: str) -> str:
        """Select payment method based on customer behavior and trust."""
        if customer_behavior == "suspicious" or order_trust_level == "low_trust":
            # Suspicious customers prefer COD
            return random.choices(
                IndianDataConstants.PAYMENT_METHODS,
                weights=[0.1, 0.1, 0.1, 0.1, 0.6, 0.0]  # High COD preference
            )[0]
        elif customer_behavior == "frequent":
            # Frequent customers use digital payments
            return random.choices(
                IndianDataConstants.PAYMENT_METHODS,
                weights=[0.3, 0.2, 0.2, 0.15, 0.1, 0.05]  # Low COD preference
            )[0]
        else:
            # Regular distribution
            return random.choices(
                IndianDataConstants.PAYMENT_METHODS,
                weights=[0.25, 0.15, 0.15, 0.15, 0.25, 0.05]
            )[0]
    
    def _calculate_delivery_charges(self, subtotal: float, customer_behavior: str) -> float:
        """Calculate delivery charges based on order value and customer type."""
        if subtotal >= 999:  # Free delivery above ₹999
            return 0.0
        
        base_charge = 49.0
        
        if customer_behavior == "frequent":
            return max(0.0, base_charge - 20)  # Discount for frequent customers
        elif customer_behavior == "suspicious":
            return base_charge + 20  # Extra charge for risky customers
        else:
            return base_charge
    
    def _calculate_discount(self, subtotal: float, customer_behavior: str, order_trust_level: str) -> float:
        """Calculate discount amount."""
        base_discount_rate = 0.0
        
        if customer_behavior == "frequent":
            base_discount_rate = 0.1  # 10% for frequent customers
        elif order_trust_level == "low_trust":
            base_discount_rate = 0.2  # High discount for suspicious orders
        
        # Add random promotional discount
        if random.random() < 0.3:  # 30% chance of promotional discount
            base_discount_rate += random.uniform(0.05, 0.15)
        
        return round(subtotal * base_discount_rate, 2)
    
    def _generate_order_status_timeline(
        self, 
        order_trust_level: str, 
        order_timestamp: datetime
    ) -> Tuple[str, Dict[str, datetime]]:
        """Generate order status and timeline based on trust level."""
        timeline = {}
        
        if order_trust_level == "high_trust":
            # Normal, successful order flow
            confirmed_hours = random.uniform(0.5, 4)
            shipped_days = random.uniform(1, 3)
            delivered_days = random.uniform(2, 5)
            
            timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
            timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
            timeline["expected_delivery"] = order_timestamp + timedelta(days=delivered_days)
            timeline["actual_delivery"] = timeline["expected_delivery"] + timedelta(hours=random.uniform(-12, 12))
            
            status = "delivered"
            
        elif order_trust_level == "medium_trust":
            # Some delays or issues
            issue_type = random.choices(
                ["normal", "delayed", "returned"],
                weights=[0.7, 0.2, 0.1]
            )[0]
            
            if issue_type == "normal":
                confirmed_hours = random.uniform(1, 8)
                shipped_days = random.uniform(2, 5)
                delivered_days = random.uniform(4, 8)
                
                timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
                timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
                timeline["expected_delivery"] = order_timestamp + timedelta(days=delivered_days)
                timeline["actual_delivery"] = timeline["expected_delivery"] + timedelta(days=random.uniform(0, 2))
                
                status = "delivered"
                
            elif issue_type == "delayed":
                confirmed_hours = random.uniform(4, 24)
                shipped_days = random.uniform(3, 7)
                
                timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
                timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
                timeline["expected_delivery"] = order_timestamp + timedelta(days=random.uniform(5, 10))
                
                status = random.choice(["shipped", "out_for_delivery"])
                
            else:  # returned
                confirmed_hours = random.uniform(1, 8)
                shipped_days = random.uniform(2, 5)
                delivered_days = random.uniform(4, 8)
                
                timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
                timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
                timeline["expected_delivery"] = order_timestamp + timedelta(days=delivered_days)
                timeline["actual_delivery"] = timeline["expected_delivery"]
                
                status = "returned"
        
        else:  # low_trust
            # High chance of problems
            issue_type = random.choices(
                ["cancelled", "fraud", "returned", "delivered_late"],
                weights=[0.3, 0.2, 0.3, 0.2]
            )[0]
            
            if issue_type == "cancelled":
                status = "cancelled"
                # Order cancelled before shipping
                
            elif issue_type == "fraud":
                # Ghost delivery or other fraud
                confirmed_hours = random.uniform(1, 8)
                shipped_days = random.uniform(2, 5)
                delivered_days = random.uniform(4, 8)
                
                timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
                timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
                timeline["expected_delivery"] = order_timestamp + timedelta(days=delivered_days)
                timeline["actual_delivery"] = timeline["expected_delivery"]
                
                status = "delivered"  # Fake delivery
                
            elif issue_type == "returned":
                confirmed_hours = random.uniform(4, 24)
                shipped_days = random.uniform(3, 7)
                delivered_days = random.uniform(5, 10)
                
                timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
                timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
                timeline["expected_delivery"] = order_timestamp + timedelta(days=delivered_days)
                timeline["actual_delivery"] = timeline["expected_delivery"]
                
                status = "returned"
                
            else:  # delivered_late
                confirmed_hours = random.uniform(8, 48)
                shipped_days = random.uniform(5, 10)
                delivered_days = random.uniform(10, 20)
                
                timeline["confirmed"] = order_timestamp + timedelta(hours=confirmed_hours)
                timeline["shipped"] = order_timestamp + timedelta(days=shipped_days)
                timeline["expected_delivery"] = order_timestamp + timedelta(days=7)
                timeline["actual_delivery"] = order_timestamp + timedelta(days=delivered_days)
                
                status = "delivered"
        
        return status, timeline
    
    def _generate_address(self, customer: Dict[str, Any], is_billing: bool = False) -> Dict[str, Any]:
        """Generate delivery or billing address."""
        if is_billing and random.random() < 0.8:  # 80% same as delivery address
            address = {
                "name": customer["name"],
                "address_line1": customer["address_line1"],
                "address_line2": "",
                "city": customer["city"],
                "state": customer["state"],
                "postal_code": customer["postal_code"],
                "country": customer["country"],
                "phone": customer["phone"]
            }
        else:
            # Different address (gift or different billing)
            address = {
                "name": customer["name"] if not is_billing else f"{customer['name']} (Office)",
                "address_line1": f"{random.randint(1, 999)} {random.choice(['Street', 'Road', 'Lane', 'Colony'])}",
                "address_line2": random.choice(["", f"Near {random.choice(['Mall', 'Hospital', 'School', 'Temple'])}"]),
                "city": random.choice(IndianDataConstants.CITIES),
                "state": random.choice(IndianDataConstants.STATES),
                "postal_code": f"{random.randint(100000, 999999)}",
                "country": "India",
                "phone": customer["phone"]
            }
        
        return address
    
    def _determine_payment_status(self, payment_method: str, order_status: str) -> str:
        """Determine payment status based on method and order status."""
        if payment_method == "cod":
            if order_status == "delivered":
                return "completed"
            elif order_status in ["cancelled", "returned"]:
                return "not_required"
            else:
                return "pending"
        else:
            if order_status in ["cancelled", "returned"]:
                return random.choice(["refunded", "refund_pending"])
            else:
                return "completed"
    
    def _generate_special_instructions(self) -> str:
        """Generate special delivery instructions."""
        instructions = [
            "Call before delivery",
            "Leave at gate if not available",
            "Ring doorbell twice",
            "Deliver to security guard",
            "Office delivery - 9 AM to 6 PM only",
            "Handle with care - fragile item",
            "Gift wrap required",
            "Do not deliver on weekends"
        ]
        return random.choice(instructions)
    
    def _random_order_date(self) -> datetime:
        """Generate random order date with seasonal patterns."""
        # Weight towards recent dates (more recent orders)
        days_ago = int(np.random.exponential(30))  # Exponential distribution
        days_ago = min(days_ago, 365)  # Cap at 1 year
        
        order_date = datetime.now() - timedelta(days=days_ago)
        
        # Add some seasonality (more orders during festivals)
        if order_date.month in [10, 11, 12]:  # Festival season
            if random.random() < 0.3:  # 30% chance to adjust to festival dates
                # Add random hours during festival days
                order_date = order_date.replace(
                    hour=random.randint(10, 23),
                    minute=random.randint(0, 59)
                )
        
        return order_date
    
    def _generate_delivery_events(
        self, 
        order: Dict[str, Any], 
        order_trust_level: str
    ) -> List[Dict[str, Any]]:
        """Generate delivery tracking events for the order."""
        events = []
        
        if order["status"] == "cancelled":
            return events  # No delivery events for cancelled orders
        
        order_id = order["order_id"]
        
        # Base timeline from order
        confirmed_at = order.get("confirmed_at")
        shipped_at = order.get("shipped_at")
        delivered_at = order.get("delivered_at")
        
        if not confirmed_at:
            return events
        
        # Generate delivery partner
        delivery_partner = random.choice(IndianDataConstants.DELIVERY_PARTNERS)
        delivery_partner_id = f"dp_{delivery_partner.lower().replace(' ', '_')}"
        
        # Event 1: Order confirmed and picked up
        if shipped_at:
            pickup_event = {
                "event_id": f"{order_id}_event_01",
                "order_id": order_id,
                "event_type": "picked_up",
                "event_description": f"Order picked up from seller by {delivery_partner}",
                "location_lat": 12.9716 + random.uniform(-0.1, 0.1),
                "location_lon": 77.5946 + random.uniform(-0.1, 0.1),
                "location_address": "Seller warehouse, Bangalore",
                "delivery_partner_id": delivery_partner_id,
                "delivery_partner_name": delivery_partner,
                "customer_address_verified": True,
                "otp_verified": False,
                "photo_proof": random.choice([True, False]),
                "signature_required": False,
                "delivery_time_minutes": random.randint(15, 45),
                "distance_from_hub_km": random.uniform(2, 15),
                "weather_condition": random.choice(["clear", "cloudy", "rainy"]),
                "event_timestamp": shipped_at,
                "created_at": shipped_at
            }
            events.append(pickup_event)
        
        # Event 2: In transit
        if shipped_at and order["status"] not in ["cancelled"]:
            transit_time = shipped_at + timedelta(hours=random.uniform(2, 24))
            
            transit_event = {
                "event_id": f"{order_id}_event_02",
                "order_id": order_id,
                "event_type": "in_transit",
                "event_description": "Package in transit to delivery location",
                "location_lat": 12.9716 + random.uniform(-0.2, 0.2),
                "location_lon": 77.5946 + random.uniform(-0.2, 0.2),
                "location_address": "In transit",
                "delivery_partner_id": delivery_partner_id,
                "delivery_partner_name": delivery_partner,
                "customer_address_verified": False,
                "otp_verified": False,
                "photo_proof": False,
                "signature_required": False,
                "delivery_time_minutes": None,
                "distance_from_hub_km": random.uniform(10, 50),
                "weather_condition": random.choice(["clear", "cloudy", "rainy"]),
                "event_timestamp": transit_time,
                "created_at": transit_time
            }
            events.append(transit_event)
        
        # Event 3: Out for delivery
        if order["status"] in ["delivered", "out_for_delivery", "returned"]:
            delivery_attempt_time = (delivered_at or datetime.now()) - timedelta(hours=random.uniform(1, 8))
            
            out_for_delivery_event = {
                "event_id": f"{order_id}_event_03",
                "order_id": order_id,
                "event_type": "out_for_delivery",
                "event_description": "Out for delivery",
                "location_lat": 12.9716 + random.uniform(-0.05, 0.05),
                "location_lon": 77.5946 + random.uniform(-0.05, 0.05),
                "location_address": "Local delivery hub",
                "delivery_partner_id": delivery_partner_id,
                "delivery_partner_name": delivery_partner,
                "customer_address_verified": True,
                "otp_verified": False,
                "photo_proof": False,
                "signature_required": False,
                "delivery_time_minutes": random.randint(30, 120),
                "distance_from_hub_km": random.uniform(1, 10),
                "weather_condition": random.choice(["clear", "cloudy", "rainy"]),
                "event_timestamp": delivery_attempt_time,
                "created_at": delivery_attempt_time
            }
            events.append(out_for_delivery_event)
        
        # Event 4: Final delivery event
        if order["status"] == "delivered":
            # Generate delivery verification based on trust level
            if order_trust_level == "high_trust":
                otp_verified = True
                photo_proof = random.choice([True, True, False])
                address_verified = True
            elif order_trust_level == "medium_trust":
                otp_verified = random.choice([True, True, False])
                photo_proof = random.choice([True, False])
                address_verified = random.choice([True, True, False])
            else:  # low_trust - suspicious delivery
                otp_verified = random.choice([True, False, False])  # Often fake OTP
                photo_proof = random.choice([True, False, False])
                address_verified = random.choice([True, False, False])
            
            delivery_event = {
                "event_id": f"{order_id}_event_04",
                "order_id": order_id,
                "event_type": "delivered",
                "event_description": "Package delivered successfully" if order_trust_level != "low_trust" else "Package delivered",
                "location_lat": 12.9716 + random.uniform(-0.02, 0.02),
                "location_lon": 77.5946 + random.uniform(-0.02, 0.02),
                "location_address": "Customer address",
                "delivery_partner_id": delivery_partner_id,
                "delivery_partner_name": delivery_partner,
                "customer_address_verified": address_verified,
                "otp_verified": otp_verified,
                "photo_proof": photo_proof,
                "signature_required": random.choice([True, False]),
                "delivery_time_minutes": random.randint(5, 30),
                "distance_from_hub_km": 0,
                "weather_condition": random.choice(["clear", "cloudy", "rainy"]),
                "event_timestamp": delivered_at,
                "created_at": delivered_at
            }
            events.append(delivery_event)
            
        elif order["status"] == "returned":
            # Failed delivery event
            failed_event = {
                "event_id": f"{order_id}_event_04",
                "order_id": order_id,
                "event_type": "failed",
                "event_description": random.choice([
                    "Customer not available",
                    "Address not found",
                    "Customer refused delivery",
                    "Payment failed for COD"
                ]),
                "location_lat": 12.9716 + random.uniform(-0.02, 0.02),
                "location_lon": 77.5946 + random.uniform(-0.02, 0.02),
                "location_address": "Customer address",
                "delivery_partner_id": delivery_partner_id,
                "delivery_partner_name": delivery_partner,
                "customer_address_verified": False,
                "otp_verified": False,
                "photo_proof": False,
                "signature_required": False,
                "delivery_time_minutes": random.randint(5, 20),
                "distance_from_hub_km": 0,
                "weather_condition": random.choice(["clear", "cloudy", "rainy"]),
                "event_timestamp": delivered_at or datetime.now(),
                "created_at": delivered_at or datetime.now()
            }
            events.append(failed_event)
        
        return events


if __name__ == "__main__":
    # Test the generators
    config = DataGenerationConfig(
        num_customers=100,
        num_orders=500
    )
    
    # Generate customers
    customer_gen = CustomerGenerator(config)
    customers = customer_gen.generate_customers()
    
    print(f"Generated {len(customers)} customers")
    print("Sample customer:", json.dumps(customers[0], indent=2, default=str))
    
    # For testing orders, we need mock sellers and products
    mock_sellers = [{"seller_id": f"seller_{i:06d}", "trust_level": "high_trust"} for i in range(10)]
    mock_products = [{"product_id": f"prod_{i:08d}", "title": f"Product {i}", "price": 999.0, "trust_level": "high_trust", "seller_id": f"seller_{i%10:06d}"} for i in range(50)]
    
    # Generate orders
    order_gen = OrderGenerator(config)
    orders, order_items, delivery_events = order_gen.generate_orders(customers[:10], mock_sellers, mock_products)
    
    print(f"\nGenerated {len(orders)} orders with {len(order_items)} items and {len(delivery_events)} delivery events")
    print("Sample order:", json.dumps(orders[0], indent=2, default=str))