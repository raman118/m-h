"""
Performance and Load Testing for Bharat Trust Engine
Testing system performance under various load conditions
"""

import pytest
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from tests.conftest import SAMPLE_PRODUCT, SAMPLE_ORDER

class TestPerformanceRequirements:
    """Test core performance requirements for hackathon demo"""
    
    def test_trust_score_latency_requirement(self, trust_client):
        """Test <200ms latency requirement for trust scoring"""
        
        latencies = []
        
        # Test 10 consecutive requests
        for _ in range(10):
            start_time = time.time()
            response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
            end_time = time.time()
            
            latency = (end_time - start_time) * 1000  # Convert to milliseconds
            latencies.append(latency)
            
            assert response.status_code == 200
            assert latency < 200  # Core requirement: <200ms
        
        # Calculate statistics
        avg_latency = statistics.mean(latencies)
        p95_latency = statistics.quantiles(latencies, n=20)[18]  # 95th percentile
        
        print(f"Average latency: {avg_latency:.2f}ms")
        print(f"95th percentile latency: {p95_latency:.2f}ms")
        
        # Performance assertions
        assert avg_latency < 150  # Average should be well below limit
        assert p95_latency < 200  # 95% of requests should be under 200ms
    
    def test_fraud_detection_latency(self, trust_client):
        """Test fraud detection response time"""
        
        latencies = []
        
        for _ in range(5):
            start_time = time.time()
            response = trust_client.post("/fraud-detection", json=SAMPLE_ORDER)
            end_time = time.time()
            
            latency = (end_time - start_time) * 1000
            latencies.append(latency)
            
            assert response.status_code == 200
            assert latency < 500  # Fraud detection can be slightly slower
        
        avg_latency = statistics.mean(latencies)
        assert avg_latency < 300
    
    def test_dashboard_analytics_latency(self, dashboard_client):
        """Test dashboard analytics response time"""
        
        seller_id = "SELLER_001"
        latencies = []
        
        for _ in range(5):
            start_time = time.time()
            response = dashboard_client.get(f"/seller/{seller_id}/analytics")
            end_time = time.time()
            
            latency = (end_time - start_time) * 1000
            latencies.append(latency)
            
            assert response.status_code == 200
            assert latency < 800  # Analytics can be slower due to complexity
        
        avg_latency = statistics.mean(latencies)
        assert avg_latency < 500

class TestConcurrencyAndLoad:
    """Test system behavior under concurrent load"""
    
    def test_concurrent_trust_scoring(self, trust_client):
        """Test concurrent trust score requests"""
        
        def make_trust_request(request_id):
            product = {**SAMPLE_PRODUCT, "product_id": f"LOAD_TEST_{request_id}"}
            start_time = time.time()
            response = trust_client.post("/trust-score", json=product)
            end_time = time.time()
            
            return {
                "request_id": request_id,
                "status_code": response.status_code,
                "latency": (end_time - start_time) * 1000,
                "success": response.status_code == 200
            }
        
        # Test with 20 concurrent requests
        num_requests = 20
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [
                executor.submit(make_trust_request, i) 
                for i in range(num_requests)
            ]
            results = [future.result() for future in as_completed(futures)]
        
        end_time = time.time()
        total_time = (end_time - start_time) * 1000
        
        # Analyze results
        successful_requests = [r for r in results if r["success"]]
        latencies = [r["latency"] for r in successful_requests]
        
        success_rate = len(successful_requests) / num_requests
        avg_latency = statistics.mean(latencies) if latencies else 0
        throughput = num_requests / (total_time / 1000)  # Requests per second
        
        print(f"Success rate: {success_rate:.2%}")
        print(f"Average latency under load: {avg_latency:.2f}ms")
        print(f"Throughput: {throughput:.2f} requests/second")
        
        # Performance assertions
        assert success_rate >= 0.95  # 95% success rate minimum
        assert avg_latency < 400  # Latency can increase under load
        assert throughput >= 5  # At least 5 requests per second
    
    def test_mixed_workload_performance(self, trust_client, dashboard_client):
        """Test mixed workload of trust scoring and analytics"""
        
        def make_trust_request():
            response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
            return "trust", response.status_code == 200
        
        def make_analytics_request():
            response = dashboard_client.get("/seller/SELLER_001/analytics")
            return "analytics", response.status_code == 200
        
        # Mixed workload: 60% trust scoring, 40% analytics
        tasks = []
        for i in range(30):
            if i < 18:  # 60% trust scoring
                tasks.append(make_trust_request)
            else:  # 40% analytics
                tasks.append(make_analytics_request)
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(task) for task in tasks]
            results = [future.result() for future in as_completed(futures)]
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Analyze results by type
        trust_results = [r for r in results if r[0] == "trust"]
        analytics_results = [r for r in results if r[0] == "analytics"]
        
        trust_success_rate = sum(1 for _, success in trust_results if success) / len(trust_results)
        analytics_success_rate = sum(1 for _, success in analytics_results if success) / len(analytics_results)
        
        print(f"Trust API success rate: {trust_success_rate:.2%}")
        print(f"Analytics API success rate: {analytics_success_rate:.2%}")
        print(f"Total time for mixed workload: {total_time:.2f} seconds")
        
        assert trust_success_rate >= 0.95
        assert analytics_success_rate >= 0.90  # Analytics can be slightly less reliable under load
        assert total_time < 10  # Should complete within 10 seconds

