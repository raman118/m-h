"""
End-to-End Integration Tests
Testing complete user journeys through the Bharat Trust Engine
"""

import pytest
import time
from tests.conftest import SAMPLE_PRODUCT, SAMPLE_SELLER, SAMPLE_ORDER

class TestEndToEndIntegration:
    """Test complete user workflows"""
    
    def test_complete_trust_scoring_journey(self, trust_client, dashboard_client):
        """Test complete journey from product submission to seller insights"""
        
        # Step 1: Calculate trust score for a new product
        response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
        assert response.status_code == 200
        
        trust_data = response.json()
        trust_score = trust_data["trust_score"]
        assert 0 <= trust_score <= 100
        
        # Step 2: Get seller analytics (should include this product)
        seller_id = SAMPLE_PRODUCT["seller_id"]
        response = dashboard_client.get(f"/seller/{seller_id}/analytics")
        assert response.status_code == 200
        
        analytics_data = response.json()
        assert "trust_score" in analytics_data
        
        # Step 3: Get recommendations for improvement
        response = dashboard_client.get(f"/seller/{seller_id}/recommendations")
        assert response.status_code == 200
        
        recommendations = response.json()
        assert "recommendations" in recommendations
        assert len(recommendations["recommendations"]) > 0
    
    def test_fraud_detection_to_seller_alert_flow(self, trust_client, dashboard_client):
        """Test fraud detection triggering seller alerts"""
        
        # Step 1: Submit suspicious order for fraud detection
        suspicious_order = {
            **SAMPLE_ORDER,
            "order_value": 50000,  # Unusually high value
            "payment_method": "COD",
            "delivery_address": "Remote Area, Unknown State"
        }
        
        response = trust_client.post("/fraud-detection", json=suspicious_order)
        assert response.status_code == 200
        
        fraud_data = response.json()
        assert "fraud_score" in fraud_data
        assert "risk_level" in fraud_data
        
        # Step 2: Check if seller gets fraud alert
        seller_id = suspicious_order["seller_id"]
        response = dashboard_client.get(f"/seller/{seller_id}/fraud-alerts")
        assert response.status_code == 200
        
        alerts_data = response.json()
        assert "alerts" in alerts_data
        # Note: In real system, this would check for new alerts
    
    def test_batch_processing_workflow(self, trust_client, dashboard_client):
        """Test batch processing and analytics update workflow"""
        
        # Step 1: Process multiple products in batch
        products = [
            {**SAMPLE_PRODUCT, "product_id": f"BATCH_{i:03d}"}
            for i in range(1, 6)
        ]
        
        response = trust_client.post("/trust-score/batch", json={"products": products})
        assert response.status_code == 200
        
        batch_data = response.json()
        assert "results" in batch_data
        assert len(batch_data["results"]) == 5
        
        # Step 2: Verify analytics reflect batch processing
        seller_id = SAMPLE_PRODUCT["seller_id"]
        response = dashboard_client.get(f"/seller/{seller_id}/products")
        assert response.status_code == 200
        
        products_data = response.json()
        assert "products" in products_data
    
    def test_performance_under_load(self, trust_client, dashboard_client):
        """Test system performance under simulated load"""
        import concurrent.futures
        
        def make_trust_request():
            start_time = time.time()
            response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
            end_time = time.time()
            return response.status_code, (end_time - start_time) * 1000
        
        def make_dashboard_request():
            start_time = time.time()
            response = dashboard_client.get("/seller/SELLER_001/analytics")
            end_time = time.time()
            return response.status_code, (end_time - start_time) * 1000
        
        # Simulate 20 concurrent requests (10 trust, 10 dashboard)
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            trust_futures = [executor.submit(make_trust_request) for _ in range(10)]
            dashboard_futures = [executor.submit(make_dashboard_request) for _ in range(10)]
            
            trust_results = [future.result() for future in concurrent.futures.as_completed(trust_futures)]
            dashboard_results = [future.result() for future in concurrent.futures.as_completed(dashboard_futures)]
        
        # Verify all requests completed successfully within time limits
        for status_code, response_time in trust_results:
            assert status_code == 200
            assert response_time < 300  # Slightly higher limit under load
        
        for status_code, response_time in dashboard_results:
            assert status_code == 200
            assert response_time < 600  # Dashboard can be slower under load

