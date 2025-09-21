"""
Mock Data Generation Pipeline
=============================

Generates realistic Meesho-like data for demonstrating the Bharat Trust Engine.
Creates 10,000+ products, 1,000+ sellers, 50,000+ orders with realistic trust scenarios.
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
import json
import uuid
from dataclasses import dataclass
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Seed for reproducibility
np.random.seed(42)
random.seed(42)


@dataclass
class DataGenerationConfig:
    """Configuration for data generation."""
    num_sellers: int = 1000
    num_customers: int = 5000
    num_products: int = 10000
    num_orders: int = 50000
    start_date: datetime = datetime(2024, 1, 1)
    end_date: datetime = datetime(2024, 12, 31)
    
    # Trust distribution (percentage)
    high_trust_ratio: float = 0.6  # 60% high trust
    medium_trust_ratio: float = 0.25  # 25% medium trust
    low_trust_ratio: float = 0.15  # 15% low trust/fraudulent


class IndianDataConstants:
    """Constants for generating realistic Indian e-commerce data."""
    
    CITIES = [
        "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Kolkata",
        "Pune", "Ahmedabad", "Jaipur", "Surat", "Lucknow", "Kanpur",
        "Nagpur", "Indore", "Thane", "Bhopal", "Visakhapatnam", "Pimpri-Chinchwad",
        "Patna", "Vadodara", "Ghaziabad", "Ludhiana", "Agra", "Nashik",
        "Faridabad", "Meerut", "Rajkot", "Kalyan-Dombivali", "Vasai-Virar",
        "Varanasi", "Srinagar", "Dhanbad", "Jodhpur", "Amritsar", "Raipur",
        "Allahabad", "Coimbatore", "Jabalpur", "Gwalior", "Vijayawada"
    ]
    
    STATES = [
        "Maharashtra", "Karnataka", "Tamil Nadu", "Telangana", "Delhi",
        "West Bengal", "Gujarat", "Rajasthan", "Uttar Pradesh", "Madhya Pradesh",
        "Punjab", "Haryana", "Bihar", "Odisha", "Kerala", "Assam",
        "Jharkhand", "Chhattisgarh", "Uttarakhand", "Goa"
    ]
    
    PRODUCT_CATEGORIES = {
        "Fashion": {
            "subcategories": [
                "Men's Clothing", "Women's Clothing", "Kids' Clothing",
                "Footwear", "Accessories", "Ethnic Wear", "Western Wear"
            ],
            "brands": [
                "Roadster", "H&M", "Zara", "Uniqlo", "Allen Solly", "Van Heusen",
                "Levi's", "Nike", "Adidas", "Puma", "Biba", "W", "Global Desi"
            ]
        },
        "Electronics": {
            "subcategories": [
                "Smartphones", "Laptops", "Tablets", "Audio", "Cameras",
                "Smart Watches", "Gaming", "Accessories"
            ],
            "brands": [
                "Apple", "Samsung", "OnePlus", "Xiaomi", "Realme", "Vivo",
                "HP", "Dell", "Lenovo", "Asus", "Sony", "JBL", "boAt"
            ]
        },
        "Home & Kitchen": {
            "subcategories": [
                "Furniture", "Home Decor", "Kitchen Appliances", "Bedding",
                "Storage", "Cleaning", "Garden"
            ],
            "brands": [
                "IKEA", "Godrej", "Nilkamal", "Prestige", "Pigeon",
                "Bajaj", "Philips", "Havells", "Orient", "Crompton"
            ]
        },
        "Beauty": {
            "subcategories": [
                "Skincare", "Makeup", "Haircare", "Personal Care",
                "Fragrances", "Tools"
            ],
            "brands": [
                "Lakme", "Maybelline", "L'Oreal", "Himalaya", "Biotique",
                "Nykaa", "Sugar", "Plum", "Mamaearth", "The Body Shop"
            ]
        },
        "Sports & Fitness": {
            "subcategories": [
                "Sports Equipment", "Fitness Equipment", "Sportswear",
                "Outdoor", "Yoga", "Cycling"
            ],
            "brands": [
                "Nike", "Adidas", "Puma", "Reebok", "Decathlon", "Yonex",
                "Cosco", "Nivia", "Vector X", "Spalding"
            ]
        }
    }
    
    PAYMENT_METHODS = [
        "upi", "credit_card", "debit_card", "wallet", "cod", "bank_transfer"
    ]
    
    DELIVERY_PARTNERS = [
        "Delhivery", "Blue Dart", "DTDC", "Ecom Express", "Xpressbees",
        "Ekart", "Amazon Logistics", "Flipkart", "India Post", "FedEx"
    ]


class SellerGenerator:
    """Generates realistic seller data with varying trust levels."""
    
    def __init__(self, config: DataGenerationConfig):
        self.config = config
        self.indian_names = self._load_indian_names()
        
    def _load_indian_names(self) -> List[str]:
        """Generate common Indian names for sellers."""
        first_names = [
            "Rahul", "Priya", "Amit", "Sneha", "Raj", "Pooja", "Vikram", "Neha",
            "Arjun", "Kavya", "Rohit", "Divya", "Akash", "Riya", "Karan", "Anjali",
            "Siddharth", "Meera", "Varun", "Shreya", "Nikhil", "Tanya", "Aditya", "Nisha",
            "Manish", "Richa", "Suresh", "Deepika", "Ravi", "Sunita", "Ashok", "Rekha"
        ]
        
        last_names = [
            "Sharma", "Patel", "Singh", "Kumar", "Shah", "Gupta", "Jain", "Agarwal",
            "Bansal", "Mittal", "Goyal", "Joshi", "Mehta", "Sinha", "Verma", "Yadav",
            "Reddy", "Nair", "Pillai", "Iyer", "Menon", "Bhat", "Rao", "Krishnan"
        ]
        
        names = []
        for first in first_names:
            for last in last_names[:8]:  # Limit combinations
                names.append(f"{first} {last}")
        
        return names
    
    def generate_sellers(self) -> List[Dict[str, Any]]:
        """Generate seller data with realistic trust profiles."""
        sellers = []
        
        # Calculate distribution
        num_high_trust = int(self.config.num_sellers * self.config.high_trust_ratio)
        num_medium_trust = int(self.config.num_sellers * self.config.medium_trust_ratio)
        num_low_trust = self.config.num_sellers - num_high_trust - num_medium_trust
        
        logger.info(f"Generating {num_high_trust} high trust, {num_medium_trust} medium trust, {num_low_trust} low trust sellers")
        
        # Generate high trust sellers
        for i in range(num_high_trust):
            seller = self._generate_seller("high_trust", i)
            sellers.append(seller)
        
        # Generate medium trust sellers
        for i in range(num_medium_trust):
            seller = self._generate_seller("medium_trust", num_high_trust + i)
            sellers.append(seller)
        
        # Generate low trust sellers
        for i in range(num_low_trust):
            seller = self._generate_seller("low_trust", num_high_trust + num_medium_trust + i)
            sellers.append(seller)
        
        return sellers
    
    def _generate_seller(self, trust_level: str, index: int) -> Dict[str, Any]:
        """Generate individual seller with specific trust characteristics."""
        seller_id = f"seller_{index + 1:06d}"
        
        # Basic info
        name = random.choice(self.indian_names)
        city = random.choice(IndianDataConstants.CITIES)
        state = random.choice(IndianDataConstants.STATES)
        
        # Trust-based characteristics
        if trust_level == "high_trust":
            category = random.choices(
                ["enterprise", "brand_authorized", "small_business"],
                weights=[0.4, 0.3, 0.3]
            )[0]
            is_verified = random.choice([True, True, True, False])  # 75% verified
            has_warranty = random.choice([True, True, False])  # 67% warranty
            return_policy_days = random.choice([15, 30, 30, 45])
            response_time_hours = random.uniform(0.5, 6.0)
            
        elif trust_level == "medium_trust":
            category = random.choices(
                ["small_business", "individual", "enterprise"],
                weights=[0.5, 0.4, 0.1]
            )[0]
            is_verified = random.choice([True, False])  # 50% verified
            has_warranty = random.choice([True, False, False])  # 33% warranty
            return_policy_days = random.choice([7, 15, 15, 30])
            response_time_hours = random.uniform(2.0, 24.0)
            
        else:  # low_trust
            category = random.choices(
                ["individual", "small_business"],
                weights=[0.8, 0.2]
            )[0]
            is_verified = random.choice([True, False, False, False])  # 25% verified
            has_warranty = False
            return_policy_days = random.choice([0, 7, 7])
            response_time_hours = random.uniform(12.0, 72.0)
        
        # Generate business name
        business_name = self._generate_business_name(name, category)
        
        # Create seller data
        seller = {
            "seller_id": seller_id,
            "name": name,
            "email": f"{seller_id}@{business_name.lower().replace(' ', '').replace('&', 'and')}.com",
            "phone": f"+91{random.randint(7000000000, 9999999999)}",
            "business_name": business_name,
            "category": category,
            "address_line1": f"{random.randint(1, 999)} {random.choice(['Street', 'Road', 'Lane', 'Avenue'])}",
            "city": city,
            "state": state,
            "country": "India",
            "postal_code": f"{random.randint(100000, 999999)}",
            "is_verified": is_verified,
            "verification_date": self._random_date() if is_verified else None,
            "has_gst_number": category in ["enterprise", "brand_authorized"] or random.choice([True, False]),
            "gst_number": f"{random.randint(10, 99)}AAAAA{random.randint(1000, 9999)}A1Z{random.randint(10, 99)}" if category != "individual" else None,
            "has_warranty": has_warranty,
            "return_policy_days": return_policy_days,
            "response_time_hours": round(response_time_hours, 1),
            "created_at": self._random_date(30, 365),  # Been on platform 1-12 months
            "trust_level": trust_level  # For generation reference
        }
        
        return seller
    
    def _generate_business_name(self, owner_name: str, category: str) -> str:
        """Generate realistic business names."""
        if category == "individual":
            return f"{owner_name.split()[0]}'s Store"
        
        prefixes = ["Royal", "Premium", "Global", "Super", "Mega", "Elite", "Prime", "Star"]
        suffixes = ["Enterprises", "Trading", "Store", "Mart", "Hub", "Center", "Palace", "Emporium"]
        
        if category == "enterprise":
            return f"{random.choice(prefixes)} {random.choice(suffixes)}"
        elif category == "brand_authorized":
            return f"Authorized {random.choice(['Retailer', 'Store', 'Dealer'])}"
        else:  # small_business
            return f"{owner_name.split()[0]} {random.choice(suffixes)}"
    
    def _random_date(self, min_days_ago: int = 1, max_days_ago: int = 365) -> datetime:
        """Generate random date within range."""
        days_ago = random.randint(min_days_ago, max_days_ago)
        return datetime.now() - timedelta(days=days_ago)


class ProductGenerator:
    """Generates realistic product data with varying quality levels."""
    
    def __init__(self, config: DataGenerationConfig):
        self.config = config
        
    def generate_products(self, sellers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate product catalog with trust-based quality distribution."""
        products = []
        products_per_seller = self.config.num_products // len(sellers)
        
        logger.info(f"Generating {self.config.num_products} products for {len(sellers)} sellers")
        
        for seller in sellers:
            seller_products = self._generate_seller_products(seller, products_per_seller)
            products.extend(seller_products)
        
        # Generate remaining products for high-trust sellers
        remaining = self.config.num_products - len(products)
        if remaining > 0:
            high_trust_sellers = [s for s in sellers if s["trust_level"] == "high_trust"]
            for i in range(remaining):
                seller = random.choice(high_trust_sellers)
                product = self._generate_product(seller, len(products) + i + 1)
                products.append(product)
        
        return products
    
    def _generate_seller_products(self, seller: Dict[str, Any], count: int) -> List[Dict[str, Any]]:
        """Generate products for a specific seller."""
        products = []
        trust_level = seller["trust_level"]
        
        for i in range(count):
            product = self._generate_product(seller, len(products) + i + 1)
            products.append(product)
        
        return products
    
    def _generate_product(self, seller: Dict[str, Any], index: int) -> Dict[str, Any]:
        """Generate individual product with quality based on seller trust."""
        product_id = f"prod_{index:08d}"
        trust_level = seller["trust_level"]
        
        # Select category and subcategory
        category = random.choice(list(IndianDataConstants.PRODUCT_CATEGORIES.keys()))
        subcategory = random.choice(IndianDataConstants.PRODUCT_CATEGORIES[category]["subcategories"])
        brand = random.choice(IndianDataConstants.PRODUCT_CATEGORIES[category]["brands"])
        
        # Generate title and description based on trust level
        title, description = self._generate_product_content(category, subcategory, brand, trust_level)
        
        # Generate pricing based on category and trust level
        base_price = self._get_base_price(category, subcategory)
        price, original_price, discount = self._generate_pricing(base_price, trust_level)
        
        # Generate other attributes
        product = {
            "product_id": product_id,
            "title": title,
            "description": description,
            "short_description": description[:200] + "..." if len(description) > 200 else description,
            "category": category,
            "subcategory": subcategory,
            "brand": brand,
            "price": price,
            "original_price": original_price,
            "discount_percentage": discount,
            "stock_quantity": self._generate_stock(trust_level),
            "min_order_quantity": 1,
            "max_order_quantity": random.choice([None, 5, 10, 20]),
            "weight_grams": random.randint(50, 5000),
            "color": random.choice(["Black", "White", "Blue", "Red", "Green", "Pink", "Gray", "Brown"]),
            "size": random.choice(["XS", "S", "M", "L", "XL", "XXL", "Free Size"]) if category == "Fashion" else None,
            "primary_image_url": f"https://images.meesho.com/products/{product_id}/main.jpg",
            "additional_images_json": [
                f"https://images.meesho.com/products/{product_id}/alt1.jpg",
                f"https://images.meesho.com/products/{product_id}/alt2.jpg"
            ],
            "tags_json": self._generate_tags(category, subcategory, brand),
            "is_active": True,
            "is_featured": trust_level == "high_trust" and random.random() < 0.1,
            "seller_id": seller["seller_id"],
            "created_at": self._random_date(1, 180),
            "trust_level": trust_level  # For generation reference
        }
        
        return product
    
    def _generate_product_content(self, category: str, subcategory: str, brand: str, trust_level: str) -> Tuple[str, str]:
        """Generate product title and description based on trust level."""
        
        if trust_level == "high_trust":
            # Professional, detailed content
            title = f"{brand} {subcategory} - Premium Quality with Warranty"
            description = f"""
🌟 Premium {brand} {subcategory} 🌟

✅ 100% Authentic & Original Product
✅ Premium Quality Materials
✅ Fast Delivery Pan India
✅ Easy Returns & Exchange
✅ Customer Support Available

Product Features:
• High-quality construction and materials
• Durable and long-lasting design
• Available in multiple colors and sizes
• Perfect for daily use and special occasions
• Excellent value for money

Brand Information:
{brand} is a trusted name in {category} with millions of satisfied customers worldwide. 
We ensure all products meet strict quality standards before shipping.

Shipping & Returns:
• Free shipping on all orders
• 7-15 days easy return policy
• Secure packaging to prevent damage
• Real-time tracking available

Customer Satisfaction Guaranteed! 
Order now and experience the {brand} difference.

#Authentic #Premium #Quality #{brand} #{category}
            """.strip()
            
        elif trust_level == "medium_trust":
            # Moderate quality content
            title = f"{brand} {subcategory} - Good Quality"
            description = f"""
{brand} {subcategory} available now!

Product Details:
- Good quality {subcategory}
- Available in different colors
- Suitable for regular use
- Value for money product

Features:
• Made with quality materials
• Good finishing
• Standard size available
• Easy to use and maintain

Delivery: 3-7 days
Returns: 7 days return policy
Payment: All payment methods accepted

Buy now at best price!
            """.strip()
            
        else:  # low_trust
            # Poor quality, suspicious content
            titles = [
                f"cheap {subcategory} very good",
                f"{subcategory} best quality low price",
                f"original {brand} copy best deal",
                f"{subcategory} wholesale price direct"
            ]
            title = random.choice(titles)
            
            descriptions = [
                f"very good {subcategory} best quality. cheap price fast delivery. buy now limited stock.",
                f"original {brand} {subcategory} wholesale rate. direct from factory. no return no exchange.",
                f"best {subcategory} in market. guaranteed quality. order fast stock limited.",
                f"{subcategory} good quality material. best price assured. quick delivery available."
            ]
            description = random.choice(descriptions)
        
        return title, description
    
    def _get_base_price(self, category: str, subcategory: str) -> float:
        """Get base price for product category."""
        price_ranges = {
            "Fashion": {
                "Men's Clothing": (299, 2999),
                "Women's Clothing": (199, 3999),
                "Kids' Clothing": (149, 1999),
                "Footwear": (399, 4999),
                "Accessories": (99, 1999),
                "Ethnic Wear": (499, 5999),
                "Western Wear": (399, 3999)
            },
            "Electronics": {
                "Smartphones": (5999, 99999),
                "Laptops": (25999, 199999),
                "Tablets": (8999, 79999),
                "Audio": (299, 19999),
                "Cameras": (3999, 149999),
                "Smart Watches": (1299, 49999),
                "Gaming": (499, 69999),
                "Accessories": (99, 9999)
            },
            "Home & Kitchen": {
                "Furniture": (999, 49999),
                "Home Decor": (199, 9999),
                "Kitchen Appliances": (399, 29999),
                "Bedding": (299, 7999),
                "Storage": (199, 4999),
                "Cleaning": (99, 1999),
                "Garden": (149, 9999)
            },
            "Beauty": {
                "Skincare": (99, 2999),
                "Makeup": (149, 4999),
                "Haircare": (199, 1999),
                "Personal Care": (49, 1499),
                "Fragrances": (299, 9999),
                "Tools": (99, 2999)
            },
            "Sports & Fitness": {
                "Sports Equipment": (299, 19999),
                "Fitness Equipment": (499, 49999),
                "Sportswear": (199, 4999),
                "Outdoor": (399, 14999),
                "Yoga": (149, 3999),
                "Cycling": (1999, 99999)
            }
        }
        
        min_price, max_price = price_ranges.get(category, {}).get(subcategory, (199, 2999))
        return random.uniform(min_price, max_price)
    
    def _generate_pricing(self, base_price: float, trust_level: str) -> Tuple[float, float, float]:
        """Generate pricing with discount based on trust level."""
        if trust_level == "high_trust":
            # Moderate discounts, premium pricing
            discount = random.uniform(0, 25)
            original_price = base_price
            price = round(original_price * (1 - discount/100), 2)
            
        elif trust_level == "medium_trust":
            # Higher discounts to attract customers
            discount = random.uniform(10, 40)
            original_price = base_price
            price = round(original_price * (1 - discount/100), 2)
            
        else:  # low_trust
            # Extremely high discounts, suspicious pricing
            discount = random.uniform(50, 80)
            original_price = base_price
            price = round(original_price * (1 - discount/100), 2)
        
        return price, original_price, round(discount, 1)
    
    def _generate_stock(self, trust_level: str) -> int:
        """Generate stock quantity based on seller trust."""
        if trust_level == "high_trust":
            return random.randint(50, 1000)
        elif trust_level == "medium_trust":
            return random.randint(10, 200)
        else:
            return random.randint(1, 50)
    
    def _generate_tags(self, category: str, subcategory: str, brand: str) -> List[str]:
        """Generate search tags for products."""
        tags = [category.lower(), subcategory.lower(), brand.lower()]
        
        common_tags = ["india", "quality", "trendy", "latest", "best", "new"]
        tags.extend(random.sample(common_tags, 2))
        
        return tags
    
    def _random_date(self, min_days_ago: int = 1, max_days_ago: int = 365) -> datetime:
        """Generate random date within range."""
        days_ago = random.randint(min_days_ago, max_days_ago)
        return datetime.now() - timedelta(days=days_ago)


if __name__ == "__main__":
    # Test the generators
    config = DataGenerationConfig(
        num_sellers=10,
        num_products=50
    )
    
    # Generate sellers
    seller_gen = SellerGenerator(config)
    sellers = seller_gen.generate_sellers()
    
    print(f"Generated {len(sellers)} sellers")
    print("Sample seller:", json.dumps(sellers[0], indent=2, default=str))
    
    # Generate products
    product_gen = ProductGenerator(config)
    products = product_gen.generate_products(sellers)
    
    print(f"\nGenerated {len(products)} products")
    print("Sample product:", json.dumps(products[0], indent=2, default=str))