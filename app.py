# app.py
# Complete Streamlit application for Data Support Engineer portfolio

import streamlit as st
import pandas as pd
import duckdb
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import random

# Page configuration
st.set_page_config(
    page_title="DataTrust - E-Commerce Data Quality Engine",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #2C3E50;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .ticket-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    .status-open { border-left-color: #f39c12; }
    .status-progress { border-left-color: #3498db; }
    .status-resolved { border-left-color: #2ecc71; }
    .status-escalated { border-left-color: #e74c3c; }
    </style>
""", unsafe_allow_html=True)

# ============================================
# DATA GENERATION FUNCTIONS
# ============================================

@st.cache_data(ttl=3600)
def generate_ecommerce_data(num_orders=5000, seed=42):
    """Generate realistic e-commerce data with intentional quality issues"""
    np.random.seed(seed)
    random.seed(seed)
    
    products = {
        'P001': {'name': 'Laptop Pro', 'category': 'Electronics', 'price': 1299.99},
        'P002': {'name': 'Wireless Mouse', 'category': 'Electronics', 'price': 29.99},
        'P003': {'name': 'Desk Chair', 'category': 'Furniture', 'price': 249.99},
        'P004': {'name': 'Coffee Mug', 'category': 'Kitchen', 'price': 12.99},
        'P005': {'name': 'Notebook Set', 'category': 'Office', 'price': 19.99},
        'P006': {'name': 'USB-C Cable', 'category': 'Electronics', 'price': 15.99},
        'P007': {'name': 'Desk Lamp', 'category': 'Furniture', 'price': 45.99},
        'P008': {'name': 'Water Bottle', 'category': 'Kitchen', 'price': 24.99},
    }
    
    orders = []
    customers = [f'CUST{str(i).zfill(4)}' for i in range(1, 201)]
    
    for i in range(num_orders):
        order_date = datetime.now() - timedelta(days=np.random.randint(0, 90))
        customer = np.random.choice(customers)
        num_items = np.random.randint(1, 4)
        selected_products = np.random.choice(list(products.keys()), num_items, replace=False)
        order_id = f'ORD{str(i+1).zfill(5)}'
        
        for product_id in selected_products:
            product = products[product_id]
            quantity = np.random.randint(1, 3)
            
            order = {
                'order_id': order_id,
                'customer_id': customer,
                'product_id': product_id,
                'product_name': product['name'],
                'category': product['category'],
                'order_date': order_date,
                'quantity': quantity,
                'unit_price': product['price'],
                'total_amount': product['price'] * quantity,
                'payment_method': np.random.choice(['Credit Card', 'PayPal', 'Bank Transfer']),
                'status': np.random.choice(['Delivered', 'Shipped', 'Pending', 'Cancelled'])
            }
            
            if np.random.random() < 0.03:
                order['total_amount'] = None
            if np.random.random() < 0.02:
                orders.append(order.copy())
            if np.random.random() < 0.01:
                order['unit_price'] = -order['unit_price']
                
            orders.append(order)
    
    return pd.DataFrame(orders)

@st.cache_data(ttl=3600)
def generate_support_tickets(num_tickets=20):
    """Generate mock support tickets"""
    templates = [
        "Power BI report showing incorrect sales for {region} region",
        "Dashboard '{dashboard}' not loading properly",
        "Revenue numbers don't match source CRM data for {date}",
        "Missing data for customer {customer} in warehouse",
        "Duplicated records in {table} table",
        "Data quality alert: {alert_type} threshold exceeded",
        "Pipeline failure at {step} step",
        "Schema mismatch between source and target for {table}"
    ]
    
    regions = ['North', 'South', 'East', 'West']
    dashboards = ['Sales Dashboard', 'Operations Dashboard', 'Marketing Analytics']
    dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, 15)]
    customers = [f'CUST{str(i).zfill(4)}' for i in range(1, 11)]
    tables = ['orders', 'customers', 'products', 'inventory', 'transactions']
    alert_types = ['Null values', 'Negative values', 'Outliers', 'Volume drop']
    steps = ['Extract', 'Transform', 'Load', 'Validation']
    priorities = ['Low', 'Medium', 'High', 'Critical']
    statuses = ['Open', 'In Progress', 'Resolved', 'Escalated']
    categories = ['Data Quality', 'Performance', 'Pipeline', 'Reporting']
    
    tickets = []
    for i in range(num_tickets):
        template = np.random.choice(templates)
        ticket = {
            'ticket_id': f'TICK{str(i+1).zfill(4)}',
            'title': template.format(
                region=np.random.choice(regions),
                dashboard=np.random.choice(dashboards),
                date=np.random.choice(dates),
                customer=np.random.choice(customers),
                table=np.random.choice(tables),
                alert_type=np.random.choice(alert_types),
                step=np.random.choice(steps)
            ),
            'priority': np.random.choice(priorities),
            'status': np.random.choice(statuses),
            'created_date': datetime.now() - timedelta(days=np.random.randint(0, 14)),
            'category': np.random.choice(categories),
            'assignee': f'Engineer_{np.random.randint(1, 5)}',
            'description': f"Detailed analysis needed for this issue. Please investigate thoroughly."
        }
        tickets.append(ticket)
    
    return pd.DataFrame(tickets)

# ============================================
# INITIALIZE DATA
# ============================================

st.markdown('<h1 class="main-header">🔍 DataTrust: E-Commerce Data Quality Engine</h1>', unsafe_allow_html=True)

# Load data
if 'orders_df' not in st.session_state:
    with st.spinner('Generating e-commerce data...'):
        st.session_state.orders_df = generate_ecommerce_data(5000)
        st.session_state.conn = duckdb.connect(':memory:')
        
        # --- FIX: Assign to local variable so DuckDB can read it safely ---
        df_for_duckdb = st.session_state.orders_df
        st.session_state.conn.execute("CREATE TABLE orders AS SELECT * FROM df_for_duckdb")
        # -----------------------------------------------------------------
        
        st.session_state.tickets_df = generate_support_tickets(20)

orders_df = st.session_state.orders_df
conn = st.session_state.conn
tickets_df = st.session_state.tickets_df

# ============================================
# SIDEBAR NAVIGATION
# ============================================

st.sidebar.image("https://img.icons8.com/fluency/96/000000/database.png", width=80)
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select View",
    ["📊 Dashboard Overview", "🔍 SQL Validation", "📋 Data Quality Audit", "🎫 Ticket Queue", "🔗 Discrepancy Analysis"]
)

st.sidebar.markdown("---")
st.sidebar.info("""
**Data Support Engineer Demo** *E-Commerce Data Quality Platform*

- 🛒 5,000+ order lines
- 🔍 Built-in quality issues
- 🎫 20+ support tickets
- ⚡ Real-time SQL validation
""")

# ============================================
# PAGE 1: DASHBOARD OVERVIEW
# ============================================

if page == "📊 Dashboard Overview":
    st.header("📊 Dashboard Overview")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Orders", f"{len(orders_df):,}", "3% this month")
    with col2:
        total_revenue = orders_df['total_amount'].sum() if orders_df['total_amount'].notna().any() else 0
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    with col3:
        unique_customers = orders_df['customer_id'].nunique()
        st.metric("Unique Customers", f"{unique_customers:,}")
    with col4:
        status_counts = orders_df['status'].value_counts()
        delivered = status_counts.get('Delivered', 0)
        st.metric("Delivered Orders", f"{delivered:,}", f"{delivered/len(orders_df)*100:.1f}% of total")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Revenue by Category")
        category_revenue = orders_df.groupby('category')['total_amount'].sum().reset_index()
        fig = px.pie(category_revenue, values='total_amount', names='category', 
                     title='Revenue Distribution by Category')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Order Status Distribution")
        status_data = orders_df['status'].value_counts().reset_index()
        status_data.columns = ['status', 'count']
        fig = px.bar(status_data, x='status', y='count', color='status',
                     title='Orders by Status')
        st.plotly_chart(fig, use_container_width=True)
    
    # Time series
    st.subheader("Daily Order Volume")
    daily_orders = orders_df.groupby(orders_df['order_date'].dt.date).size().reset_index()
    daily_orders.columns = ['date', 'order_count']
    fig = px.line(daily_orders, x='date', y='order_count', title='Daily Order Count')
    st.plotly_chart(fig, use_container_width=True)
    
    # Data quality summary
    st.subheader("⚠️ Data Quality Alerts")
    alerts = []
    null_count = orders_df['total_amount'].isna().sum()
    if null_count > 0:
        alerts.append(f"🔴 {null_count} records with null total_amount")
    dup_count = len(orders_df) - len(orders_df.drop_duplicates())
    if dup_count > 0:
        alerts.append(f"🟡 {dup_count} duplicate records detected")
    neg_count = (orders_df['unit_price'] < 0).sum()
    if neg_count > 0:
        alerts.append(f"🔴 {neg_count} records with negative prices")
    
    if alerts:
        for alert in alerts:
            st.warning(alert)
    else:
        st.success("✅ No data quality issues detected!")

# ============================================
# PAGE 2: SQL VALIDATION
# ============================================

elif page == "🔍 SQL Validation":
    st.header("🔍 SQL Validation Playground")
    
    st.markdown("""
    **Write and execute SQL queries against the e-commerce data warehouse**
    *Demonstrates ability to write complex queries (joins, aggregations, window functions)*
    """)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        sql_query = st.text_area(
            "SQL Query",
            height=200,
            value="""-- Example: Find top customers by revenue
SELECT 
    customer_id,
    COUNT(*) as order_count,
    SUM(total_amount) as total_spent,
    AVG(total_amount) as avg_order_value,
    DENSE_RANK() OVER (ORDER BY SUM(total_amount) DESC) as revenue_rank
FROM orders
WHERE total_amount IS NOT NULL AND total_amount > 0
GROUP BY customer_id
HAVING COUNT(*) > 5
ORDER BY total_spent DESC
LIMIT 10"""
        )
    
    with col2:
        st.subheader("Quick Queries")
        if st.button("📊 Category Performance"):
            sql_query = """SELECT 
                category,
                COUNT(*) as order_count,
                SUM(total_amount) as revenue,
                AVG(total_amount) as avg_order_value,
                DENSE_RANK() OVER (ORDER BY SUM(total_amount) DESC) as rank
            FROM orders 
            WHERE total_amount IS NOT NULL
            GROUP BY category"""
        
        if st.button("📈 Monthly Trends"):
            sql_query = """SELECT 
                DATE_TRUNC('month', order_date) as month,
                COUNT(*) as order_count,
                SUM(total_amount) as revenue,
                AVG(total_amount) as avg_order_value
            FROM orders
            WHERE total_amount IS NOT NULL
            GROUP BY month
            ORDER BY month DESC"""
        
        if st.button("🔍 Duplicate Check"):
            sql_query = """SELECT 
                order_id,
                product_id,
                COUNT(*) as duplicate_count
            FROM orders
            GROUP BY order_id, product_id
            HAVING COUNT(*) > 1"""
    
    if st.button("▶️ Execute Query"):
        try:
            result_df = conn.execute(sql_query).fetchdf()
            st.success(f"✅ Query executed successfully! {len(result_df)} rows returned.")
            st.dataframe(result_df, use_container_width=True)
            
            # Chart option
            if len(result_df) > 0 and len(result_df.columns) >= 2:
                st.subheader("📊 Visualization")
                numeric_cols = result_df.select_dtypes(include=[np.number]).columns.tolist()
                if numeric_cols:
                    chart_type = st.selectbox("Select chart type", ["Line", "Bar", "Area"])
                    x_axis = st.selectbox("X-axis", result_df.columns)
                    y_axis = st.selectbox("Y-axis", numeric_cols)
                    
                    if chart_type == "Line":
                        fig = px.line(result_df, x=x_axis, y=y_axis)
                    elif chart_type == "Bar":
                        fig = px.bar(result_df, x=x_axis, y=y_axis)
                    else:
                        fig = px.area(result_df, x=x_axis, y=y_axis)
                    
                    st.plotly_chart(fig, use_container_width=True)
        
        except Exception as e:
            st.error(f"❌ Query error: {str(e)}")

# ============================================
# PAGE 3: DATA QUALITY AUDIT
# ============================================

elif page == "📋 Data Quality Audit":
    st.header("📋 Data Quality Audit - Report Card")
    
    st.markdown("""
    **Automated data quality checks and health metrics**
    *Demonstrates ability to execute routine data-quality audits*
    """)
    
    if st.button("🔄 Run Full Audit"):
        with st.spinner("Running comprehensive data quality audit..."):
            # Completeness
            completeness = (orders_df['total_amount'].notna().sum() / len(orders_df)) * 100
            
            # Duplicates
            duplicate_rate = ((len(orders_df) - len(orders_df.drop_duplicates())) / len(orders_df)) * 100
            
            # Schema
            expected_columns = ['order_id', 'customer_id', 'product_id', 'product_name', 
                               'category', 'order_date', 'quantity', 'unit_price', 
                               'total_amount', 'payment_method', 'status']
            missing_cols = [col for col in expected_columns if col not in orders_df.columns]
            
            # Revenue anomalies
            negative_prices = (orders_df['unit_price'] < 0).sum()
            zero_prices = (orders_df['unit_price'] == 0).sum()
            
            # Outliers using IQR
            q1 = orders_df['total_amount'].quantile(0.25)
            q3 = orders_df['total_amount'].quantile(0.75)
            iqr = q3 - q1
            outliers = ((orders_df['total_amount'] < (q1 - 1.5 * iqr)) | 
                       (orders_df['total_amount'] > (q3 + 1.5 * iqr))).sum()
            
            # Display report cards
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Data Completeness")
                st.metric("Complete Records", f"{completeness:.1f}%", 
                         f"{100-completeness:.1f}% missing")
                
                st.subheader("🔄 Data Uniqueness")
                st.metric("Duplicate Rate", f"{duplicate_rate:.2f}%")
                
                st.subheader("📋 Schema Validation")
                if missing_cols:
                    st.error(f"Missing columns: {', '.join(missing_cols)}")
                else:
                    st.success("✅ All expected columns present")
            
            with col2:
                st.subheader("💰 Revenue Quality")
                st.metric("Negative Prices", negative_prices, "Critical" if negative_prices > 0 else "OK")
                st.metric("Zero Prices", zero_prices)
                st.metric("Revenue Outliers", outliers, f"{outliers/len(orders_df)*100:.1f}% of records")
            
            # Detailed audit table
            st.subheader("📋 Audit Details")
            audit_data = {
                'Metric': ['Total Records', 'Missing Values', 'Duplicate Records', 
                          'Negative Prices', 'Zero Prices', 'Outliers', 
                          'Unique Customers', 'Unique Products'],
                'Count': [len(orders_df), 
                         orders_df['total_amount'].isna().sum(),
                         len(orders_df) - len(orders_df.drop_duplicates()),
                         negative_prices, zero_prices, outliers,
                         orders_df['customer_id'].nunique(),
                         orders_df['product_id'].nunique()],
                'Status': ['✅', '⚠️' if orders_df['total_amount'].isna().sum() > 0 else '✅',
                          '⚠️' if (len(orders_df) - len(orders_df.drop_duplicates())) > 0 else '✅',
                          '❌' if negative_prices > 0 else '✅',
                          '⚠️' if zero_prices > 0 else '✅',
                          '⚠️' if outliers > 0 else '✅',
                          '✅', '✅']
            }
            audit_df = pd.DataFrame(audit_data)
            st.dataframe(audit_df, use_container_width=True)
            
            # Recommendations
            st.subheader("💡 Recommendations")
            if duplicate_rate > 1:
                st.warning("High duplicate rate detected. Consider implementing deduplication logic.")
            if completeness < 95:
                st.warning("Data completeness below 95%. Investigate missing value patterns.")
            if negative_prices > 0:
                st.error(f"Found {negative_prices} records with negative prices. Immediate action required!")

# ============================================
# PAGE 4: TICKET QUEUE
# ============================================

elif page == "🎫 Ticket Queue":
    st.header("🎫 Support Ticket Queue")
    
    st.markdown("""
    **Triage, investigate, and resolve data support tickets**
    *Demonstrates ability to respond to and resolve incoming support tickets*
    """)
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        priority_filter = st.multiselect("Priority", tickets_df['priority'].unique(), 
                                        tickets_df['priority'].unique())
    with col2:
        status_filter = st.multiselect("Status", tickets_df['status'].unique(),
                                      tickets_df['status'].unique())
    with col3:
        category_filter = st.multiselect("Category", tickets_df['category'].unique(),
                                        tickets_df['category'].unique())
    
    # Filter tickets
    filtered_tickets = tickets_df[
        (tickets_df['priority'].isin(priority_filter)) &
        (tickets_df['status'].isin(status_filter)) &
        (tickets_df['category'].isin(category_filter))
    ]
    
    # Display tickets
    st.subheader(f"📋 {len(filtered_tickets)} Tickets")
    
    for idx, ticket in filtered_tickets.iterrows():
        status_class = {
            'Open': 'status-open',
            'In Progress': 'status-progress', 
            'Resolved': 'status-resolved',
            'Escalated': 'status-escalated'
        }.get(ticket['status'], '')
        
        with st.container():
            st.markdown(f"""
            <div class="ticket-card {status_class}">
                <div style="display: flex; justify-content: space-between;">
                    <div>
                        <strong>{ticket['ticket_id']}</strong> - <strong>{ticket['priority']}</strong> - 
                        <span style="color: #666;">{ticket['category']}</span>
                    </div>
                    <div>
                        <span style="background: #f0f0f0; padding: 2px 8px; border-radius: 12px;">
                            {ticket['status']}
                        </span>
                    </div>
                </div>
                <div style="margin-top: 8px;">
                    {ticket['title']}
                </div>
                <div style="margin-top: 4px; font-size: 0.85rem; color: #666;">
                    Assigned: {ticket['assignee']} | Created: {ticket['created_date'].strftime('%Y-%m-%d %H:%M')}
                </div>
                <div style="margin-top: 8px;">
                    <button style="background: #667eea; color: white; border: none; padding: 4px 12px; border-radius: 4px; cursor: pointer;">
                        View Details
                    </button>
                    <button style="background: #2ecc71; color: white; border: none; padding: 4px 12px; border-radius: 4px; cursor: pointer; margin-left: 8px;">
                        Resolve
                    </button>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Ticket analytics
    st.subheader("📊 Ticket Analytics")
    col1, col2 = st.columns(2)
    
    with col1:
        priority_counts = tickets_df['priority'].value_counts().reset_index()
        priority_counts.columns = ['priority', 'count']
        fig = px.bar(priority_counts, x='priority', y='count', color='priority',
                     title='Tickets by Priority')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        status_counts = tickets_df['status'].value_counts().reset_index()
        status_counts.columns = ['status', 'count']
        fig = px.pie(status_counts, values='count', names='status', 
                     title='Ticket Status Distribution')
        st.plotly_chart(fig, use_container_width=True)

# ============================================
# PAGE 5: DISCREPANCY ANALYSIS
# ============================================

elif page == "🔗 Discrepancy Analysis":
    st.header("🔗 Source-to-Warehouse Discrepancy Analysis")
    
    st.markdown("""
    **Compare source systems with warehouse data to find discrepancies**
    *Demonstrates ability to investigate data discrepancies between systems*
    """)
    
    # Generate source and warehouse data
    source_data = orders_df.copy()
    warehouse_data = orders_df.copy()
    
    # Introduce discrepancies
    if st.button("🔄 Generate Discrepancy Analysis"):
        with st.spinner("Analyzing source vs warehouse data..."):
            # Introduce intentional discrepancies
            sample_size = min(50, len(warehouse_data))
            indices_to_modify = np.random.choice(warehouse_data.index, sample_size, replace=False)
            warehouse_data.loc[indices_to_modify, 'total_amount'] = \
                warehouse_data.loc[indices_to_modify, 'total_amount'] * np.random.uniform(0.5, 1.5)
            
            # Compare
            source_agg = source_data.groupby('order_id')['total_amount'].sum().reset_index()
            warehouse_agg = warehouse_data.groupby('order_id')['total_amount'].sum().reset_index()
            
            comparison = source_agg.merge(warehouse_agg, on='order_id', 
                                         suffixes=('_source', '_warehouse'))
            comparison['difference'] = comparison['total_amount_source'] - comparison['total_amount_warehouse']
            comparison['abs_difference'] = abs(comparison['difference'])
            
            discrepancies = comparison[comparison['abs_difference'] > 0.01].copy()
            discrepancies['pct_diff'] = (discrepancies['difference'] / discrepancies['total_amount_source']) * 100
            
            # Display metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Orders Compared", len(comparison))
            with col2:
                st.metric("Discrepancies Found", len(discrepancies))
            with col3:
                avg_diff = discrepancies['abs_difference'].mean() if len(discrepancies) > 0 else 0
                st.metric("Average Discrepancy", f"${avg_diff:.2f}")
            
            if len(discrepancies) > 0:
                st.subheader("🔍 Discrepancy Details")
                st.dataframe(discrepancies[['order_id', 'total_amount_source', 
                                           'total_amount_warehouse', 'pct_diff']].head(20),
                           use_container_width=True)
                
                # Visualization
                st.subheader("📊 Discrepancy Distribution")
                fig = px.histogram(discrepancies, x='pct_diff', nbins=30,
                                   title='Distribution of Percentage Differences')
                st.plotly_chart(fig, use_container_width=True)
                
                # Recommendations
                st.subheader("💡 Root Cause Analysis")
                if len(discrepancies) > 10:
                    st.warning("High number of discrepancies detected. Check ETL pipeline.")
                elif len(discrepancies) > 0:
                    st.info(f"Found {len(discrepancies)} discrepancies. Investigate specific orders shown above.")
                else:
                    st.success("No discrepancies found. Data is consistent!")
            else:
                st.success("✅ No discrepancies found! Source and warehouse data are consistent.")