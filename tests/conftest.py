"""
FastAPI Test Configuration and Utilities
"""

import pytest
import asyncio
from httpx import AsyncClient
from fastapi.testclient import TestClient
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.api.trust_api import app as trust_app
from backend.api.seller_dashboard_api import app as dashboard_app

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def trust_client():
    """Create test client for Trust API"""
    return TestClient(trust_app)

@pytest.fixture
def dashboard_client():
    """Create test client for Seller Dashboard API"""
    return TestClient(dashboard_app)

@pytest.fixture
async def async_trust_client():
    """Create async test client for Trust API"""
    async with AsyncClient(app=trust_app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def async_dashboard_client():
    """Create async test client for Dashboard API"""
    async with AsyncClient(app=dashboard_app, base_url="http://test") as client:
        yield client

# Sample test data
SAMPLE_PRODUCT = {
    "product_id": "TEST_001",
    "title": "Premium Wireless Bluetooth Headphones",
    "description": "High-quality wireless headphones with noise cancellation, 30-hour battery life, and premium sound quality. Compatible with all devices.",
    "category": "Electronics",
    "price": 2999.0,
    "seller_id": "SELLER_001",
    "images": ["image1.jpg", "image2.jpg"]
}

SAMPLE_SELLER = {
    "seller_id": "SELLER_001", 
    "name": "Tech Paradise",
    "location": "Mumbai, Maharashtra",
    "category": "Electronics",
    "registration_date": "2023-01-15"
}

SAMPLE_ORDER = {
    "order_id": "ORD_001",
    "product_id": "TEST_001",
    "customer_id": "CUST_001",
    "seller_id": "SELLER_001",
    "quantity": 1,
    "price": 2999.0,
    "delivery_address": "Mumbai, Maharashtra",
    "payment_method": "UPI"
}