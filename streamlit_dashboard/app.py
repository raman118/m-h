import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import json
from datetime import datetime, timedelta
from streamlit_option_menu import option_menu
import time

# Page configuration
st.set_page_config(
    page_title="Bharat Trust Engine - Seller Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Meesho-inspired styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #E53E3E;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    .trust-score-big {
        font-size: 4rem;
        font-weight: bold;
        margin: 0;
    }
    
    .trust-trend-up {
        color: #48BB78;
        font-size: 1.2rem;
    }
    
    .trust-trend-down {
        color: #F56565;
        font-size: 1.2rem;
    }
    
    .recommendation-card {
        background: #F7FAFC;
        border-left: 4px solid #E53E3E;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .success-metric {
        background: linear-gradient(135deg, #48BB78 0%, #38A169 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    
    .warning-metric {
        background: linear-gradient(135deg, #ED8936 0%, #DD6B20 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    
    .sidebar .sidebar-content {
        background-color: #F7FAFC;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8001"  # Seller Dashboard API
TRUST_API_URL = "http://localhost:8000"  # Trust Engine API

# Mock seller data for demo
@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_seller_data(seller_id=101):
    """Get comprehensive seller data for dashboard"""
    
    # Mock data - In production, this would call actual APIs
    seller_data = {
        "seller_id": seller_id,
        "name": "Rajesh Electronics Hub",
        "category": "Electronics",
        "location": "Mumbai, Maharashtra",
        "registration_date": "2023-01-15",
        "current_trust_score": 76.8,
        "previous_trust_score": 71.2,
        "trust_trend": "up",
        "category_rank": 23,
        "total_sellers_in_category": 156,
        "score_breakdown": {
            "text_features": 78.5,
            "image_features": 72.1,
            "seller_behavior": 79.8
        },
        "shap_values": {
            "positive": {
                "product_description_quality": 12.3,
                "response_time": 8.7,
                "customer_rating": 7.9,
                "image_quality": 6.4,
                "delivery_track_record": 5.8
            },
            "negative": {
                "product_title_clarity": -3.2,
                "image_consistency": -2.1,
                "pricing_variance": -1.8
            }
        },
        "performance_metrics": {
            "total_orders": 2847,
            "successful_deliveries": 2731,
            "return_rate": 4.1,
            "avg_rating": 4.3,
            "repeat_customers": 67.8,
            "revenue_last_30_days": 485000,
            "revenue_growth": 23.5
        },
        "trust_revenue_correlation": 0.847,
        "category_benchmarks": {
            "avg_trust_score": 68.3,
            "top_10_percent_threshold": 85.2,
            "your_percentile": 74.8
        }
    }
    
    return seller_data

@st.cache_data(ttl=300)
def get_trust_history(seller_id=101, days=30):
    """Get trust score history over time"""
    
    dates = pd.date_range(
        start=datetime.now() - timedelta(days=days),
        end=datetime.now(),
        freq='D'
    )
    
    # Simulate trust score evolution with some randomness but overall upward trend
    base_score = 65
    trend = np.linspace(0, 12, len(dates))
    noise = np.random.normal(0, 2, len(dates))
    scores = base_score + trend + noise
    scores = np.clip(scores, 40, 95)  # Keep within realistic bounds
    
    return pd.DataFrame({
        'date': dates,
        'trust_score': scores
    })

@st.cache_data(ttl=300)
def get_product_analysis(seller_id=101):
    """Get product-level trust analysis"""
    
    products = [
        {
            "id": "P001", "name": "Samsung Galaxy M34 5G", "category": "Smartphones",
            "trust_score": 89.2, "sales": 234, "returns": 8, "rating": 4.5,
            "main_issue": "None - Excellent performance",
            "recommendation": "Feature this product prominently"
        },
        {
            "id": "P002", "name": "Noise ColorFit Pro 4 Smartwatch", "category": "Wearables",
            "trust_score": 76.8, "sales": 187, "returns": 12, "rating": 4.2,
            "main_issue": "Image quality could be improved",
            "recommendation": "Update product images with better lighting"
        },
        {
            "id": "P003", "name": "boAt Airdopes 141 TWS Earbuds", "category": "Audio",
            "trust_score": 68.4, "sales": 156, "returns": 18, "rating": 3.9,
            "main_issue": "Product description lacks technical details",
            "recommendation": "Add detailed specifications and compatibility info"
        },
        {
            "id": "P004", "name": "Portronics Konnect L 1.2M Cable", "category": "Accessories",
            "trust_score": 54.2, "sales": 89, "returns": 23, "rating": 3.4,
            "main_issue": "Multiple customer complaints about durability",
            "recommendation": "Review product quality or update description"
        }
    ]
    
    return pd.DataFrame(products)

def main():
    # Header
    st.markdown('<h1 class="main-header">🛡️ Bharat Trust Engine - Seller Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar for seller selection and navigation
    with st.sidebar:
        st.image("https://via.placeholder.com/200x100/E53E3E/FFFFFF?text=Meesho+Trust", width=200)
        
        seller_id = st.selectbox(
            "Select Seller Account",
            [101, 102, 103, 104, 105],
            format_func=lambda x: f"Seller #{x}"
        )
        
        # Navigation menu
        selected = option_menu(
            menu_title="Dashboard Sections",
            options=["Trust Analytics", "Performance Insights", "Improvement Recommendations", "Trust Builder Tools"],
            icons=["graph-up", "bar-chart", "lightbulb", "tools"],
            menu_icon="dashboard",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "#F7FAFC"},
                "icon": {"color": "#E53E3E", "font-size": "18px"},
                "nav-link": {"font-size": "16px", "text-align": "left", "margin": "0px"},
                "nav-link-selected": {"background-color": "#E53E3E"},
            }
        )
    
    # Get seller data
    seller_data = get_seller_data(seller_id)
    
    # Display content based on navigation selection
    if selected == "Trust Analytics":
        show_trust_analytics(seller_data)
    elif selected == "Performance Insights":
        show_performance_insights(seller_data)
    elif selected == "Improvement Recommendations":
        show_improvement_recommendations(seller_data)
    elif selected == "Trust Builder Tools":
        show_trust_builder_tools(seller_data)

def show_trust_analytics(seller_data):
    """Display trust score analytics and breakdowns"""
    
    st.header("📊 Trust Score Analytics")
    
    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        trend_icon = "📈" if seller_data["trust_trend"] == "up" else "📉"
        trend_class = "trust-trend-up" if seller_data["trust_trend"] == "up" else "trust-trend-down"
        change = seller_data["current_trust_score"] - seller_data["previous_trust_score"]
        
        st.markdown(f"""
        <div class="metric-card">
            <div class="trust-score-big">{seller_data["current_trust_score"]:.1f}</div>
            <h3>Trust Score</h3>
            <p class="{trend_class}">{trend_icon} +{change:.1f} points</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        percentile = seller_data["category_benchmarks"]["your_percentile"]
        st.markdown(f"""
        <div class="metric-card">
            <div class="trust-score-big">{percentile:.1f}</div>
            <h3>Percentile Rank</h3>
            <p>Top {100-percentile:.0f}% in category</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        rank = seller_data["category_rank"]
        total = seller_data["total_sellers_in_category"]
        st.markdown(f"""
        <div class="metric-card">
            <div class="trust-score-big">#{rank}</div>
            <h3>Category Rank</h3>
            <p>of {total} Electronics sellers</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        correlation = seller_data["trust_revenue_correlation"]
        st.markdown(f"""
        <div class="metric-card">
            <div class="trust-score-big">{correlation:.0%}</div>
            <h3>Trust-Revenue</h3>
            <p>Correlation strength</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Trust score breakdown and history
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("🎯 Trust Score Breakdown")
        
        # Pie chart for score breakdown
        breakdown = seller_data["score_breakdown"]
        fig_pie = px.pie(
            values=list(breakdown.values()),
            names=['Text Analysis', 'Image Quality', 'Seller Behavior'],
            title="Score Components",
            color_discrete_sequence=['#E53E3E', '#38A169', '#3182CE']
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Component scores
        for component, score in breakdown.items():
            component_name = component.replace('_', ' ').title()
            st.metric(component_name, f"{score:.1f}", delta=f"+{np.random.uniform(1, 5):.1f}")
    
    with col2:
        st.subheader("📈 Trust Score History")
        
        # Trust score trend over time
        history_df = get_trust_history(seller_data["seller_id"])
        
        fig_line = px.line(
            history_df, 
            x='date', 
            y='trust_score',
            title="30-Day Trust Score Evolution",
            labels={'trust_score': 'Trust Score', 'date': 'Date'}
        )
        fig_line.update_traces(line_color='#E53E3E', line_width=3)
        fig_line.update_layout(
            xaxis_title="Date",
            yaxis_title="Trust Score",
            yaxis=dict(range=[40, 100])
        )
        st.plotly_chart(fig_line, use_container_width=True)
    
    st.markdown("---")
    
    # SHAP explainability section
    st.subheader("🧠 AI Explainability - What Drives Your Trust Score")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🚀 Top Trust Drivers (Positive Impact)**")
        positive_shap = seller_data["shap_values"]["positive"]
        
        for feature, value in positive_shap.items():
            feature_name = feature.replace('_', ' ').title()
            st.success(f"**{feature_name}**: +{value:.1f} points")
    
    with col2:
        st.write("**⚠️ Trust Detractors (Areas for Improvement)**")
        negative_shap = seller_data["shap_values"]["negative"]
        
        for feature, value in negative_shap.items():
            feature_name = feature.replace('_', ' ').title()
            st.warning(f"**{feature_name}**: {value:.1f} points")
    
    # SHAP waterfall chart
    st.subheader("🔍 Feature Impact Analysis")
    
    all_features = list(positive_shap.keys()) + list(negative_shap.keys())
    all_values = list(positive_shap.values()) + list(negative_shap.values())
    
    fig_shap = go.Figure(go.Waterfall(
        name="Trust Score Impact",
        orientation="v",
        measure=["relative"] * len(all_features),
        x=[f.replace('_', ' ').title() for f in all_features],
        y=all_values,
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        increasing={"marker": {"color": "#48BB78"}},
        decreasing={"marker": {"color": "#F56565"}},
    ))
    
    fig_shap.update_layout(
        title="SHAP Feature Impact on Trust Score",
        xaxis_title="Features",
        yaxis_title="Impact (Points)",
        showlegend=False
    )
    
    st.plotly_chart(fig_shap, use_container_width=True)

def show_performance_insights(seller_data):
    """Display performance analytics and business impact"""
    
    st.header("📊 Performance Insights & Business Impact")
    
    # Key performance metrics
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = seller_data["performance_metrics"]
    
    with col1:
        st.markdown(f"""
        <div class="success-metric">
            <h3>₹{metrics['revenue_last_30_days']:,}</h3>
            <p>Monthly Revenue</p>
            <small>+{metrics['revenue_growth']:.1f}% growth</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        success_rate = (metrics['successful_deliveries'] / metrics['total_orders']) * 100
        st.markdown(f"""
        <div class="success-metric">
            <h3>{success_rate:.1f}%</h3>
            <p>Delivery Success Rate</p>
            <small>{metrics['successful_deliveries']:,} / {metrics['total_orders']:,} orders</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="success-metric">
            <h3>{metrics['return_rate']:.1f}%</h3>
            <p>Return Rate</p>
            <small>Industry avg: 8.2%</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="success-metric">
            <h3>{metrics['repeat_customers']:.1f}%</h3>
            <p>Customer Retention</p>
            <small>+12% vs last month</small>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Trust-Business correlation analysis
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("💰 Trust Score vs Revenue Impact")
        
        # Simulate trust-revenue correlation data
        trust_scores = np.arange(40, 95, 5)
        revenue_multiplier = 1 + (trust_scores - 50) * 0.03  # Higher trust = higher revenue
        daily_revenue = 15000 * revenue_multiplier + np.random.normal(0, 1000, len(trust_scores))
        
        fig_scatter = px.scatter(
            x=trust_scores,
            y=daily_revenue,
            title="Trust Score vs Daily Revenue",
            labels={'x': 'Trust Score', 'y': 'Daily Revenue (₹)'},
            trendline="ols"
        )
        fig_scatter.update_traces(marker_color='#E53E3E', marker_size=10)
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        st.info(f"**Correlation**: {seller_data['trust_revenue_correlation']:.1%} - Strong positive relationship!")
    
    with col2:
        st.subheader("📉 Trust Score vs Return Rate")
        
        # Simulate trust-return rate correlation
        return_rates = 15 - (trust_scores - 40) * 0.2  # Higher trust = lower returns
        return_rates = np.maximum(return_rates, 1)  # Minimum 1% return rate
        
        fig_return = px.line(
            x=trust_scores,
            y=return_rates,
            title="Trust Score vs Return Rate",
            labels={'x': 'Trust Score', 'y': 'Return Rate (%)'}
        )
        fig_return.update_traces(line_color='#F56565', line_width=3)
        st.plotly_chart(fig_return, use_container_width=True)
        
        current_trust = seller_data["current_trust_score"]
        predicted_return_rate = max(15 - (current_trust - 40) * 0.2, 1)
        st.success(f"Your trust score predicts {predicted_return_rate:.1f}% return rate")
    
    # Competitive analysis
    st.subheader("🏆 Competitive Intelligence")
    
    col1, col2, col3 = st.columns(3)
    
    benchmarks = seller_data["category_benchmarks"]
    
    with col1:
        st.metric(
            "Category Average",
            f"{benchmarks['avg_trust_score']:.1f}",
            delta=f"+{seller_data['current_trust_score'] - benchmarks['avg_trust_score']:.1f}",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            "Top 10% Threshold",
            f"{benchmarks['top_10_percent_threshold']:.1f}",
            delta=f"{seller_data['current_trust_score'] - benchmarks['top_10_percent_threshold']:.1f}",
            delta_color="normal"
        )
    
    with col3:
        gap_to_top = benchmarks['top_10_percent_threshold'] - seller_data['current_trust_score']
        if gap_to_top > 0:
            st.warning(f"**{gap_to_top:.1f} points** to reach top 10%")
        else:
            st.success("🎉 **You're in the top 10%!**")
    
    # Market trends
    st.subheader("📈 Market Trends & Opportunities")
    
    # Simulate market trend data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    market_avg = [65.2, 66.1, 67.3, 68.8, 69.2, 70.1]
    your_score = [68.1, 70.2, 72.3, 74.1, 75.8, 76.8]
    
    fig_trends = go.Figure()
    fig_trends.add_trace(go.Scatter(
        x=months, y=market_avg,
        mode='lines+markers',
        name='Market Average',
        line=dict(color='#CBD5E0', width=2)
    ))
    fig_trends.add_trace(go.Scatter(
        x=months, y=your_score,
        mode='lines+markers',
        name='Your Score',
        line=dict(color='#E53E3E', width=3)
    ))
    
    fig_trends.update_layout(
        title="Trust Score Trends: You vs Market",
        xaxis_title="Month",
        yaxis_title="Trust Score",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig_trends, use_container_width=True)

def show_improvement_recommendations(seller_data):
    """Display actionable recommendations for trust improvement"""
    
    st.header("💡 Improvement Recommendations")
    
    # High-impact actions
    st.subheader("🚀 High-Impact Actions (Quick Wins)")
    
    high_impact_actions = [
        {
            "action": "Improve Product Image Quality",
            "impact": "+12 trust points",
            "effort": "Medium",
            "description": "Replace low-resolution images with high-quality, well-lit photos from multiple angles",
            "roi": "High - Better images increase conversion by 25%"
        },
        {
            "action": "Enhance Product Descriptions",
            "impact": "+8 trust points",
            "effort": "Low",
            "description": "Add technical specifications, compatibility details, and usage instructions",
            "roi": "Medium - Reduces pre-purchase queries by 40%"
        },
        {
            "action": "Optimize Response Time",
            "impact": "+6 trust points",
            "effort": "Low",
            "description": "Respond to customer queries within 2 hours during business hours",
            "roi": "High - Faster response improves customer satisfaction"
        }
    ]
    
    for i, action in enumerate(high_impact_actions):
        with st.expander(f"Action {i+1}: {action['action']} - {action['impact']}", expanded=True):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**Description**: {action['description']}")
                st.write(f"**Business Impact**: {action['roi']}")
            
            with col2:
                effort_color = {"Low": "success", "Medium": "warning", "High": "error"}[action['effort']]
                st.markdown(f"**Effort**: :{effort_color}[{action['effort']}]")
            
            with col3:
                st.markdown(f"**Expected Gain**: :green[{action['impact']}]")
    
    st.markdown("---")
    
    # Product-level analysis and recommendations
    st.subheader("📦 Product-Level Analysis")
    
    products_df = get_product_analysis(seller_data["seller_id"])
    
    # Product performance overview
    fig_products = px.scatter(
        products_df,
        x='trust_score',
        y='sales',
        size='returns',
        color='rating',
        hover_name='name',
        title="Product Performance: Trust Score vs Sales",
        labels={
            'trust_score': 'Trust Score',
            'sales': 'Monthly Sales',
            'returns': 'Returns',
            'rating': 'Customer Rating'
        },
        color_continuous_scale='RdYlGn'
    )
    
    st.plotly_chart(fig_products, use_container_width=True)
    
    # Detailed product recommendations
    st.subheader("🔍 Product-Specific Recommendations")
    
    for _, product in products_df.iterrows():
        trust_score = product['trust_score']
        
        if trust_score >= 80:
            card_class = "success-metric"
            status_icon = "🟢"
        elif trust_score >= 60:
            card_class = "warning-metric"
            status_icon = "🟡"
        else:
            card_class = "metric-card"
            status_icon = "🔴"
        
        with st.expander(f"{status_icon} {product['name']} - Trust Score: {trust_score:.1f}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**Category**: {product['category']}")
                st.write(f"**Sales**: {product['sales']} units")
                st.write(f"**Returns**: {product['returns']} ({(product['returns']/product['sales']*100):.1f}%)")
                st.write(f"**Rating**: {product['rating']:.1f}/5.0")
                
                st.markdown(f"""
                <div class="recommendation-card">
                    <strong>Main Issue:</strong> {product['main_issue']}<br>
                    <strong>Recommendation:</strong> {product['recommendation']}
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                # Product trust score gauge
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = trust_score,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Trust Score"},
                    gauge = {
                        'axis': {'range': [None, 100]},
                        'bar': {'color': "#E53E3E"},
                        'steps': [
                            {'range': [0, 60], 'color': "lightgray"},
                            {'range': [60, 80], 'color': "yellow"},
                            {'range': [80, 100], 'color': "lightgreen"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 90
                        }
                    }
                ))
                fig_gauge.update_layout(height=250)
                st.plotly_chart(fig_gauge, use_container_width=True)
    
    # Success stories and benchmarks
    st.subheader("🌟 Success Stories & Benchmarks")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **📈 Success Story: Similar Seller Journey**
        
        *Electronics seller from Delhi improved from 45 → 87 trust score*
        
        **Actions Taken:**
        - ✅ Updated all product images (professional photography)
        - ✅ Added detailed specifications to descriptions  
        - ✅ Implemented 24-hour response policy
        - ✅ Improved packaging quality
        
        **Results in 60 days:**
        - 🚀 Sales increased by 156%
        - 📉 Return rate dropped from 12% to 3%
        - ⭐ Customer rating improved from 3.8 to 4.6
        - 💰 Revenue grew by ₹8.2L monthly
        """)
    
    with col2:
        st.markdown("""
        **🎯 Your Improvement Roadmap**
        
        **Phase 1 (0-30 days): Quick Wins**
        - Update product images and descriptions
        - Optimize response times
        - *Target: 76.8 → 82 (+5.2 points)*
        
        **Phase 2 (30-60 days): Quality Enhancement**
        - Improve packaging and delivery experience
        - Add video demonstrations for key products
        - *Target: 82 → 87 (+5 points)*
        
        **Phase 3 (60-90 days): Excellence**
        - Implement predictive inventory management
        - Launch loyalty program for repeat customers
        - *Target: 87 → 92 (+5 points)*
        """)

def show_trust_builder_tools(seller_data):
    """Interactive tools for improving trust score"""
    
    st.header("🛠️ Trust Builder Tools")
    
    # Tool selection
    tool_option = st.selectbox(
        "Select Trust Building Tool",
        ["Description Analyzer", "Image Quality Checker", "Trust Score Simulator", "Competitor Analysis"]
    )
    
    if tool_option == "Description Analyzer":
        st.subheader("📝 Product Description Analyzer")
        
        st.write("Paste your product description below to get instant trust score prediction and improvement suggestions.")
        
        description = st.text_area(
            "Product Description",
            placeholder="Enter your product description here...",
            height=150
        )
        
        if st.button("Analyze Description", type="primary"):
            if description:
                # Simulate ML analysis
                with st.spinner("Analyzing description with AI..."):
                    time.sleep(2)  # Simulate processing time
                
                # Mock analysis results
                score = np.random.uniform(65, 85)
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    fig_score = go.Figure(go.Indicator(
                        mode = "gauge+number",
                        value = score,
                        domain = {'x': [0, 1], 'y': [0, 1]},
                        title = {'text': "Trust Score"},
                        gauge = {
                            'axis': {'range': [None, 100]},
                            'bar': {'color': "#E53E3E"},
                            'steps': [
                                {'range': [0, 60], 'color': "lightgray"},
                                {'range': [60, 80], 'color': "yellow"},
                                {'range': [80, 100], 'color': "lightgreen"}
                            ]
                        }
                    ))
                    fig_score.update_layout(height=300)
                    st.plotly_chart(fig_score, use_container_width=True)
                
                with col2:
                    st.write("**Analysis Results:**")
                    
                    if score >= 80:
                        st.success("🎉 Excellent description! Well-structured and informative.")
                    elif score >= 70:
                        st.warning("👍 Good description with room for improvement.")
                    else:
                        st.error("⚠️ Description needs significant improvement.")
                    
                    st.write("**Suggestions:**")
                    suggestions = [
                        "Add technical specifications",
                        "Include compatibility information", 
                        "Mention warranty details",
                        "Add usage instructions",
                        "Include package contents"
                    ]
                    
                    for suggestion in suggestions[:3]:
                        st.write(f"• {suggestion}")
            else:
                st.warning("Please enter a product description to analyze.")
    
    elif tool_option == "Image Quality Checker":
        st.subheader("📸 Image Quality Checker")
        
        st.write("Upload product images to get quality assessment and trust score impact.")
        
        uploaded_file = st.file_uploader(
            "Choose product image",
            type=['png', 'jpg', 'jpeg'],
            help="Upload a clear product image for analysis"
        )
        
        if uploaded_file is not None:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
            
            with col2:
                # Simulate image analysis
                with st.spinner("Analyzing image quality..."):
                    time.sleep(1.5)
                
                quality_score = np.random.uniform(70, 95)
                
                st.metric("Image Quality Score", f"{quality_score:.1f}/100")
                
                if quality_score >= 85:
                    st.success("✅ High-quality image! Great for trust building.")
                elif quality_score >= 70:
                    st.warning("⚠️ Good image, but could be improved.")
                else:
                    st.error("❌ Poor quality image. Needs improvement.")
                
                st.write("**Quality Analysis:**")
                factors = {
                    "Resolution": np.random.uniform(75, 95),
                    "Lighting": np.random.uniform(70, 90),
                    "Clarity": np.random.uniform(80, 95),
                    "Background": np.random.uniform(65, 85)
                }
                
                for factor, score in factors.items():
                    st.progress(score/100, text=f"{factor}: {score:.1f}/100")
    
    elif tool_option == "Trust Score Simulator":
        st.subheader("🎯 Trust Score Simulator")
        
        st.write("See how different improvements would impact your trust score.")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.write("**Current Scores:**")
            current_text = seller_data["score_breakdown"]["text_features"]
            current_image = seller_data["score_breakdown"]["image_features"]
            current_behavior = seller_data["score_breakdown"]["seller_behavior"]
            
            st.slider("Text Features", 0.0, 100.0, current_text, disabled=True)
            st.slider("Image Features", 0.0, 100.0, current_image, disabled=True)
            st.slider("Seller Behavior", 0.0, 100.0, current_behavior, disabled=True)
        
        with col2:
            st.write("**Simulated Improvements:**")
            
            text_improvement = st.slider("Text Features (Improved)", 0.0, 100.0, current_text, key="text_sim")
            image_improvement = st.slider("Image Features (Improved)", 0.0, 100.0, current_image, key="image_sim")
            behavior_improvement = st.slider("Seller Behavior (Improved)", 0.0, 100.0, current_behavior, key="behavior_sim")
        
        # Calculate simulated trust score
        current_score = seller_data["current_trust_score"]
        simulated_score = (text_improvement + image_improvement + behavior_improvement) / 3
        score_change = simulated_score - current_score
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Current Trust Score", f"{current_score:.1f}")
        
        with col2:
            st.metric("Simulated Trust Score", f"{simulated_score:.1f}")
        
        with col3:
            st.metric("Improvement", f"{score_change:+.1f}", delta=f"{score_change:+.1f}")
        
        # Impact analysis
        if score_change > 0:
            revenue_impact = score_change * 0.02 * seller_data["performance_metrics"]["revenue_last_30_days"]
            st.success(f"💰 Estimated revenue impact: +₹{revenue_impact:,.0f} per month")
    
    elif tool_option == "Competitor Analysis":
        st.subheader("🔍 Competitor Analysis")
        
        category = st.selectbox(
            "Select Category for Analysis",
            ["Electronics", "Fashion", "Home & Kitchen", "Beauty", "Sports"]
        )
        
        if st.button("Analyze Competition", type="primary"):
            with st.spinner("Analyzing competitors..."):
                time.sleep(2)
            
            # Mock competitor data
            competitors = pd.DataFrame({
                'seller_name': [f"Competitor {i}" for i in range(1, 11)],
                'trust_score': np.random.uniform(60, 90, 10),
                'avg_rating': np.random.uniform(3.5, 4.8, 10),
                'response_time': np.random.uniform(1, 8, 10),
                'return_rate': np.random.uniform(2, 12, 10)
            }).sort_values('trust_score', ascending=False)
            
            # Add current seller
            current_seller = pd.DataFrame({
                'seller_name': ['You'],
                'trust_score': [seller_data["current_trust_score"]],
                'avg_rating': [seller_data["performance_metrics"]["avg_rating"]],
                'response_time': [2.5],  # Mock value
                'return_rate': [seller_data["performance_metrics"]["return_rate"]]
            })
            
            all_sellers = pd.concat([current_seller, competitors]).reset_index(drop=True)
            
            # Competition chart
            fig_comp = px.scatter(
                all_sellers,
                x='trust_score',
                y='avg_rating',
                size='return_rate',
                color='seller_name',
                title=f"Competitive Landscape - {category}",
                labels={
                    'trust_score': 'Trust Score',
                    'avg_rating': 'Average Rating',
                    'return_rate': 'Return Rate (%)'
                }
            )
            
            # Highlight current seller
            fig_comp.update_traces(
                selector=dict(name='You'),
                marker=dict(color='red', size=20, line=dict(width=2, color='darkred'))
            )
            
            st.plotly_chart(fig_comp, use_container_width=True)
            
            # Competitive insights
            your_rank = (all_sellers['trust_score'] > seller_data["current_trust_score"]).sum() + 1
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Your Rank", f"#{your_rank} of {len(all_sellers)}")
                
                top_performer = all_sellers.loc[all_sellers['trust_score'].idxmax()]
                gap = top_performer['trust_score'] - seller_data["current_trust_score"]
                st.warning(f"Gap to #1: {gap:.1f} trust points")
            
            with col2:
                avg_competitor_score = competitors['trust_score'].mean()
                vs_avg = seller_data["current_trust_score"] - avg_competitor_score
                
                if vs_avg > 0:
                    st.success(f"Above average by {vs_avg:.1f} points")
                else:
                    st.error(f"Below average by {abs(vs_avg):.1f} points")

# Auto-refresh functionality
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = time.time()

# Auto-refresh every 30 seconds (for demo purposes)
if st.sidebar.button("🔄 Refresh Data"):
    st.session_state.last_refresh = time.time()
    st.rerun()

# Display last update time
st.sidebar.write(f"Last updated: {datetime.fromtimestamp(st.session_state.last_refresh).strftime('%H:%M:%S')}")

if __name__ == "__main__":
    main()