class TestRealWorldScenarios:
    """Test realistic business scenarios"""
    
    def test_new_seller_onboarding(self, trust_client, dashboard_client):
        """Test new seller onboarding workflow"""
        
        # New seller with minimal data
        new_seller_product = {
            "product_id": "NEW_001",
            "title": "Basic Electronics Item",
            "description": "Simple product description",
            "category": "Electronics",
            "price": 500.0,
            "seller_id": "NEW_SELLER_001",
            "images": ["basic_image.jpg"]
        }
        
        # Step 1: Get initial trust score
        response = trust_client.post("/trust-score", json=new_seller_product)
        assert response.status_code == 200
        
        initial_data = response.json()
        initial_score = initial_data["trust_score"]
        
        # Step 2: Get recommendations for new seller
        response = dashboard_client.get("/seller/NEW_SELLER_001/recommendations")
        assert response.status_code == 200
        
        recommendations = response.json()
        assert "recommendations" in recommendations
        
        # New sellers should get specific onboarding recommendations
        rec_text = str(recommendations)
        assert any(keyword in rec_text.lower() for keyword in 
                  ["image", "description", "quality", "improve"])
    
    def test_high_trust_seller_optimization(self, trust_client, dashboard_client):
        """Test optimization recommendations for high-trust sellers"""
        
        # High-quality product from established seller
        premium_product = {
            "product_id": "PREMIUM_001",
            "title": "Premium Brand Wireless Bluetooth Headphones with Active Noise Cancellation",
            "description": """
            Professional-grade wireless headphones featuring:
            - Active Noise Cancellation (ANC) technology
            - 30-hour battery life with quick charge
            - Premium leather ear cushions for comfort
            - Bluetooth 5.0 connectivity with aptX codec
            - Compatible with iOS, Android, and all Bluetooth devices
            - 1-year manufacturer warranty included
            - Free shipping and 30-day return policy
            """,
            "category": "Electronics",
            "price": 4999.0,
            "seller_id": "PREMIUM_SELLER_001",
            "images": [
                "premium_front.jpg", "premium_side.jpg", 
                "premium_accessories.jpg", "premium_packaging.jpg"
            ]
        }
        
        response = trust_client.post("/trust-score", json=premium_product)
        assert response.status_code == 200
        
        trust_data = response.json()
        trust_score = trust_data["trust_score"]
        
        # Premium products should score high
        assert trust_score >= 75
        
        # Get optimization recommendations
        response = dashboard_client.get("/seller/PREMIUM_SELLER_001/recommendations")
        assert response.status_code == 200
        
        recommendations = response.json()
        # High-trust sellers should get advanced optimization tips
        assert "recommendations" in recommendations
    
    def test_suspicious_activity_detection(self, trust_client):
        """Test detection of suspicious activities"""
        
        suspicious_scenarios = [
            {
                **SAMPLE_ORDER,
                "order_id": "FRAUD_001",
                "order_value": 100000,  # Extremely high value
                "payment_method": "COD"
            },
            {
                **SAMPLE_ORDER,
                "order_id": "FRAUD_002", 
                "delivery_address": "Fake Address, Unknown City, Invalid State",
                "customer_id": "SUSPICIOUS_CUSTOMER"
            },
            {
                **SAMPLE_ORDER,
                "order_id": "FRAUD_003",
                "quantity": 100,  # Bulk order
                "payment_method": "Unknown"
            }
        ]
        
        for scenario in suspicious_scenarios:
            response = trust_client.post("/fraud-detection", json=scenario)
            assert response.status_code == 200
            
            fraud_data = response.json()
            fraud_score = fraud_data["fraud_score"]
            risk_level = fraud_data["risk_level"]
            
            # Suspicious scenarios should be flagged
            assert fraud_score > 30  # Some level of suspicion
            assert risk_level in ["medium", "high"]

class TestDataConsistency:
    """Test data consistency across different endpoints"""
    
    def test_trust_score_consistency(self, trust_client, dashboard_client):
        """Test trust score consistency between APIs"""
        
        # Get trust score from trust API
        response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
        assert response.status_code == 200
        trust_api_score = response.json()["trust_score"]
        
        # Get trust score from dashboard API
        seller_id = SAMPLE_PRODUCT["seller_id"]
        response = dashboard_client.get(f"/seller/{seller_id}/analytics")
        assert response.status_code == 200
        dashboard_score = response.json()["trust_score"]
        
        # Scores should be consistent (within reasonable tolerance)
        # Note: In real system, there might be slight differences due to caching
        score_difference = abs(trust_api_score - dashboard_score)
        assert score_difference <= 5  # Allow 5-point tolerance
    
    def test_category_data_consistency(self, dashboard_client):
        """Test category benchmark data consistency"""
        
        categories = ["Electronics", "Fashion", "Home & Kitchen"]
        
        for category in categories:
            response = dashboard_client.get(f"/benchmarks/{category}")
            assert response.status_code == 200
            
            data = response.json()
            avg_score = data["avg_trust_score"]
            top_threshold = data["top_10_percent_threshold"]
            
            # Logical consistency checks
            assert 0 <= avg_score <= 100
            assert avg_score <= top_threshold  # Top 10% should be higher than average
            assert top_threshold <= 100