import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="E-commerce Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)
# PROFESSIONAL DASHBOARD THEME
st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp {
    background-color: #f1f5f9;
}

/* PAGE SPACING */
.block-container {
    max-width: 1700px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* MAIN TITLE */
h1 {
    color: #0f172a;
    font-size: 32px !important;
    font-weight: 800 !important;
}

/* SECTION HEADINGS */
h2, h3 {
    color: #1e293b;
    font-weight: 700 !important;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #0f172a;
}

[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}

/* SIDEBAR INPUTS */
[data-testid="stSidebar"] input {
    color: #0f172a !important;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    box-shadow: 0px 3px 10px rgba(15, 23, 42, 0.05);
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-size: 14px;
}

[data-testid="stMetricValue"] {
    color: #2563eb !important;
    font-weight: 800;
}

/* CHART CONTAINERS */
[data-testid="stPlotlyChart"] {
    background-color: white;
    border-radius: 12px;
    padding: 10px;
    border: 1px solid #e2e8f0;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 600;
    color: #475569;
}

.stTabs [aria-selected="true"] {
    color: #2563eb !important;
}

/* DOWNLOAD BUTTON */
.stDownloadButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 16px;
    font-weight: 600;
}

.stDownloadButton button:hover {
    background-color: #1d4ed8;
    color: white;
}

/* DIVIDERS */
hr {
    border-color: #e2e8f0;
}

