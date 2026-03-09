import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta

# ------------------------------------------------------------------------------
# App Configuration
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="Sales & Marketing Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .kpi-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        margin-bottom: 20px;
    }
    .kpi-title {
        color: #6c757d;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .kpi-value {
        color: #2b2d42;
        font-size: 2rem;
        font-weight: 700;
        transition: color 0.3s ease;
    }
    .kpi-trend-up {
        color: #2a9d8f;
        font-size: 1rem;
        font-weight: 500;
    }
    .kpi-trend-down {
        color: #e63946;
        font-size: 1rem;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# Dynamic Data Generation
# ------------------------------------------------------------------------------
@st.cache_data
def generate_mock_data():
    np.random.seed(42)  # For consistent mock data on reloads
    
    # 1. Sales Data
    date_rng = pd.date_range(start='1/1/2023', end='12/31/2023', freq='D')
    sales_df = pd.DataFrame(date_rng, columns=['date'])
    sales_df['revenue'] = np.random.randint(1000, 5000, size=(len(date_rng)))
    sales_df['orders'] = np.random.randint(10, 50, size=(len(date_rng)))
    sales_df['region'] = np.random.choice(['North', 'South', 'East', 'West'], size=(len(date_rng)))
    sales_df['revenue'] = sales_df['revenue'] + (sales_df.index * 5) # Upward trend
    
    # 2. Marketing Data
    campaigns = ['Summer Promo', 'Black Friday', 'Spring Launch', 'Winter Sale', 'Social Ads', 'Email Drip']
    marketing_df = pd.DataFrame({
        'campaign': campaigns,
        'spend': np.random.randint(5000, 20000, size=len(campaigns)),
        'clicks': np.random.randint(10000, 50000, size=len(campaigns)),
        'conversions': np.random.randint(500, 3000, size=len(campaigns)),
        'region_target': np.random.choice(['All', 'North', 'South', 'East', 'West'], size=len(campaigns))
    })
    marketing_df['cpa'] = marketing_df['spend'] / marketing_df['conversions']
    marketing_df['roi'] = ((marketing_df['conversions'] * 50) - marketing_df['spend']) / marketing_df['spend'] * 100
    
    # 3. Product Data
    products = [f'Product {chr(65+i)}' for i in range(15)] # Product A to O
    product_df = pd.DataFrame({
        'product': products,
        'category': np.random.choice(['Electronics', 'Apparel', 'Home', 'Beauty'], size=len(products)),
        'price': np.random.uniform(20.0, 500.0, size=len(products)),
        'stock': np.random.randint(10, 500, size=len(products)),
        'units_sold': np.random.randint(50, 1500, size=len(products))
    })
    product_df['total_revenue'] = product_df['price'] * product_df['units_sold']
    
    # 4. Customer Feedback
    feedback_df = pd.DataFrame({
        'date': pd.date_range(start='1/1/2023', end='12/31/2023', freq='D').to_list()[:365],
        'sentiment': np.random.choice(['Positive', 'Neutral', 'Negative'], p=[0.6, 0.3, 0.1], size=365),
        'score': np.random.randint(1, 6, size=365),
        'product_category': np.random.choice(['Electronics', 'Apparel', 'Home', 'Beauty'], size=365)
    })
    
    return sales_df, marketing_df, product_df, feedback_df

sales_data, marketing_data, product_data, feedback_data = generate_mock_data()

# ------------------------------------------------------------------------------
# Sidebar Navigation & Dynamic Filters
# ------------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/combo-chart--v1.png", width=60)
    st.title("Interactive Panel")
    
    navigation = st.radio(
        "Navigation",
        ["Dashboard Overview", "Sales Analysis", "Marketing Performance", "Product Details", "Customer Feedback"]
    )
    
    st.markdown("---")
    st.write("### 🎛️ Dynamic Filters")
    
    # Date Filter (Applies to Sales & Feedback)
    min_date = sales_data['date'].min().date()
    max_date = sales_data['date'].max().date()
    date_filter = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Region Filter (Applies to Sales & Marketing)
    all_regions = sales_data['region'].unique().tolist()
    selected_regions = st.multiselect("Select Regions", options=all_regions, default=all_regions)
    
    # Category Filter (Applies to Products & Feedback)
    all_categories = product_data['category'].unique().tolist()
    selected_categories = st.multiselect("Select Categories", options=all_categories, default=all_categories)
    
    st.markdown("---")
    st.write("### 🔍 Specific Product Search")
    search_query = st.text_input("Search for a Product Name", placeholder="e.g. Product A")
    
    # If a user clears all multiselects, fallback to all (to prevent empty data crashes)
    if not selected_regions:
        selected_regions = all_regions
    if not selected_categories:
        selected_categories = all_categories

# ------------------------------------------------------------------------------
# Apply Dynamic Filters to DataFrames
# ------------------------------------------------------------------------------
# 1. Apply Date Filter
if len(date_filter) == 2:
    start_date, end_date = pd.to_datetime(date_filter[0]), pd.to_datetime(date_filter[1])
else:
    start_date, end_date = pd.to_datetime(min_date), pd.to_datetime(max_date)

# 2. Filter Subsets
sales_filtered = sales_data[
    (sales_data['date'] >= start_date) & 
    (sales_data['date'] <= end_date) & 
    (sales_data['region'].isin(selected_regions))
]

marketing_filtered = marketing_data[
    marketing_data['region_target'].isin(selected_regions + ['All'])
]

product_filtered = product_data[
    product_data['category'].isin(selected_categories)
]

# Apply the text search filter to the product data
if search_query:
    product_filtered = product_filtered[
        product_filtered['product'].str.contains(search_query, case=False, na=False)
    ]

feedback_filtered = feedback_data[
    (feedback_data['date'] >= start_date) & 
    (feedback_data['date'] <= end_date) &
    (feedback_data['product_category'].isin(selected_categories))
]

# ------------------------------------------------------------------------------
# 1. Dashboard Overview
# ------------------------------------------------------------------------------
if navigation == "Dashboard Overview":
    st.title("📈 Dynamic Executive Dashboard")
    st.markdown("Metrics recalculate automatically based on sidebar filters.")
    
    # Dynamic KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    dyn_revenue = sales_filtered['revenue'].sum()
    dyn_orders = sales_filtered['orders'].sum()
    dyn_aov = dyn_revenue / dyn_orders if dyn_orders > 0 else 0
    dyn_marketing = marketing_filtered['spend'].sum()
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Selected Revenue</div>
            <div class="kpi-value">${dyn_revenue:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Selected Orders</div>
            <div class="kpi-value">{dyn_orders:,}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Dynamic AOV</div>
            <div class="kpi-value">${dyn_aov:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Campaign Spend</div>
            <div class="kpi-value">${dyn_marketing:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("Filtered Revenue Over Time")
        if not sales_filtered.empty:
            monthly_sales = sales_filtered.set_index('date').resample('ME')['revenue'].sum().reset_index()
            fig_revenue = px.area(
                monthly_sales, x='date', y='revenue',
                labels={'revenue': 'Revenue ($)', 'date': 'Month'},
                color_discrete_sequence=['#4361ee']
            )
            fig_revenue.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=350)
            st.plotly_chart(fig_revenue, width="stretch")
        else:
            st.info("No sales data available for the selected filters.")
            
    with c2:
        st.subheader("Revenue by Selected Region")
        if not sales_filtered.empty:
            region_sales = sales_filtered.groupby('region')['revenue'].sum().reset_index()
            fig_region = px.pie(
                region_sales, values='revenue', names='region', hole=0.4,
                color_discrete_sequence=px.colors.sequential.Teal
            )
            fig_region.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=350)
            st.plotly_chart(fig_region, width="stretch")
        else:
            st.info("No regional data available.")

# ------------------------------------------------------------------------------
# 2. Sales Analysis
# ------------------------------------------------------------------------------
elif navigation == "Sales Analysis":
    st.title("🛒 Dynamic Sales Analysis")
    
    if sales_filtered.empty:
        st.warning("No sales data available for the current filter combination.")
    else:
        tab1, tab2 = st.tabs(["Daily Trends", "Regional Breakdown"])
        
        with tab1:
            st.subheader("Interactive Daily Revenue & Orders")
            fig_sales_dual = go.Figure()
            
            fig_sales_dual.add_trace(go.Bar(
                x=sales_filtered['date'], y=sales_filtered['orders'],
                name='Orders', marker_color='#a2d2ff', yaxis='y2'
            ))
            
            fig_sales_dual.add_trace(go.Scatter(
                x=sales_filtered['date'], y=sales_filtered['revenue'],
                name='Revenue', mode='lines', line=dict(color='#023e8a', width=2)
            ))
            
            fig_sales_dual.update_layout(
                yaxis=dict(title='Revenue ($)', side='left'),
                yaxis2=dict(title='Orders', side='right', overlaying='y'),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                height=500, hovermode="x unified"
            )
            st.plotly_chart(fig_sales_dual, width="stretch")
            
        with tab2:
            st.subheader("Filtered Regional Sales Comparison")
            col1, col2 = st.columns(2)
            with col1:
                region_bar = sales_filtered.groupby('region').agg({'revenue': 'sum', 'orders': 'sum'}).reset_index()
                fig_bar = px.bar(
                    region_bar, x='region', y='revenue', color='region',
                    text_auto='.2s', title="Total Revenue per Region",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                st.plotly_chart(fig_bar, width="stretch")
                
            with col2:
                # Use native dataframe styling
                st.dataframe(
                    region_bar,
                    column_config={
                        "revenue": st.column_config.NumberColumn(format="$%.2f")
                    },
                    width="stretch", hide_index=True, height=400
                )

# ------------------------------------------------------------------------------
# 3. Marketing Performance
# ------------------------------------------------------------------------------
elif navigation == "Marketing Performance":
    st.title("🎯 Targeted Marketing Performance")
    
    if marketing_filtered.empty:
        st.warning("No campaigns ran in the selected regions.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Campaign ROI (Filtered Regions)")
            fig_roi = px.bar(
                marketing_filtered, x='campaign', y='roi', color='roi',
                color_continuous_scale='Greens', labels={'roi': 'ROI (%)'}, text_auto='.1f'
            )
            st.plotly_chart(fig_roi, width="stretch")
            
        with col2:
            st.subheader("Cost Per Acquisition (Dynamic)")
            fig_cpa = px.scatter(
                marketing_filtered, x='spend', y='conversions', size='cpa',
                color='campaign', hover_name='campaign'
            )
            st.plotly_chart(fig_cpa, width="stretch")
            
        st.markdown("### Top Performing Campaigns in View")
        st.dataframe(
            marketing_filtered.sort_values('roi', ascending=False),
            column_config={
                "spend": st.column_config.NumberColumn(format="$%d"),
                "cpa": st.column_config.NumberColumn(format="$%.2f"),
                "roi": st.column_config.NumberColumn(format="%.1f%%")
            },
            width="stretch", hide_index=True
        )

# ------------------------------------------------------------------------------
# 4. Product Details
# ------------------------------------------------------------------------------
elif navigation == "Product Details":
    st.title("📦 Category-Filtered Product Details")
    
    if product_filtered.empty:
        st.warning("No products found for the selected categories.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Products in View", len(product_filtered))
        top_cat = product_filtered.groupby('category')['units_sold'].sum().idxmax() if not product_filtered.empty else "N/A"
        c2.metric("Top Category in View", top_cat)
        top_prod = product_filtered.loc[product_filtered['total_revenue'].idxmax(), 'product'] if not product_filtered.empty else "N/A"
        c3.metric("Highest Grossing Product", top_prod)
        
        st.markdown("---")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("Revenue Contribution (Filtered Tree)")
            fig_prod_rev = px.treemap(
                product_filtered, path=['category', 'product'], values='total_revenue',
                color='total_revenue', color_continuous_scale='Blues'
            )
            st.plotly_chart(fig_prod_rev, width="stretch")
            
        with col2:
            st.subheader("Price vs Units Sold (Zoomable)")
            fig_prod_scatter = px.scatter(
                product_filtered, x='price', y='units_sold', color='category',
                size='total_revenue', hover_name='product'
            )
            st.plotly_chart(fig_prod_scatter, width="stretch")
            
        st.subheader("Dynamic Inventory & Sales Data")
        st.dataframe(
            product_filtered,
            column_config={
                "price": st.column_config.NumberColumn(format="$%.2f"),
                "total_revenue": st.column_config.NumberColumn(format="$%.2f"),
                "stock": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=int(product_filtered['stock'].max())),
                "units_sold": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=int(product_filtered['units_sold'].max()))
            },
            width="stretch", hide_index=True
        )

# ------------------------------------------------------------------------------
# 5. Customer Feedback
# ------------------------------------------------------------------------------
elif navigation == "Customer Feedback":
    st.title("🗣️ Filtered Customer Insights")
    st.markdown("Analyzing sentiment for selected Date Range and Categories.")
    
    if feedback_filtered.empty:
        st.warning("No feedback matched your exact filters.")
    else:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Sentiment Distribution")
            sentiment_counts = feedback_filtered['sentiment'].value_counts().reset_index()
            sentiment_counts.columns = ['sentiment', 'count']
            color_map = {'Positive': '#2a9d8f', 'Neutral': '#e9c46a', 'Negative': '#e76f51'}
            
            fig_sent = px.pie(
                sentiment_counts, values='count', names='sentiment', hole=0.5,
                color='sentiment', color_discrete_map=color_map
            )
            st.plotly_chart(fig_sent, width="stretch")
            
        with col2:
            st.subheader("Score Trend over Selected Period")
            weekly_score = feedback_filtered.set_index('date').resample('W')['score'].mean().reset_index()
            
            # Drop NaN weeks
            weekly_score = weekly_score.dropna()
            
            if not weekly_score.empty:
                fig_score = px.line(
                    weekly_score, x='date', y='score', markers=True, line_shape='spline',
                    labels={'score': 'Avg Score (1-5)', 'date': 'Week'}
                )
                fig_score.update_yaxes(range=[0, 5])
                st.plotly_chart(fig_score, width="stretch")
            else:
                st.info("Not enough data to graph a weekly trend line.")
            
        st.markdown("### Recent Submissions (Dynamic Stream)")
        
        # Display up to 5 actual sample records directly from the dynamically filtered dataframe
        sample_size = min(5, len(feedback_filtered))
        reviews_sample = feedback_filtered.sample(sample_size)
        
        for _, row in reviews_sample.iterrows():
            sent = row['sentiment']
            emoji = "😊" if sent == "Positive" else "😐" if sent == "Neutral" else "😠"
            date_str = pd.to_datetime(row['date']).strftime('%b %d, %Y')
            st.info(f"{emoji} **{sent}** ({row['score']}/5) | *{row['product_category']}* | {date_str} - User feedback recorded.")
