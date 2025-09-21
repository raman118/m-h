# Bharat Trust Engine - Comprehensive API Documentation

## 🚀 Overview

The Bharat Trust Engine provides a comprehensive suite of APIs for real-time trust scoring, fraud detection, and seller analytics. This documentation covers all endpoints, request/response formats, and integration guidelines.

## 📚 API Services

### 1. Trust Scoring API (Port 8000)
Real-time trust score calculation and fraud detection

### 2. Seller Dashboard API (Port 8001)  
Analytics, insights, and recommendations for sellers

## 🔗 Base URLs

- **Development**: `http://localhost:8000` (Trust API), `http://localhost:8001` (Dashboard API)
- **Production**: `https://api.bharattrust.meesho.com` (Trust API), `https://dashboard-api.bharattrust.meesho.com` (Dashboard API)

## 🛡️ Authentication

Currently using API key authentication:
```http
Authorization: Bearer YOUR_API_KEY
```

## 📊 Trust Scoring API

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "services": {
    "trust_engine": "operational",
    "fraud_detection": "operational",
    "database": "operational"
  }
}
```

### Real-time Trust Score
Calculate trust score for a single product in real-time.

```http
POST /trust-score
Content-Type: application/json
```

**Request Body:**
```json
{
  "product_id": "PROD_12345",
  "title": "Premium Wireless Bluetooth Headphones",
  "description": "High-quality wireless headphones with noise cancellation, 30-hour battery life, and premium sound quality. Compatible with all devices.",
  "category": "Electronics",
  "price": 2999.0,
  "seller_id": "SELLER_001",
  "images": ["image1.jpg", "image2.jpg", "image3.jpg"]
}
```

**Response:**
```json
{
  "product_id": "PROD_12345",
  "trust_score": 84.2,
  "confidence": 0.92,
  "timestamp": "2024-01-15T10:30:00Z",
  "components": {
    "text_features": 86.5,
    "image_features": 82.1,
    "seller_behavior": 84.0
  },
  "shap_values": [
    {
      "feature": "product_description_quality",
      "impact": 12.3,
      "description": "Well-structured description with technical details"
    },
    {
      "feature": "image_quality",
      "impact": 8.7,
      "description": "High-resolution images from multiple angles"
    },
    {
      "feature": "title_clarity",
      "impact": -2.1,
      "description": "Title could be more specific"
    }
  ],
  "recommendations": [
    "Add more technical specifications to product description",
    "Include compatibility information",
    "Consider adding product demonstration video"
  ]
}
```

**Performance Requirements:**
- Response time: <200ms for 95% of requests
- Availability: 99.9% uptime
- Throughput: 1000+ requests per minute

### Batch Trust Scoring
Process multiple products efficiently.

```http
POST /trust-score/batch
Content-Type: application/json
```

**Request Body:**
```json
{
  "products": [
    {
      "product_id": "PROD_001",
      "title": "Product 1",
      "description": "Description 1",
      "category": "Electronics",
      "price": 1999.0,
      "seller_id": "SELLER_001",
      "images": ["img1.jpg"]
    },
    {
      "product_id": "PROD_002", 
      "title": "Product 2",
      "description": "Description 2",
      "category": "Fashion",
      "price": 899.0,
      "seller_id": "SELLER_002",
      "images": ["img2.jpg"]
    }
  ]
}
```

**Response:**
```json
{
  "batch_id": "BATCH_20240115_001",
  "processed_count": 2,
  "results": [
    {
      "product_id": "PROD_001",
      "trust_score": 78.5,
      "confidence": 0.89,
      "components": { /* component breakdown */ }
    },
    {
      "product_id": "PROD_002",
      "trust_score": 82.1,
      "confidence": 0.91,
      "components": { /* component breakdown */ }
    }
  ],
  "processing_time_ms": 450,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Fraud Detection
Analyze orders for potential fraud.

```http
POST /fraud-detection
Content-Type: application/json
```

**Request Body:**
```json
{
  "order_id": "ORD_789123",
  "product_id": "PROD_12345",
  "customer_id": "CUST_456",
  "seller_id": "SELLER_001",
  "quantity": 2,
  "price": 5998.0,
  "delivery_address": "123 Main St, Mumbai, Maharashtra 400001",
  "payment_method": "UPI",
  "order_timestamp": "2024-01-15T10:25:00Z"
}
```

**Response:**
```json
{
  "order_id": "ORD_789123",
  "fraud_score": 23.8,
  "risk_level": "low",
  "confidence": 0.94,
  "flags": [],
  "recommendations": [
    "Process order normally",
    "Standard delivery verification"
  ],
  "risk_factors": [
    {
      "factor": "delivery_location",
      "score": 5.2,
      "description": "Standard delivery area"
    },
    {
      "factor": "payment_method", 
      "score": 2.1,
      "description": "Trusted payment method"
    }
  ],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Risk Levels:**
- `low` (0-30): Process normally
- `medium` (31-60): Additional verification recommended
- `high` (61-100): Manual review required

## 📈 Seller Dashboard API

### Seller Analytics
Comprehensive analytics for seller performance.

```http
GET /seller/{seller_id}/analytics
```

**Response:**
```json
{
  "seller_id": "SELLER_001",
  "name": "TechHub Electronics",
  "category": "Electronics",
  "trust_score": 76.8,
  "trust_trend": "up",
  "trust_change": 5.6,
  "category_rank": 23,
  "total_sellers_in_category": 156,
  "percentile": 85.3,
  "performance_metrics": {
    "total_orders": 2847,
    "successful_deliveries": 2731,
    "return_rate": 4.1,
    "avg_rating": 4.3,
    "repeat_customers": 67.8,
    "revenue_last_30_days": 485000,
    "revenue_growth": 23.5
  },
  "score_breakdown": {
    "text_features": 78.5,
    "image_features": 72.1,
    "seller_behavior": 79.8
  },
  "trust_revenue_correlation": 0.847,
  "last_updated": "2024-01-15T10:30:00Z"
}
```

### Trust Score History
Historical trust score data for trend analysis.

```http
GET /seller/{seller_id}/trust-history?days=30
```

**Query Parameters:**
- `days`: Number of days of history (default: 30, max: 90)

**Response:**
```json
{
  "seller_id": "SELLER_001",
  "period": "30_days",
  "history": [
    {
      "date": "2024-01-15",
      "trust_score": 76.8,
      "components": {
        "text_features": 78.5,
        "image_features": 72.1,
        "seller_behavior": 79.8
      }
    },
    {
      "date": "2024-01-14",
      "trust_score": 75.2,
      "components": {
        "text_features": 77.8,
        "image_features": 71.5,
        "seller_behavior": 78.9
      }
    }
  ],
  "trend_analysis": {
    "direction": "upward",
    "velocity": 0.53,
    "confidence": 0.89
  }
}
```

### Improvement Recommendations
AI-powered recommendations for trust improvement.

```http
GET /seller/{seller_id}/recommendations
```

**Response:**
```json
{
  "seller_id": "SELLER_001",
  "recommendations": [
    {
      "id": "REC_001",
      "action": "Improve Product Image Quality",
      "impact": "+12 trust points",
      "effort": "medium",
      "priority": "high",
      "description": "Replace low-resolution images with high-quality, well-lit photos from multiple angles",
      "roi_estimate": "25% increase in conversion rate",
      "timeframe": "1-2 weeks",
      "specific_steps": [
        "Use professional lighting setup",
        "Capture images from 4-6 different angles",
        "Ensure minimum 1200x1200 resolution",
        "Use clean, neutral backgrounds"
      ]
    },
    {
      "id": "REC_002",
      "action": "Enhance Product Descriptions",
      "impact": "+8 trust points",
      "effort": "low",
      "priority": "high",
      "description": "Add technical specifications, compatibility details, and usage instructions",
      "roi_estimate": "40% reduction in pre-purchase queries",
      "timeframe": "3-5 days",
      "specific_steps": [
        "Add detailed technical specifications",
        "Include compatibility information",
        "Add usage instructions and care guide",
        "Mention warranty and return policy"
      ]
    }
  ],
  "total_potential_gain": "+20 trust points",
  "estimated_revenue_impact": "+₹125,000 monthly",
  "generated_at": "2024-01-15T10:30:00Z"
}
```

### Category Benchmarks
Compare performance against category standards.

```http
GET /benchmarks/{category}
```

**Response:**
```json
{
  "category": "Electronics",
  "avg_trust_score": 68.3,
  "median_trust_score": 70.1,
  "top_10_percent_threshold": 85.2,
  "top_25_percent_threshold": 78.9,
  "total_sellers": 156,
  "score_distribution": {
    "0-20": 2,
    "21-40": 8,
    "41-60": 35,
    "61-80": 89,
    "81-100": 22
  },
  "trends": {
    "avg_score_change_30d": 2.3,
    "top_performers_growth": 1.8
  },
  "success_factors": [
    "High-quality product images",
    "Detailed technical descriptions",
    "Fast response times",
    "Consistent delivery performance"
  ]
}
```

### Product-Level Analysis
Detailed analysis of individual products.

```http
GET /seller/{seller_id}/products
```

**Response:**
```json
{
  "seller_id": "SELLER_001",
  "products": [
    {
      "product_id": "PROD_001",
      "name": "Samsung Galaxy M34 5G",
      "category": "Smartphones",
      "trust_score": 89.2,
      "sales_last_30_days": 234,
      "returns": 8,
      "return_rate": 3.4,
      "avg_rating": 4.5,
      "revenue": 698600,
      "status": "high_performer",
      "main_strengths": [
        "Excellent product images",
        "Comprehensive description",
        "Strong customer reviews"
      ],
      "improvement_areas": [],
      "recommendation": "Feature this product prominently in marketing"
    },
    {
      "product_id": "PROD_004",
      "name": "USB-C Cable 1.2M",
      "category": "Accessories", 
      "trust_score": 54.2,
      "sales_last_30_days": 89,
      "returns": 23,
      "return_rate": 25.8,
      "avg_rating": 3.4,
      "revenue": 26700,
      "status": "needs_attention",
      "main_strengths": [
        "Competitive pricing"
      ],
      "improvement_areas": [
        "Product image quality",
        "Description completeness",
        "Quality consistency"
      ],
      "recommendation": "Review product quality and update listing details"
    }
  ],
  "summary": {
    "total_products": 23,
    "avg_trust_score": 74.6,
    "high_performers": 8,
    "needs_attention": 3,
    "total_revenue": 1248300
  }
}
```

### Fraud Alerts
Get fraud alerts and suspicious activity notifications.

```http
GET /seller/{seller_id}/fraud-alerts?limit=20&severity=all
```

**Query Parameters:**
- `limit`: Number of alerts to return (default: 10, max: 100)
- `severity`: Filter by severity level (`low`, `medium`, `high`, `all`)

**Response:**
```json
{
  "seller_id": "SELLER_001",
  "alerts": [
    {
      "alert_id": "ALERT_001",
      "order_id": "ORD_789123",
      "severity": "medium",
      "type": "unusual_payment_pattern",
      "description": "Multiple large COD orders from same delivery area",
      "fraud_score": 67.3,
      "created_at": "2024-01-15T09:45:00Z",
      "status": "active",
      "recommended_action": "Verify customer identity before processing",
      "affected_orders": ["ORD_789123", "ORD_789124", "ORD_789125"]
    }
  ],
  "summary": {
    "total_alerts": 1,
    "active_alerts": 1,
    "severity_breakdown": {
      "low": 0,
      "medium": 1, 
      "high": 0
    }
  }
}
```

## 🔧 Error Handling

All APIs use standard HTTP status codes and return consistent error formats:

### Error Response Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid product data provided",
    "details": {
      "field": "price",
      "issue": "Price must be a positive number"
    },
    "timestamp": "2024-01-15T10:30:00Z",
    "request_id": "req_123456789"
  }
}
```

### Common Status Codes
- `200 OK`: Successful request
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Missing or invalid API key
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

## ⚡ Rate Limiting

### Current Limits
- **Trust Scoring API**: 1000 requests per minute per API key
- **Dashboard API**: 500 requests per minute per API key
- **Batch Processing**: 50 batches per hour per seller

### Rate Limit Headers
```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 847
X-RateLimit-Reset: 1642248000
```

## 📱 SDK and Integration Examples

### Python SDK Example
```python
import requests

class BharatTrustAPI:
    def __init__(self, api_key, base_url="http://localhost:8000"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def calculate_trust_score(self, product_data):
        response = requests.post(
            f"{self.base_url}/trust-score",
            json=product_data,
            headers=self.headers
        )
        return response.json()
    
    def detect_fraud(self, order_data):
        response = requests.post(
            f"{self.base_url}/fraud-detection", 
            json=order_data,
            headers=self.headers
        )
        return response.json()

# Usage
api = BharatTrustAPI("your_api_key")

product = {
    "product_id": "PROD_001",
    "title": "Wireless Headphones",
    "description": "Premium quality headphones...",
    "category": "Electronics",
    "price": 2999.0,
    "seller_id": "SELLER_001",
    "images": ["image1.jpg"]
}

result = api.calculate_trust_score(product)
print(f"Trust Score: {result['trust_score']}")
```

### JavaScript SDK Example
```javascript
class BharatTrustAPI {
    constructor(apiKey, baseUrl = 'http://localhost:8000') {
        this.apiKey = apiKey;
        this.baseUrl = baseUrl;
        this.headers = {
            'Authorization': `Bearer ${apiKey}`,
            'Content-Type': 'application/json'
        };
    }
    
    async calculateTrustScore(productData) {
        const response = await fetch(`${this.baseUrl}/trust-score`, {
            method: 'POST',
            headers: this.headers,
            body: JSON.stringify(productData)
        });
        return response.json();
    }
    
    async detectFraud(orderData) {
        const response = await fetch(`${this.baseUrl}/fraud-detection`, {
            method: 'POST', 
            headers: this.headers,
            body: JSON.stringify(orderData)
        });
        return response.json();
    }
}

// Usage
const api = new BharatTrustAPI('your_api_key');

const product = {
    product_id: 'PROD_001',
    title: 'Wireless Headphones',
    description: 'Premium quality headphones...',
    category: 'Electronics',
    price: 2999.0,
    seller_id: 'SELLER_001',
    images: ['image1.jpg']
};

api.calculateTrustScore(product)
    .then(result => console.log(`Trust Score: ${result.trust_score}`));
```

## 🚀 Deployment and Environment

### Environment Configuration
```bash
# Trust API Environment Variables
TRUST_API_PORT=8000
DATABASE_URL=postgresql://user:pass@localhost:5432/trust_db
REDIS_URL=redis://localhost:6379/0
ML_MODEL_PATH=/app/models
LOG_LEVEL=INFO

# Dashboard API Environment Variables  
DASHBOARD_API_PORT=8001
TRUST_API_URL=http://trust-api:8000
CACHE_TTL_SECONDS=300
```

### Docker Deployment
```yaml
version: '3.8'
services:
  trust-api:
    image: bharattrust/trust-api:latest
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/trust_db
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
  
  dashboard-api:
    image: bharattrust/dashboard-api:latest
    ports:
      - "8001:8001"
    environment:
      - TRUST_API_URL=http://trust-api:8000
      - DATABASE_URL=postgresql://postgres:password@db:5432/trust_db
    depends_on:
      - trust-api
      - db
```

## 📊 Monitoring and Analytics

### Health Monitoring
All services provide health check endpoints for monitoring:

```http
GET /health
GET /metrics  # Prometheus metrics
GET /status   # Detailed service status
```

### Performance Metrics
Key metrics monitored:
- Request latency (p50, p95, p99)
- Request rate (per minute)
- Error rate (4xx, 5xx)
- Trust score accuracy
- Fraud detection precision/recall

## 🔒 Security

### API Security
- API key authentication
- Rate limiting
- Input validation and sanitization
- SQL injection prevention
- XSS protection

### Data Security
- Encryption at rest and in transit
- PII data masking
- Audit logging
- GDPR compliance ready

## 📞 Support and Contact

### Technical Support
- **Email**: tech-support@bharattrust.meesho.com
- **Slack**: #bharat-trust-engine
- **Documentation**: https://docs.bharattrust.meesho.com

### API Status Page
- **Status**: https://status.bharattrust.meesho.com
- **Uptime Monitoring**: Real-time service status
- **Incident Reports**: Historical incident data

---

**Note**: This documentation is for the Bharat Trust Engine hackathon demonstration. All endpoints and data are designed for demo purposes and showcase the system's capabilities for transforming Meesho's trust intelligence.