</style>
""", unsafe_allow_html=True)

# DATA LOADING AND CLEANING
@st.cache_data
def load_data():

    df = pd.read_excel(
        "data/online+retail/Online Retail.xlsx"
    )

    df = df.drop_duplicates().copy()

    sales = df[
        (~df["InvoiceNo"].astype(str).str.startswith("C")) &
        (df["Quantity"] > 0) &
        (df["UnitPrice"] > 0)
    ].copy()

    sales = sales.dropna(subset=["Description"])

    sales["Revenue"] = (
        sales["Quantity"] * sales["UnitPrice"]
    )

    sales["InvoiceDate"] = pd.to_datetime(
        sales["InvoiceDate"]
    )

    return sales


try:
    sales = load_data()

except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# SIDEBAR FILTERS
st.sidebar.title("📊 Dashboard Controls")

st.sidebar.caption(
    "Filter the dashboard to explore sales performance."
)

st.sidebar.divider()

# COUNTRY FILTER

countries = sorted(sales["Country"].dropna().unique())

selected_country = st.sidebar.selectbox(
    "Select Country",
    ["All Countries"] + countries
)

# DATE FILTER

min_date = sales["InvoiceDate"].min().date()
max_date = sales["InvoiceDate"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

st.sidebar.divider()

st.sidebar.caption(
    "E-commerce Sales & Customer Insights"
)

# APPLY FILTERS

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_sales = sales[
        (sales["InvoiceDate"] >= pd.Timestamp(start_date)) &
        (sales["InvoiceDate"] < pd.Timestamp(end_date) + pd.Timedelta(days=1))
    ].copy()

else:
    filtered_sales = sales.copy()

if selected_country != "All Countries":

    filtered_sales = filtered_sales[
        filtered_sales["Country"] == selected_country
    ].copy()

# DASHBOARD HEADER
st.title("🛒 E-commerce Intelligence")

st.caption(
    "Sales Performance | Product Insights | Customer Analytics"
)

st.divider()

# EMPTY DATA VALIDATION

if filtered_sales.empty:

    st.warning(
        "No sales data available for the selected filters. "
        "Please change the country or date range."
    )

    st.stop()

# KPI CALCULATIONS
total_revenue = filtered_sales["Revenue"].sum()

total_orders = filtered_sales["InvoiceNo"].nunique()

total_customers = filtered_sales["CustomerID"].nunique()

total_products = filtered_sales["Description"].nunique()

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)

# KPI CARDS
st.markdown("### Business Performance Overview")

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric(
    "Total Revenue",
    f"£{total_revenue:,.0f}"
)

kpi2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

kpi3.metric(
    "Total Customers",
    f"{total_customers:,}"
)

kpi4.metric(
    "Total Products",
    f"{total_products:,}"
)

kpi5.metric(
    "Average Order Value",
    f"£{average_order_value:,.2f}"
)

# BUSINESS INSIGHT CALCULATIONS
filtered_sales["YearMonth"] = (
    filtered_sales["InvoiceDate"]
    .dt.to_period("M")
    .astype(str)
)

filtered_sales["Hour"] = (
    filtered_sales["InvoiceDate"].dt.hour
)

filtered_sales["DayOfWeek"] = (
    filtered_sales["InvoiceDate"].dt.day_name()
)

monthly_revenue = (
    filtered_sales.groupby("YearMonth")["Revenue"]
    .sum()
    .sort_index()
)

best_month = monthly_revenue.idxmax()

peak_hour = (
    filtered_sales.groupby("Hour")["Revenue"]
    .sum()
    .idxmax()
)

top_revenue_country = (
    filtered_sales.groupby("Country")["Revenue"]
    .sum()
    .idxmax()
)

top_5_product_revenue = (
    filtered_sales.groupby("Description")["Revenue"]
    .sum()
    .nlargest(5)
    .sum()
)

top_5_contribution = (
    top_5_product_revenue / total_revenue * 100
    if total_revenue > 0
    else 0
)

best_selling_product = (
    filtered_sales.groupby("Description")["Quantity"]
    .sum()
    .idxmax()
)

# CHART DATA PREPARATION
# MONTHLY REVENUE

monthly_revenue_df = (
    filtered_sales.groupby("YearMonth", as_index=False)
    ["Revenue"].sum()
    .sort_values("YearMonth")
)

# COUNTRY REVENUE

country_revenue = (
    filtered_sales.groupby("Country", as_index=False)
    ["Revenue"].sum()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

# PRODUCT REVENUE

product_revenue = (
    filtered_sales.groupby("Description", as_index=False)
    ["Revenue"].sum()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

# PRODUCT QUANTITY

product_quantity = (
    filtered_sales.groupby("Description", as_index=False)
    ["Quantity"].sum()
    .sort_values("Quantity", ascending=False)
    .head(10)
)

# CUSTOMER REVENUE

customer_revenue = (
    filtered_sales.dropna(subset=["CustomerID"])
    .groupby("CustomerID", as_index=False)
    ["Revenue"].sum()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

# MONTHLY QUANTITY

monthly_quantity = (
    filtered_sales.groupby("YearMonth", as_index=False)
    ["Quantity"].sum()
    .sort_values("YearMonth")
)

# HOURLY REVENUE

hourly_revenue = (
    filtered_sales.groupby("Hour", as_index=False)
    ["Revenue"].sum()
    .sort_values("Hour")
)

# HOURLY QUANTITY

hourly_quantity = (
    filtered_sales.groupby("Hour", as_index=False)
    ["Quantity"].sum()
    .sort_values("Hour")
)

# WEEKDAY REVENUE

weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekday_revenue = (
    filtered_sales.groupby("DayOfWeek", as_index=False)
    ["Revenue"].sum()
)

weekday_revenue["DayOfWeek"] = pd.Categorical(
    weekday_revenue["DayOfWeek"],
    categories=weekday_order,
    ordered=True
)

weekday_revenue = weekday_revenue.sort_values("DayOfWeek")

# ORDER REVENUE DISTRIBUTION

order_revenue = (
    filtered_sales.groupby("InvoiceNo", as_index=False)
    ["Revenue"].sum()
)

# CREATE CHARTS
fig_revenue = px.line(
    monthly_revenue_df,
    x="YearMonth",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend",
    labels={
        "YearMonth": "Month",
        "Revenue": "Revenue (£)"
    }
)

fig_country = px.bar(
    country_revenue,
    x="Revenue",
    y="Country",
    orientation="h",
    title="Top 10 Countries by Revenue",
    labels={"Revenue": "Revenue (£)"},
    color="Revenue",
    color_continuous_scale="Blues"
)

fig_country.update_yaxes(categoryorder="total ascending")

fig_products = px.bar(
    product_revenue,
    x="Revenue",
    y="Description",
    orientation="h",
    title="Top 10 Products by Revenue",
    labels={"Revenue": "Revenue (£)"},
    color="Revenue",
    color_continuous_scale="Teal"
)

fig_products.update_yaxes(categoryorder="total ascending")

fig_quantity_products = px.bar(
    product_quantity,
    x="Quantity",
    y="Description",
    orientation="h",
    title="Top 10 Products by Quantity",
    labels={"Quantity": "Units Sold"},
    color="Quantity",
    color_continuous_scale="Blues"
)

fig_quantity_products.update_yaxes(categoryorder="total ascending")

fig_customers = px.bar(
    customer_revenue,
    x="Revenue",
    y="CustomerID",
    orientation="h",
    title="Top 10 Customers by Revenue",
    labels={
        "Revenue": "Revenue (£)",
        "CustomerID": "Customer ID"
    },
    color="Revenue",
    color_continuous_scale="Teal"
)

fig_customers.update_yaxes(categoryorder="total ascending")

fig_monthly_quantity = px.line(
    monthly_quantity,
    x="YearMonth",
    y="Quantity",
    markers=True,
    title="Monthly Quantity Sold",
    labels={
        "YearMonth": "Month",
        "Quantity": "Units Sold"
    }
)

fig_hourly = px.bar(
    hourly_revenue,
    x="Hour",
    y="Revenue",
    title="Revenue by Hour",
    labels={
        "Hour": "Hour of Day",
        "Revenue": "Revenue (£)"
    }
)

fig_hourly_quantity = px.bar(
    hourly_quantity,
    x="Hour",
    y="Quantity",
    title="Quantity Sold by Hour",
    labels={
        "Hour": "Hour of Day",
        "Quantity": "Units Sold"
    }
)

fig_distribution = px.histogram(
    order_revenue,
    x="Revenue",
    nbins=40,
    title="Order Revenue Distribution",
    labels={"Revenue": "Order Revenue (£)"}
)

fig_weekday = px.bar(
    weekday_revenue,
    x="DayOfWeek",
    y="Revenue",
    title="Revenue by Day of Week",
    labels={
        "DayOfWeek": "Day",
        "Revenue": "Revenue (£)"
    }
)

# COMMON CHART STYLING

all_charts = [
    fig_revenue,
    fig_country,
    fig_products,
    fig_quantity_products,
    fig_customers,
    fig_monthly_quantity,
    fig_hourly,
    fig_hourly_quantity,
    fig_distribution,
    fig_weekday
]

for fig in all_charts:

    fig.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=65, b=30),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial",
            size=12,
            color="#334155"
        ),
        title=dict(
            font=dict(
                size=16,
                color="#0f172a"
            ),
            x=0.02
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#e2e8f0",
            zeroline=False
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False
        ),
        coloraxis_showscale=False
    )


# =========================================================
# DASHBOARD TABS
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "📈 Overview",
    "🛍️ Products & Customers",
    "⏰ Sales Behavior"
])


# =========================================================
# TAB 1: OVERVIEW
# =========================================================

with tab1:

    st.markdown("### Sales Performance Overview")

    left_col, right_col = st.columns([2.2, 1])

    with left_col:

        st.plotly_chart(
            fig_revenue,
            use_container_width=True
        )

    with right_col:

        st.markdown("#### 💡 Business Highlights")

        st.metric(
            "Highest Revenue Month",
            best_month
        )

        st.metric(
            "Peak Sales Hour",
            f"{peak_hour}:00"
        )

        st.metric(
            "Top 5 Products Revenue Share",
            f"{top_5_contribution:.1f}%"
        )

        st.markdown(
            f"""
            <div style="
                background-color: #eff6ff;
                padding: 18px;
                border-radius: 10px;
                border-left: 4px solid #2563eb;
                margin-top: 12px;
            ">
                <p style="color:#64748b; margin:0; font-size:13px;">
                    LEADING MARKET
                </p>
                <h3 style="color:#1e40af; margin:5px 0;">
                    {top_revenue_country}
                </h3>
                <p style="color:#475569; margin:0; font-size:13px;">
                    Highest revenue contribution by country
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.markdown("### Revenue Distribution")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            fig_country,
            use_container_width=True
        )

    with col2:

        st.plotly_chart(
            fig_products,
            use_container_width=True
        )


