"""
Trust API Integration Tests
Testing core trust scoring functionality
"""

import pytest
import json
from tests.conftest import SAMPLE_PRODUCT, SAMPLE_SELLER

class TestTrustAPI:
    """Test suite for Trust Scoring API endpoints"""
    
    def test_health_check(self, trust_client):
        """Test API health endpoint"""
        response = trust_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "trust_engine" in data["services"]
    
    def test_trust_score_calculation(self, trust_client):
        """Test real-time trust score calculation"""
        response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
        assert response.status_code == 200
        
        data = response.json()
        assert "trust_score" in data
        assert 0 <= data["trust_score"] <= 100
        assert "confidence" in data
        assert "components" in data
        
        # Verify component breakdown
        components = data["components"]
        assert "text_features" in components
        assert "image_features" in components  
        assert "seller_behavior" in components
        
        # Verify explainability
        assert "shap_values" in data
        assert len(data["shap_values"]) > 0
    
    def test_trust_score_validation(self, trust_client):
        """Test input validation for trust score endpoint"""
        # Test missing required fields
        invalid_product = {"title": "Test Product"}
        response = trust_client.post("/trust-score", json=invalid_product)
        assert response.status_code == 422  # Validation error
        
        # Test empty product
        response = trust_client.post("/trust-score", json={})
        assert response.status_code == 422
    
    def test_batch_trust_scoring(self, trust_client):
        """Test batch processing endpoint"""
        products = [SAMPLE_PRODUCT, {**SAMPLE_PRODUCT, "product_id": "TEST_002"}]
        
        response = trust_client.post("/trust-score/batch", json={"products": products})
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        assert len(data["results"]) == 2
        
        for result in data["results"]:
            assert "product_id" in result
            assert "trust_score" in result
            assert 0 <= result["trust_score"] <= 100
    
    def test_fraud_detection(self, trust_client):
        """Test fraud detection endpoint"""
        order_data = {
            "order_id": "ORD_001",
            "product_id": "TEST_001", 
            "customer_id": "CUST_001",
            "seller_id": "SELLER_001",
            "delivery_address": "Mumbai, Maharashtra",
            "payment_method": "UPI",
            "order_value": 2999.0
        }
        
        response = trust_client.post("/fraud-detection", json=order_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "fraud_score" in data
        assert "risk_level" in data
        assert data["risk_level"] in ["low", "medium", "high"]
        assert "recommendations" in data
    
    def test_performance_requirements(self, trust_client):
        """Test API response time requirements"""
        import time
        
        start_time = time.time()
        response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        assert response.status_code == 200
        assert response_time < 200  # Must respond in <200ms
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, async_trust_client):
        """Test handling concurrent requests"""
        import asyncio
        
        # Create 10 concurrent requests
        tasks = []
        for i in range(10):
            product = {**SAMPLE_PRODUCT, "product_id": f"TEST_{i:03d}"}
            task = async_trust_client.post("/trust-score", json=product)
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        
        # All requests should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert "trust_score" in data

class TestTrustAPIEdgeCases:
    """Test edge cases and error handling"""
    
    def test_malicious_input_handling(self, trust_client):
        """Test handling of potentially malicious inputs"""
        malicious_inputs = [
            {"title": "A" * 10000},  # Very long title
            {"description": "<script>alert('xss')</script>"},  # XSS attempt
            {"price": -1000},  # Negative price
            {"seller_id": "'; DROP TABLE products; --"},  # SQL injection attempt
        ]
        
        for malicious_input in malicious_inputs:
            response = trust_client.post("/trust-score", json=malicious_input)
            # Should either validate and reject (422) or handle safely (200)
            assert response.status_code in [200, 422]
    
    def test_unicode_handling(self, trust_client):
        """Test handling of Unicode characters"""
        unicode_product = {
            **SAMPLE_PRODUCT,
            "title": "प्रीमियम वायरलेस हेडफोन्स 🎧",
            "description": "उच्च गुणवत्ता वाले वायरलेस हेडफोन्स। हिंदी में विवरण।"
        }
        
        response = trust_client.post("/trust-score", json=unicode_product)
        assert response.status_code == 200
        
        data = response.json()
        assert "trust_score" in data
    
    def test_empty_and_null_values(self, trust_client):
        """Test handling of empty and null values"""
        edge_cases = [
            {**SAMPLE_PRODUCT, "title": ""},
            {**SAMPLE_PRODUCT, "description": ""},
            {**SAMPLE_PRODUCT, "images": []},
        ]
        
        for case in edge_cases:
            response = trust_client.post("/trust-score", json=case)
            # Should handle gracefully
            assert response.status_code in [200, 422]