class TestScalabilitySimulation:
    """Simulate scalability scenarios for demo"""
    
    def test_batch_processing_performance(self, trust_client):
        """Test batch processing performance"""
        
        # Test different batch sizes
        batch_sizes = [5, 10, 20, 50]
        
        for batch_size in batch_sizes:
            products = [
                {**SAMPLE_PRODUCT, "product_id": f"BATCH_{batch_size}_{i}"}
                for i in range(batch_size)
            ]
            
            start_time = time.time()
            response = trust_client.post("/trust-score/batch", json={"products": products})
            end_time = time.time()
            
            processing_time = (end_time - start_time) * 1000
            time_per_product = processing_time / batch_size
            
            assert response.status_code == 200
            
            data = response.json()
            assert len(data["results"]) == batch_size
            
            print(f"Batch size {batch_size}: {processing_time:.2f}ms total, {time_per_product:.2f}ms per product")
            
            # Performance requirements
            assert time_per_product < 50  # Less than 50ms per product in batch
            assert processing_time < 5000  # Less than 5 seconds for any batch
    
    def test_memory_efficiency(self, trust_client):
        """Test memory efficiency with large inputs"""
        
        # Test with large product descriptions
        large_product = {
            **SAMPLE_PRODUCT,
            "description": "A" * 5000,  # 5KB description
            "product_id": "LARGE_DESC_TEST"
        }
        
        response = trust_client.post("/trust-score", json=large_product)
        assert response.status_code == 200
        
        # Test with many images
        many_images_product = {
            **SAMPLE_PRODUCT,
            "images": [f"image_{i}.jpg" for i in range(20)],  # 20 images
            "product_id": "MANY_IMAGES_TEST"
        }
        
        response = trust_client.post("/trust-score", json=many_images_product)
        assert response.status_code == 200

class TestErrorHandlingUnderLoad:
    """Test error handling and recovery under load conditions"""
    
    def test_graceful_degradation(self, trust_client):
        """Test system graceful degradation under extreme load"""
        
        def stress_request(request_id):
            try:
                response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
                return response.status_code, request_id
            except Exception as e:
                return 500, request_id  # Treat exceptions as server errors
        
        # Generate high load (100 requests)
        num_requests = 100
        
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [
                executor.submit(stress_request, i) 
                for i in range(num_requests)
            ]
            results = [future.result() for future in as_completed(futures)]
        
        # Analyze results
        success_count = sum(1 for status, _ in results if status == 200)
        error_count = sum(1 for status, _ in results if status >= 400)
        
        success_rate = success_count / num_requests
        error_rate = error_count / num_requests
        
        print(f"Under extreme load - Success rate: {success_rate:.2%}, Error rate: {error_rate:.2%}")
        
        # Even under extreme load, system should maintain reasonable performance
        assert success_rate >= 0.70  # At least 70% success rate
        assert error_rate <= 0.30   # No more than 30% errors
    
    def test_recovery_after_load(self, trust_client):
        """Test system recovery after high load period"""
        
        # Generate load burst
        with ThreadPoolExecutor(max_workers=15) as executor:
            futures = [
                executor.submit(trust_client.post, "/trust-score", json=SAMPLE_PRODUCT)
                for _ in range(50)
            ]
            # Wait for all to complete
            [future.result() for future in as_completed(futures)]
        
        # Wait a bit for system to recover
        time.sleep(2)
        
        # Test recovery with normal requests
        recovery_latencies = []
        for _ in range(5):
            start_time = time.time()
            response = trust_client.post("/trust-score", json=SAMPLE_PRODUCT)
            end_time = time.time()
            
            latency = (end_time - start_time) * 1000
            recovery_latencies.append(latency)
            
            assert response.status_code == 200
        
        avg_recovery_latency = statistics.mean(recovery_latencies)
        
        print(f"Average latency after load recovery: {avg_recovery_latency:.2f}ms")
        
        # System should recover to normal performance
        assert avg_recovery_latency < 250  # Should be close to normal performance