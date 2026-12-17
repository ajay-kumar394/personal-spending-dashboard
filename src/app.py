import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Personal Spending Dashboard", layout="wide", initial_sidebar_state="expanded")
st.title("Personal Spending Dashboard")
st.caption("Interactive tracker for spending categories, monthly budgets, cash flow, and savings goals.")

# Sidebar: Optional CSV Upload
st.sidebar.header("Data Source")
uploaded_file = st.sidebar.file_uploader("Upload anonymized CSV (optional)", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    df["Date"] = pd.to_datetime(df["Date"])
    if "Month" not in df.columns:
        df["Month"] = df["Date"].dt.strftime("%Y-%m")
    if "Day_Type" not in df.columns:
        df["Day_Type"] = df["Date"].dt.dayofweek.apply(lambda d: "Weekend" if d >= 5 else "Weekday")
    st.sidebar.success("Loaded uploaded CSV!")
else:
    df = pd.read_csv("data/transactions_clean.csv")
    df["Date"] = pd.to_datetime(df["Date"])

# Sidebar: Filters & Goals
st.sidebar.header("Filters & Goals")
months = sorted(df["Month"].unique())
selected_month = st.sidebar.selectbox("Select Month", months, index=len(months) - 1)
savings_goal = st.sidebar.number_input("Monthly Savings Goal (₹)", value=5000, step=500, min_value=500)

all_categories = sorted(df[df["Type"] == "Expense"]["Category"].dropna().unique())
selected_cats = st.sidebar.multiselect("Filter Categories", all_categories, default=all_categories)

if "Payment_Mode" in df.columns:
    all_modes = sorted(df[df["Type"] == "Expense"]["Payment_Mode"].dropna().unique())
    selected_modes = st.sidebar.multiselect("Filter Payment Mode", all_modes, default=all_modes)
else:
    selected_modes = None

# Monthly Budgets (₹)
budgets = {
    "Rent": 8000,
    "Food": 5000,
    "Transport": 3000,
    "Utilities": 2500,
    "Shopping": 4000,
    "Entertainment": 2000
}

# Filter Data
month_df = df[df["Month"] == selected_month]
expenses_df = month_df[(month_df["Type"] == "Expense") & (month_df["Category"].isin(selected_cats))]
if selected_modes is not None:
    expenses_df = expenses_df[expenses_df["Payment_Mode"].isin(selected_modes)]

income_total = month_df[month_df["Type"] == "Income"]["Amount"].sum()
expense_total = expenses_df["Amount"].sum()
net_savings = income_total - expense_total

# 1. Top KPI Cards
col1, col2, col3 = st.columns(3)
col1.metric("Total Income", f"₹{income_total:,.0f}")
col2.metric("Total Expenses", f"₹{expense_total:,.0f}")
col3.metric("Net Savings", f"₹{net_savings:,.0f}")

# 2. Budget Alerts
st.subheader("Budget Alerts")
cat_spend = expenses_df.groupby("Category")["Amount"].sum()
over_budget = []
for cat, limit in budgets.items():
    if cat in selected_cats:
        spent = cat_spend.get(cat, 0)
        if spent > limit:
            over_budget.append(f"**{cat}**: Spent ₹{spent:,.0f} (Budget ₹{limit:,.0f} — over by ₹{spent - limit:,.0f})")

if over_budget:
    for msg in over_budget:
        st.error(f"Over budget in {msg}")
else:
    st.success("All selected categories are within budget this month!")

# 3. Row 1: Category Donut Chart + Savings Goal Progress
left, right = st.columns(2)
with left:
    st.subheader("Spending by Category")
    if not expenses_df.empty:
        top_cat = cat_spend.idxmax()
        top_share = (cat_spend.max() / expense_total) * 100
        st.caption(f"Insight: **{top_cat}** is your largest expense this month ({top_share:.1f}% of total spend).")
        fig_donut = px.pie(
            expenses_df,
            values="Amount",
            names="Category",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        st.plotly_chart(fig_donut, width="stretch")
    else:
        st.info("No expense records match the selected filters.")

with right:
    st.subheader("Savings Goal Progress")
    progress = min(max(net_savings / savings_goal, 0.0), 1.0)
    st.progress(progress)
    st.write(f"Saved **₹{net_savings:,.0f}** out of **₹{savings_goal:,.0f}** goal ({progress * 100:.1f}%)")
    if net_savings >= savings_goal:
        st.success("Savings goal achieved for this month!")
    else:
        st.warning(f"₹{savings_goal - net_savings:,.0f} more needed to reach your goal.")

    if "Day_Type" in expenses_df.columns and not expenses_df.empty:
        st.markdown("**Weekday vs. Weekend Spending**")
        day_spend = expenses_df.groupby("Day_Type")["Amount"].sum().reset_index()
        fig_day = px.bar(
            day_spend, x="Day_Type", y="Amount", text_auto=True,
            color_discrete_sequence=["#2E86AB"]
        )
        fig_day.update_yaxes(rangemode="tozero")
        fig_day.update_layout(height=240, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_day, width="stretch")

# 4. Row 2: Cash-Flow Sankey Diagram
st.subheader("Cash-Flow Diagram (Income → Expenses & Savings)")
if income_total > 0 or expense_total > 0:
    labels = ["Total Income", "Total Expenses", "Net Savings"] + list(cat_spend.index)
    source = [0, 0] + [1] * len(cat_spend)
    target = [1, 2] + list(range(3, 3 + len(cat_spend)))
    values = [expense_total, max(net_savings, 0)] + list(cat_spend.values)

    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(pad=15, thickness=20, label=labels),
        link=dict(source=source, target=target, value=values)
    )])
    fig_sankey.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=20))
    st.plotly_chart(fig_sankey, width="stretch")

# 5. Row 3: Monthly Spending Trend (All Months)
st.subheader("Monthly Spending Trend (All Months)")
monthly_exp = df[df["Type"] == "Expense"].groupby("Month")["Amount"].sum().reset_index()
fig_bar = px.bar(monthly_exp, x="Month", y="Amount", text_auto=True, color_discrete_sequence=["#2E86AB"])
fig_bar.update_yaxes(rangemode="tozero")
st.plotly_chart(fig_bar, width="stretch")

# 6. Raw Data Table & Download Button
with st.expander("View Filtered Transactions & Export"):
    st.dataframe(expenses_df.sort_values("Date", ascending=False), width="stretch")
    csv_bytes = expenses_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered CSV",
        data=csv_bytes,
        file_name=f"spending_{selected_month}.csv",
        mime="text/csv"
    )
