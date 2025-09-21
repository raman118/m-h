# Bharat Trust Engine - Streamlit Seller Dashboard

## 🚀 Interactive Seller Analytics Dashboard

This Streamlit application provides sellers with comprehensive trust score analytics, performance insights, and actionable recommendations to improve their marketplace trust and business performance.

## ✨ Features

### 📊 Trust Analytics
- **Real-time Trust Score Monitoring**: Current score with trend indicators
- **Score Breakdown**: Component analysis (Text, Image, Seller Behavior)
- **Category Ranking**: Position among category peers
- **Trust History**: 30-day evolution tracking
- **SHAP Explainability**: AI-driven feature impact analysis

### 📈 Performance Insights
- **Business Impact Metrics**: Revenue, delivery success, return rates
- **Trust-Revenue Correlation**: Data-driven business insights
- **Competitive Intelligence**: Category benchmarks and market position
- **Market Trends**: Industry-wide trust score movements

### 💡 Improvement Recommendations
- **High-Impact Actions**: Prioritized improvement opportunities
- **Product-Level Analysis**: Individual product trust scores and recommendations
- **Success Stories**: Benchmarked improvement journeys
- **Roadmap Planning**: Phased improvement strategy

### 🛠️ Trust Builder Tools
- **Description Analyzer**: Real-time text analysis and scoring
- **Image Quality Checker**: Visual assessment and recommendations
- **Trust Score Simulator**: Impact prediction for potential improvements
- **Competitor Analysis**: Market positioning and gap analysis

## 🚀 Quick Start

### Prerequisites
```bash
pip install -r requirements.txt
```

### Run Dashboard
```bash
streamlit run app.py
```

### Access Dashboard
- Open browser to `http://localhost:8501`
- Dashboard auto-refreshes every 30 seconds
- Mobile-responsive design

## 🎯 Business Value

### For Sellers
- **Proactive Improvement**: Identify trust issues before they impact sales
- **Data-Driven Decisions**: SHAP explainability shows exactly what to fix
- **Competitive Advantage**: Benchmark against category leaders
- **Revenue Growth**: Higher trust scores correlate with increased sales

### For Meesho Platform
- **Seller Empowerment**: Transform from reactive penalties to proactive guidance
- **Quality Improvement**: Systematic trust enhancement across marketplace
- **Competitive Differentiation**: Industry-first AI-powered seller development
- **Revenue Growth**: Trust-driven marketplace optimization

## 🔧 Technical Architecture

### Data Sources
- Real-time trust score APIs
- Seller performance analytics
- Market benchmark data
- ML model predictions

### Key Technologies
- **Streamlit**: Interactive web application framework
- **Plotly**: Advanced data visualizations
- **Pandas/NumPy**: Data processing and analysis
- **Requests**: API integration

### Performance Features
- **Caching**: 5-minute TTL for optimal performance
- **Auto-refresh**: Live data updates every 30 seconds
- **Mobile Responsive**: Works on all device sizes
- **Error Handling**: Graceful degradation for API failures

## 📊 Dashboard Sections

### 1. Trust Analytics
```python
# Key metrics displayed
- Current Trust Score (76.8)
- Percentile Rank (74.8%)
- Category Rank (#23 of 156)
- Trust-Revenue Correlation (84.7%)
```

### 2. Performance Insights
```python
# Business impact analysis
- Monthly Revenue (₹485,000)
- Delivery Success Rate (95.9%)
- Return Rate (4.1% vs 8.2% industry avg)
- Customer Retention (67.8%)
```

### 3. Improvement Recommendations
```python
# Actionable insights
- High-impact actions with ROI estimates
- Product-level trust analysis
- Success story benchmarks
- 90-day improvement roadmap
```

### 4. Trust Builder Tools
```python
# Interactive features
- Real-time description analysis
- Image quality assessment
- Trust score simulation
- Competitive positioning
```

## 🎯 Demo Scenarios

### High-Trust Seller (85+ Score)
- Showcase excellence metrics
- Competitive advantages
- Revenue optimization opportunities

### Medium-Trust Seller (65-80 Score)
- Clear improvement pathways
- Quick wins identification
- Competitive gap analysis

### Low-Trust Seller (<65 Score)
- Urgent action items
- Step-by-step improvement plan
- Success story motivation

## 🔄 Integration Points

### APIs Used
```python
# Trust Engine APIs
GET /trust-score/{product_id}
GET /seller/{seller_id}/analytics
GET /seller/{seller_id}/recommendations

# Performance APIs  
GET /seller/{seller_id}/metrics
GET /seller/{seller_id}/competition
GET /market/benchmarks/{category}
```

### Real-time Features
- Live trust score updates
- Market trend monitoring
- Competitive intelligence
- Performance tracking

## 📱 User Experience

### Navigation
- **Sidebar Menu**: Clean section navigation
- **Auto-refresh**: Live data without page reload
- **Mobile Friendly**: Responsive design for all devices
- **Visual Feedback**: Loading states and progress indicators

### Accessibility
- **Color-coded Metrics**: Green (good), Yellow (warning), Red (critical)
- **Clear Typography**: Hierarchical information presentation
- **Interactive Elements**: Hover details and expandable sections
- **Performance Indicators**: Real-time status updates

## 🎯 Success Metrics

### Seller Engagement
- **Daily Active Users**: Target 80%+ of active sellers
- **Session Duration**: Average 8+ minutes exploring insights
- **Action Completion**: 60%+ implement recommended improvements
- **Trust Score Growth**: Average +15 points within 60 days

### Business Impact
- **Revenue Growth**: Trust-driven sales increase
- **Return Reduction**: Lower return rates through quality improvement
- **Seller Retention**: Higher platform satisfaction
- **Competitive Advantage**: Market differentiation through seller development

## 🚀 Deployment

### Development
```bash
streamlit run app.py --server.port 8501
```

### Production
```bash
# Docker deployment
docker build -t trust-dashboard .
docker run -p 8501:8501 trust-dashboard

# Environment variables
TRUST_API_URL=http://api:8000
DASHBOARD_API_URL=http://api:8001
```

This dashboard represents the **final piece** of the Bharat Trust Engine ecosystem, transforming Meesho from a reactive marketplace into a **proactive seller development platform**.