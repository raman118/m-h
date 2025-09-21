# Bharat Trust Engine - Meesho Hackathon

## 🚀 Project Overview
The **Bharat Trust Engine** is a real-time AI-powered trust intelligence system that converts Meesho's trust vulnerabilities into competitive advantages. It prevents trust-breaking experiences before purchase/delivery through a sophisticated three-layer architecture.

## 🎯 Core Problem Statement
Meesho faces platform-wide trust breakdown with:
- Ghost deliveries and fake OTPs
- Unprocessed refunds and bot-only support
- High CAC and increased return rates
- Threats to the 0% commission model

## 🏗️ Technical Architecture

### Layer 1: Purchase Decision Intelligence
- **Multi-Modal AI Feature Vector**: Text (TF-IDF) + Image (CNN) + Seller Behavior
- **Personalized Trust Score**: Ensemble model with SHAP explainability
- **Trust-Boosted Ads**: Revenue from high-trust sellers

### Layer 2: Operational Integrity
- **Delivery Fraud Detection**: Isolation Forest anomaly detection
- **Refund Protection**: Auto-trigger at 85% fraud threshold

### Layer 3: Continuous Trust Learning
- **Real-Time Feedback Loop**: Dynamic model updates
- **Active Learning**: Uncertainty sampling
- **Trust Insight Dashboard**: Seller analytics

## 🛠️ Tech Stack
- **Backend**: FastAPI (Python), Node.js
- **ML/AI**: scikit-learn, TensorFlow, Hugging Face
- **Database**: PostgreSQL + Redis
- **Frontend**: React.js + Tailwind CSS
- **Dashboard**: Streamlit
- **Deployment**: Docker + Cloud

## 📊 Key Metrics
- Trust Score: `S = 100 × (1 - σ(Σ αm*hm(x)))`
- Response Time: <200ms
- Fraud Detection: 85%+ accuracy
- Business Impact: 20-30% reduction in high-risk purchases

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- Docker & Docker Compose
- PostgreSQL

### Setup
```bash
# Clone and setup
git clone <repo>
cd m-h

# Backend setup
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Frontend setup
cd frontend
npm install

# Start services
docker-compose up -d
```

## 📁 Project Structure
```
m-h/
├── backend/
│   ├── trust_engine/          # Core ML models
│   ├── api/                   # FastAPI services
│   ├── fraud_detection/       # Isolation Forest
│   └── dashboard_api/         # Seller analytics
├── frontend/
│   ├── src/
│   ├── components/
│   └── pages/
├── streamlit_dashboard/       # Seller insights
├── data/                      # Mock datasets
├── tests/                     # Unit & integration
├── docker/                    # Container configs
└── docs/                      # API documentation
```

## 🎯 MVP Features
1. **Trust Score API** - Real-time ML inference
2. **Fraud Detection Service** - Anomaly detection
3. **Seller Dashboard** - Trust insights
4. **Demo Frontend** - Product listings with trust scores
5. **Mock Data Pipeline** - Realistic simulation

## 📈 Success Metrics
- Trust score accuracy > 90%
- API response time < 200ms
- Fraud detection precision > 85%
- Seller engagement with insights

## 🏆 Hackathon Presentation
- Live trust scoring demo
- Real-time fraud detection
- Business impact projections
- Technical architecture walkthrough

## 📝 License
MIT License - Hackathon Project