# =========================================================
# TAB 2: PRODUCTS AND CUSTOMERS
# =========================================================

with tab2:

    st.markdown("### Product & Customer Performance")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            fig_quantity_products,
            use_container_width=True
        )

    with col2:

        st.plotly_chart(
            fig_customers,
            use_container_width=True
        )

    st.divider()

    st.markdown("### Product Insight")

    st.info(
        f"The best-selling product by quantity is "
        f"**{best_selling_product}**."
    )


# =========================================================
# TAB 3: SALES BEHAVIOR
# =========================================================

with tab3:

    st.markdown("### Sales Behavior Analysis")

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            fig_monthly_quantity,
            use_container_width=True
        )

    with col2:

        st.plotly_chart(
            fig_hourly_quantity,
            use_container_width=True
        )

    col3, col4 = st.columns(2)

    with col3:

        st.plotly_chart(
            fig_weekday,
            use_container_width=True
        )

    with col4:

        st.plotly_chart(
            fig_distribution,
            use_container_width=True
        )

    st.divider()

    st.markdown("### Hourly Revenue Performance")

    st.plotly_chart(
        fig_hourly,
        use_container_width=True
    )


# =========================================================
# DOWNLOAD FILTERED DATA
# =========================================================

st.divider()

st.markdown("### Export Filtered Sales Data")

csv_data = filtered_sales.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Sales Data (CSV)",
    data=csv_data,
    file_name="filtered_ecommerce_sales.csv",
    mime="text/csv"
)

st.caption(
    "E-commerce Intelligence Dashboard | Built with Python, "
    "Pandas, Streamlit and Plotly"
)
