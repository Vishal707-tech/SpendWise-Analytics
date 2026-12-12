import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="SpendWise Analytics",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

@st.cache_data
def load_data():
    sales = pd.read_csv(
        DATA_DIR / "online_retail_cleaned.csv",
        parse_dates=["InvoiceDate"]
    )
    customers = pd.read_csv(DATA_DIR / "customer_segments.csv")
    forecast = pd.read_csv(
        DATA_DIR / "weekly_forecast.csv",
        parse_dates=["Week"]
    )
    return sales, customers, forecast

st.title("📊 SpendWise Analytics")
st.caption("Retail Sales Intelligence & Customer Analytics")

try:
    sales, customers, forecast = load_data()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Revenue", f"£{sales['Revenue'].sum():,.2f}")
    c2.metric("Total Orders", f"{sales['InvoiceNo'].nunique():,}")
    c3.metric("Unique Customers", f"{sales['CustomerID'].nunique():,}")
    c4.metric("Units Sold", f"{sales['Quantity'].sum():,}")

    st.divider()

    monthly = (
        sales.assign(Month=sales["InvoiceDate"].dt.to_period("M").astype(str))
        .groupby("Month", as_index=False)["Revenue"].sum()
    )

    st.subheader("Monthly Revenue Trend")
    st.plotly_chart(
        px.line(monthly, x="Month", y="Revenue", markers=True),
        use_container_width=True
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Top 10 Products")
        products = (
            sales.groupby("Description")["Revenue"]
            .sum().nlargest(10).reset_index()
        )
        st.plotly_chart(
            px.bar(products, x="Revenue", y="Description", orientation="h"),
            use_container_width=True
        )

    with right:
        st.subheader("Top 10 Countries")
        countries = (
            sales.groupby("Country")["Revenue"]
            .sum().nlargest(10).reset_index()
        )
        st.plotly_chart(
            px.bar(countries, x="Revenue", y="Country", orientation="h"),
            use_container_width=True
        )

    st.divider()

    st.subheader("Customer Segmentation")
    cluster_counts = (
        customers["Cluster"].value_counts()
        .sort_index().reset_index()
    )
    cluster_counts.columns = ["Cluster", "Customers"]

    st.plotly_chart(
        px.bar(cluster_counts, x="Cluster", y="Customers"),
        use_container_width=True
    )

    st.subheader("Weekly Revenue Forecast")
    st.plotly_chart(
        px.line(
            forecast,
            x="Week",
            y=["Actual_Revenue", "Predicted_Revenue"],
            markers=True
        ),
        use_container_width=True
    )

    st.success("SpendWise Analytics loaded successfully!")

except FileNotFoundError as e:
    st.error(f"Required data file is missing: {e}")
except Exception as e:
    st.error(f"Dashboard error: {e}")
