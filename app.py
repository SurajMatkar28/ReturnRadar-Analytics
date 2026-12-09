
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="ReturnRadar | Analytics",
    page_icon="📦",
    layout="wide"
)

# ---------------- CUSTOM STYLING ----------------
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
[data-testid="stMetric"] {
    background-color: #202d42;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #40516b;
}
[data-testid="stMetricLabel"] {
    color: #cbd5e1;
}
[data-testid="stMetricValue"] {
    color: #ffffff;
    font-size: 28px;
    font-weight: 700;
}
h1, h2, h3 {
    color: #e8edf5;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATA LOADING ----------------
BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "processed"

@st.cache_data
def load_csv(filename):
    return pd.read_csv(DATA_PATH / filename)

try:
    df = load_csv("master_order_dataset.csv")
    payments = load_csv("payment_method_analysis.csv")
    regional = load_csv("regional_risk_analysis.csv")
    sellers = load_csv("seller_risk_analysis.csv")
    reviews = load_csv("review_delivery_analysis.csv")
except FileNotFoundError as e:
    st.error(f"Required dataset not found: {e}")
    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.title("📦 ReturnRadar")
st.sidebar.caption("E-commerce Analytics Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Payment Analysis",
        "Customer Experience",
        "Delivery Performance",
        "Regional Analysis",
        "Seller Analysis"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Dataset: Olist Brazilian E-Commerce")
st.sidebar.caption("Period: 2016–2018")

# ---------------- FILTERS ----------------
filtered_df = df.copy()

if "customer_state" in df.columns:
    states = sorted(df["customer_state"].dropna().unique())
    selected_states = st.sidebar.multiselect(
        "Customer State",
        states,
        default=states
    )
    filtered_df = filtered_df[
        filtered_df["customer_state"].isin(selected_states)
    ]

# ---------------- HEADER ----------------
st.title("📦 ReturnRadar")
st.markdown("### E-commerce Delivery & Customer Experience Analytics")
st.caption(
    "Explore delivery reliability, customer satisfaction, "
    "regional performance, seller risk and payment trends."
)

# ---------------- EXECUTIVE OVERVIEW ----------------
if page == "Executive Overview":

    st.subheader("Executive Performance Overview")

    total_orders = filtered_df["order_id"].nunique()
    late_orders = (
        filtered_df["delivery_performance"].eq("Late").sum()
    )
    on_time_orders = total_orders - late_orders
    late_rate = late_orders / total_orders * 100 if total_orders else 0

    avg_rating = filtered_df["average_review_score"].mean()
    median_delivery = filtered_df["delivery_days"].median()

    c1, c2, c3 = st.columns(3)
    c4, c5, c6 = st.columns(3)

    c1.metric("Delivered Orders", f"{total_orders:,}")
    c2.metric("Late Orders", f"{late_orders:,}")
    c3.metric("On-Time / Early", f"{on_time_orders:,}")
    c4.metric("Late Delivery Rate", f"{late_rate:.2f}%")
    c5.metric("Median Delivery Time", f"{median_delivery:.2f} days")
    c6.metric("Average Customer Rating", f"{avg_rating:.2f} / 5")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        delivery_counts = (
            filtered_df["delivery_performance"]
            .value_counts()
            .reset_index()
        )
        delivery_counts.columns = ["Performance", "Orders"]

        fig = px.pie(
            delivery_counts,
            names="Performance",
            values="Orders",
            hole=0.55,
            title="Delivery Performance Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.histogram(
            filtered_df,
            x="delivery_days",
            nbins=30,
            title="Distribution of Delivery Duration",
            labels={"delivery_days": "Delivery Days"}
        )
        st.plotly_chart(fig, use_container_width=True)

# ---------------- PAYMENT ANALYSIS ----------------
elif page == "Payment Analysis":

    st.subheader("Payment Method Analysis")

    total_transactions = payments["total_transactions"].sum()
    total_payment_value = payments["total_payment_value"].sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Payment Transactions", f"{total_transactions:,.0f}")
    c2.metric("Payment Methods", f"{payments['payment_type'].nunique()}")
    c3.metric("Total Payment Value", f"R$ {total_payment_value:,.2f}")

    st.caption("Payment values are in Brazilian Real (BRL).")

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            payments,
            names="payment_type",
            values="total_transactions",
            hole=0.5,
            title="Payment Method Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            payments.sort_values(
                "average_payment_value", ascending=False
            ),
            x="payment_type",
            y="average_payment_value",
            title="Average Payment Value by Method",
            labels={
                "payment_type": "Payment Method",
                "average_payment_value": "Average Value (BRL)"
            }
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Payment Method Details")
    st.dataframe(payments, use_container_width=True)

# ---------------- CUSTOMER EXPERIENCE ----------------
elif page == "Customer Experience":

    st.subheader("Customer Satisfaction Analysis")

    col1, col2 = st.columns(2)

    with col1:
        rating = (
            filtered_df.groupby("delivery_performance")
            ["average_review_score"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            rating,
            x="delivery_performance",
            y="average_review_score",
            color="delivery_performance",
            title="Average Customer Rating by Delivery Performance",
            range_y=[0, 5]
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.histogram(
            filtered_df,
            x="average_review_score",
            nbins=5,
            title="Customer Review Score Distribution",
            labels={"average_review_score": "Average Review Score"}
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Negative Review Analysis")

    review_filtered = reviews.copy()

    if "order_id" in filtered_df.columns:
        review_filtered = review_filtered[
            review_filtered["order_id"].isin(filtered_df["order_id"])
        ]

    review_filtered["negative_review"] = (
        review_filtered["average_review_score"] <= 2
    )

    negative = (
        review_filtered.groupby("delivery_performance")
        .agg(
            Reviewed_Orders=("order_id", "nunique"),
            Negative_Reviews=("negative_review", "sum")
        )
        .reset_index()
    )

    negative["Negative_Review_Rate"] = (
        negative["Negative_Reviews"] /
        negative["Reviewed_Orders"] * 100
    )

    fig = px.bar(
        negative,
        x="delivery_performance",
        y="Negative_Review_Rate",
        color="delivery_performance",
        title="Negative Review Rate by Delivery Performance",
        labels={
            "delivery_performance": "Delivery Performance",
            "Negative_Review_Rate": "Negative Review Rate (%)"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------- DELIVERY PERFORMANCE ----------------
elif page == "Delivery Performance":

    st.subheader("Delivery Performance Analysis")

    col1, col2 = st.columns(2)

    with col1:
        performance = (
            filtered_df["delivery_performance"]
            .value_counts()
            .reset_index()
        )
        performance.columns = ["Performance", "Orders"]

        fig = px.bar(
            performance,
            x="Performance",
            y="Orders",
            color="Performance",
            title="Orders by Delivery Performance"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.histogram(
            filtered_df,
            x="delay_calendar_days",
            color="delivery_performance",
            title="Delivery Delay Distribution",
            labels={"delay_calendar_days": "Days Ahead / Behind Estimate"}
        )
        st.plotly_chart(fig, use_container_width=True)

    monthly = filtered_df.copy()
    monthly["purchase_month"] = pd.to_datetime(
        monthly["order_purchase_timestamp"], errors="coerce"
    ).dt.to_period("M").astype(str)

    trend = (
        monthly.groupby(
            ["purchase_month", "delivery_performance"]
        )["order_id"]
        .nunique()
        .reset_index(name="Orders")
    )

    fig = px.line(
        trend,
        x="purchase_month",
        y="Orders",
        color="delivery_performance",
        title="Monthly Delivery Performance Trend"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Delivery Duration Data")
    st.dataframe(
        filtered_df[
            ["order_id", "delivery_days",
             "delay_calendar_days", "delivery_performance"]
        ].head(100),
        use_container_width=True
    )

# ---------------- REGIONAL ANALYSIS ----------------
elif page == "Regional Analysis":

    st.subheader("Regional Delivery Risk Analysis")

    regional_filtered = regional.copy()

    if selected_states:
        regional_filtered = regional_filtered[
            regional_filtered["customer_state"].isin(selected_states)
        ]
    else:
        regional_filtered = regional_filtered.iloc[0:0]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "High-Risk Regions",
        int((regional_filtered["risk_category"] == "High Risk").sum())
    )
    c2.metric(
        "Medium-Risk Regions",
        int((regional_filtered["risk_category"] == "Medium Risk").sum())
    )
    c3.metric(
        "Low-Risk Regions",
        int((regional_filtered["risk_category"] == "Low Risk").sum())
    )

    fig = px.bar(
        regional_filtered.sort_values(
            "late_delivery_rate_pct", ascending=False
        ),
        x="customer_state",
        y="late_delivery_rate_pct",
        color="risk_category",
        title="Late Delivery Rate by Customer Region",
        labels={
            "customer_state": "Customer State",
            "late_delivery_rate_pct": "Late Delivery Rate (%)"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

    fig = px.pie(
        regional_filtered,
        names="risk_category",
        values="total_orders",
        title="Orders by Regional Risk Category"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Regional Risk Details")
    st.dataframe(regional_filtered, use_container_width=True)

# ---------------- SELLER ANALYSIS ----------------
elif page == "Seller Analysis":

    st.subheader("Seller Delivery Risk Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "High-Risk Sellers",
        int((sellers["risk_category"] == "High Risk").sum())
    )
    c2.metric(
        "Medium-Risk Sellers",
        int((sellers["risk_category"] == "Medium Risk").sum())
    )
    c3.metric(
        "Low-Risk Sellers",
        int((sellers["risk_category"] == "Low Risk").sum())
    )

    col1, col2 = st.columns(2)

    with col1:
        risk_counts = (
            sellers["risk_category"]
            .value_counts()
            .reset_index()
        )
        risk_counts.columns = ["Risk Category", "Sellers"]

        fig = px.pie(
            risk_counts,
            names="Risk Category",
            values="Sellers",
            title="Seller Risk Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        top_sellers = sellers.nlargest(15, "late_delivery_rate_pct")

        fig = px.bar(
            top_sellers,
            x="late_delivery_rate_pct",
            y="seller_city",
            color="risk_category",
            orientation="h",
            title="Top 15 Seller Cities by Late Delivery Rate",
            labels={
                "late_delivery_rate_pct": "Late Delivery Rate (%)",
                "seller_city": "Seller City"
            }
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Seller Risk Details")
    st.dataframe(
        sellers.sort_values(
            "late_delivery_rate_pct", ascending=False
        ),
        use_container_width=True
    )

# ---------------- FOOTER ----------------
st.divider()
st.caption(
    "ReturnRadar | E-commerce Analytics Portfolio Project | "
    "Data source: Olist Brazilian E-Commerce Dataset (2016–2018)"
)
