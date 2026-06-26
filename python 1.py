import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales & Revenue Dashboard")

# File Upload
uploaded_file = st.file_uploader(
    "Upload Excel or CSV File",
    type=["csv", "xlsx"]
)

if uploaded_file:

    # Read file
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success("Data Loaded Successfully")

    st.subheader("Data Preview")
    st.dataframe(df.head())

    # Expected columns:
    # Date, Product, Category, Region, Quantity, Revenue

    required_columns = [
        "Date",
        "Product",
        "Category",
        "Region",
        "Quantity",
        "Revenue"
    ]

    missing = [c for c in required_columns if c not in df.columns]

    if missing:
        st.error(
            f"Missing Columns: {', '.join(missing)}"
        )
        st.stop()

    df["Date"] = pd.to_datetime(df["Date"])

    # Sidebar Filters
    st.sidebar.header("Filters")

    category = st.sidebar.multiselect(
        "Category",
        options=df["Category"].unique(),
        default=df["Category"].unique()
    )

    region = st.sidebar.multiselect(
        "Region",
        options=df["Region"].unique(),
        default=df["Region"].unique()
    )

    filtered_df = df[
        (df["Category"].isin(category))
        & (df["Region"].isin(region))
    ]

    # KPIs
    total_revenue = filtered_df["Revenue"].sum()
    total_qty = filtered_df["Quantity"].sum()
    total_orders = len(filtered_df)

    top_product = (
        filtered_df.groupby("Product")["Revenue"]
        .sum()
        .idxmax()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"${total_revenue:,.0f}"
    )

    col2.metric(
        "Total Orders",
        total_orders
    )

    col3.metric(
        "Units Sold",
        f"{total_qty:,.0f}"
    )

    col4.metric(
        "Top Product",
        top_product
    )

    st.markdown("---")

    # Revenue Trend
    st.subheader("Revenue Trend")

    revenue_trend = (
        filtered_df.groupby(
            filtered_df["Date"].dt.to_period("M")
        )["Revenue"]
        .sum()
        .reset_index()
    )

    revenue_trend["Date"] = revenue_trend["Date"].astype(str)

    fig1 = px.line(
        revenue_trend,
        x="Date",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    # Top Products
    st.subheader("Top Products")

    top_products = (
        filtered_df.groupby("Product")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig2 = px.bar(
        top_products,
        x="Product",
        y="Revenue",
        color="Revenue",
        title="Top 10 Products"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # Revenue by Category
    st.subheader("Revenue by Category")

    category_data = (
        filtered_df.groupby("Category")["Revenue"]
        .sum()
        .reset_index()
    )

    fig3 = px.pie(
        category_data,
        names="Category",
        values="Revenue",
        title="Revenue Share by Category"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    # Revenue by Region
    st.subheader("Revenue by Region")

    region_data = (
        filtered_df.groupby("Region")["Revenue"]
        .sum()
        .reset_index()
    )

    fig4 = px.bar(
        region_data,
        x="Region",
        y="Revenue",
        color="Revenue",
        title="Regional Revenue"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    # Detailed Table
    st.subheader("Sales Details")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    csv = filtered_df.to_csv(index=False)

    st.download_button(
        "⬇ Download Filtered Data",
        csv,
        "sales_report.csv",
        "text/csv"
    )

else:
    st.info(
        "Upload a CSV or Excel file to begin analysis."
    )
