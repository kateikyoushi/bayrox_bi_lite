"""
BayRox Business Intelligence Dashboard
Comprehensive Analytics & Machine Learning Platform
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="BayRox BI Dashboard",
    page_icon="assets/BayRox_VER_Logo_Circle.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database connection
@st.cache_resource
def get_connection():
    return sqlite3.connect('bayrox_bi.db', check_same_thread=False)

conn = get_connection()

# Data loading functions
@st.cache_data(ttl=600)
def load_table(table_name):
    return pd.read_sql_query(f"SELECT * FROM {table_name}", conn)

@st.cache_data(ttl=600)
def load_bookings_with_dims():
    query = """
    SELECT 
        fb.*,
        dc.CustomerName, dc.AgeGroup, dc.CustomerType, dc.ReferralSource,
        dr.RideName, dr.RideCategory, dr.StandardPrice,
        dd.FullDate, dd.DayName, dd.Month, dd.MonthName, dd.Year, dd.Season, dd.IsWeekend,
        dt.Hour, dt.TimeOfDay, dt.IsPeakHour,
        ds.StaffName, ds.Role,
        dpm.PaymentType,
        de.EquipmentName, de.CurrentStatus
    FROM FactBooking fb
    LEFT JOIN DimCustomer dc ON fb.CustomerID = dc.CustomerID
    LEFT JOIN DimRideType dr ON fb.RideTypeID = dr.RideTypeID
    LEFT JOIN DimDate dd ON fb.DateID = dd.DateID
    LEFT JOIN DimTime dt ON fb.TimeID = dt.TimeID
    LEFT JOIN DimStaff ds ON fb.StaffID = ds.StaffID
    LEFT JOIN DimPaymentMethod dpm ON fb.PaymentMethodID = dpm.PaymentMethodID
    LEFT JOIN DimEquipment de ON fb.EquipmentID = de.EquipmentID
    """
    return pd.read_sql_query(query, conn)

@st.cache_data(ttl=600)
def load_revenue_with_dims():
    query = """
    SELECT 
        fr.*,
        dd.FullDate, dd.Month, dd.MonthName, dd.Year, dd.Season, dd.IsWeekend,
        dpm.PaymentType
    FROM FactRevenue fr
    LEFT JOIN DimDate dd ON fr.DateID = dd.DateID
    LEFT JOIN DimPaymentMethod dpm ON fr.PaymentMethodID = dpm.PaymentMethodID
    """
    return pd.read_sql_query(query, conn)

@st.cache_data(ttl=600)
def load_equipment_usage():
    query = """
    SELECT 
        feu.*,
        de.EquipmentName, de.CurrentStatus,
        dr.RideName, dr.RideCategory,
        dd.FullDate, dd.Month, dd.Year
    FROM FactEquipmentUsage feu
    LEFT JOIN DimEquipment de ON feu.EquipmentID = de.EquipmentID
    LEFT JOIN DimRideType dr ON de.RideTypeID = dr.RideTypeID
    LEFT JOIN DimDate dd ON feu.DateID = dd.DateID
    """
    return pd.read_sql_query(query, conn)

@st.cache_data(ttl=600)
def load_feedback():
    query = """
    SELECT 
        fcf.*,
        dc.CustomerName, dc.AgeGroup,
        dr.RideName,
        dd.FullDate, dd.Month, dd.Year
    FROM FactCustomerFeedback fcf
    LEFT JOIN DimCustomer dc ON fcf.CustomerID = dc.CustomerID
    LEFT JOIN DimRideType dr ON fcf.RideTypeID = dr.RideTypeID
    LEFT JOIN DimDate dd ON fcf.DateID = dd.DateID
    """
    return pd.read_sql_query(query, conn)

@st.cache_data(ttl=600)
def load_expenses():
    query = """
    SELECT 
        fe.*,
        dd.FullDate, dd.Month, dd.MonthName, dd.Year
    FROM FactExpense fe
    LEFT JOIN DimDate dd ON fe.DateID = dd.DateID
    """
    return pd.read_sql_query(query, conn)

@st.cache_data(ttl=600)
def load_inquiries():
    query = """
    SELECT 
        fi.*,
        dd.FullDate, dd.Month, dd.Year,
        dr.RideName,
        ds.StaffName
    FROM FactInquiry fi
    LEFT JOIN DimDate dd ON fi.DateID = dd.DateID
    LEFT JOIN DimRideType dr ON fi.RideTypeID = dr.RideTypeID
    LEFT JOIN DimStaff ds ON fi.StaffID = ds.StaffID
    """
    return pd.read_sql_query(query, conn)

# Sidebar navigation
st.sidebar.image("assets/BayRox - Horizontal.png")
st.sidebar.title("🌊 BayRox BI Dashboard")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Executive Summary",
        "💰 Financial Operations",
        "⚙️ Operational Performance",
        "👥 Customer Analytics",
        "💳 Accounting & Revenue"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("**BayRox Water Sports & Kiddie Rides**\n\nPeople's Park Baybay, Roxas City")

# Load data
bookings_df = load_bookings_with_dims()
revenue_df = load_revenue_with_dims()
equipment_df = load_equipment_usage()
feedback_df = load_feedback()
expenses_df = load_expenses()
inquiries_df = load_inquiries()

# Convert date columns
bookings_df['FullDate'] = pd.to_datetime(bookings_df['FullDate'])
revenue_df['FullDate'] = pd.to_datetime(revenue_df['FullDate'])
equipment_df['FullDate'] = pd.to_datetime(equipment_df['FullDate'])
expenses_df['FullDate'] = pd.to_datetime(expenses_df['FullDate'])

# ===== PAGE 1: EXECUTIVE SUMMARY =====
if page == "📊 Executive Summary":
    st.title("📊 Executive Summary Dashboard")
    st.markdown("### Key Performance Indicators - Balanced Scorecard")
    
    # Date filter
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", bookings_df['FullDate'].min())
    with col2:
        end_date = st.date_input("End Date", bookings_df['FullDate'].max())
    
    # Filter data
    mask = (bookings_df['FullDate'] >= pd.to_datetime(start_date)) & (bookings_df['FullDate'] <= pd.to_datetime(end_date))
    filtered_bookings = bookings_df[mask]
    
    mask_rev = (revenue_df['FullDate'] >= pd.to_datetime(start_date)) & (revenue_df['FullDate'] <= pd.to_datetime(end_date))
    filtered_revenue = revenue_df[mask_rev]
    
    mask_exp = (expenses_df['FullDate'] >= pd.to_datetime(start_date)) & (expenses_df['FullDate'] <= pd.to_datetime(end_date))
    filtered_expenses = expenses_df[mask_exp]
    
    # Financial Perspective KPIs
    st.markdown("### 💰 Financial Perspective")
    col1, col2, col3, col4 = st.columns(4)
    
    total_revenue = filtered_revenue['NetRevenue'].sum()
    total_expenses = filtered_expenses['Amount'].sum()
    profit_margin = ((total_revenue - total_expenses) / total_revenue * 100) if total_revenue > 0 else 0
    avg_revenue_per_booking = filtered_bookings['NetAmount'].mean()
    
    col1.metric("Total Revenue", f"₱{total_revenue:,.0f}")
    col2.metric("Total Expenses", f"₱{total_expenses:,.0f}")
    col3.metric("Profit Margin", f"{profit_margin:.1f}%")
    col4.metric("Avg Revenue/Booking", f"₱{avg_revenue_per_booking:,.0f}")
    
    # Customer Perspective KPIs
    st.markdown("### 👥 Customer Perspective")
    col1, col2, col3, col4 = st.columns(4)
    
    avg_csat = feedback_df['SatisfactionScore'].mean()
    nps_promoters = (feedback_df['NPSScore'] >= 9).sum()
    nps_detractors = (feedback_df['NPSScore'] <= 6).sum()
    nps = ((nps_promoters - nps_detractors) / len(feedback_df) * 100) if len(feedback_df) > 0 else 0
    
    conversion_rate = (inquiries_df['InquiryStatus'] == 'Converted').sum() / len(inquiries_df) * 100 if len(inquiries_df) > 0 else 0
    unique_customers = filtered_bookings['CustomerID'].nunique()
    
    col1.metric("Avg CSAT Score", f"{avg_csat:.2f}/5", delta="Target: 4.0+")
    col2.metric("Net Promoter Score", f"{nps:.1f}", delta="Target: 50+")
    col3.metric("Conversion Rate", f"{conversion_rate:.1f}%", delta="Target: 2.8-5%")
    col4.metric("Unique Customers", f"{unique_customers:,}")
    
    # Operational KPIs
    st.markdown("### ⚙️ Internal Process Perspective")
    col1, col2, col3, col4 = st.columns(4)
    
    avg_utilization = equipment_df['UtilizationRate'].mean() * 100
    avg_wait_time = filtered_bookings['ActualWaitTime'].mean()
    total_bookings = len(filtered_bookings)
    staff_productivity = total_bookings / filtered_bookings['StaffID'].nunique() if filtered_bookings['StaffID'].nunique() > 0 else 0
    
    col1.metric("Equipment Utilization", f"{avg_utilization:.1f}%")
    col2.metric("Avg Wait Time", f"{avg_wait_time:.0f} min")
    col3.metric("Total Bookings", f"{total_bookings:,}")
    col4.metric("Bookings per Staff", f"{staff_productivity:.0f}")
    
    # Revenue Trend
    st.markdown("### 📈 Revenue Trend Analysis")
    daily_revenue = filtered_revenue.groupby('FullDate')['NetRevenue'].sum().reset_index()
    fig = px.line(daily_revenue, x='FullDate', y='NetRevenue', 
                  title='Daily Revenue Trend',
                  labels={'NetRevenue': 'Revenue (₱)', 'FullDate': 'Date'})
    fig.add_hline(y=60000, line_dash="dash", line_color="green", annotation_text="Avg Target: ₱60k")
    st.plotly_chart(fig, width='stretch')
    
    # Revenue by Ride Category
    col1, col2 = st.columns(2)
    with col1:
        ride_revenue = filtered_bookings.groupby('RideCategory')['NetAmount'].sum().reset_index()
        fig = px.pie(ride_revenue, values='NetAmount', names='RideCategory', 
                     title='Revenue by Ride Category')
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        payment_revenue = filtered_bookings.groupby('PaymentType')['NetAmount'].sum().reset_index()
        fig = px.bar(payment_revenue, x='PaymentType', y='NetAmount',
                     title='Revenue by Payment Method',
                     labels={'NetAmount': 'Revenue (₱)'})
        st.plotly_chart(fig, width='stretch')

# ===== PAGE 2: FINANCIAL OPERATIONS =====
elif page == "💰 Financial Operations":
    st.title("💰 Financial Operations Dashboard")
    
    # Date filter
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", bookings_df['FullDate'].min())
    with col2:
        end_date = st.date_input("End Date", bookings_df['FullDate'].max())
    
    mask = (bookings_df['FullDate'] >= pd.to_datetime(start_date)) & (bookings_df['FullDate'] <= pd.to_datetime(end_date))
    filtered_bookings = bookings_df[mask]
    
    mask_rev = (revenue_df['FullDate'] >= pd.to_datetime(start_date)) & (revenue_df['FullDate'] <= pd.to_datetime(end_date))
    filtered_revenue = revenue_df[mask_rev]
    
    mask_exp = (expenses_df['FullDate'] >= pd.to_datetime(start_date)) & (expenses_df['FullDate'] <= pd.to_datetime(end_date))
    filtered_expenses = expenses_df[mask_exp]
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    total_sales = filtered_bookings['TotalAmount'].sum()
    total_discounts = filtered_bookings['DiscountAmount'].sum()
    net_revenue = filtered_bookings['NetAmount'].sum()
    total_expenses = filtered_expenses['Amount'].sum()
    
    col1.metric("Total Sales", f"₱{total_sales:,.0f}")
    col2.metric("Total Discounts", f"₱{total_discounts:,.0f}")
    col3.metric("Net Revenue", f"₱{net_revenue:,.0f}")
    col4.metric("Total Expenses", f"₱{total_expenses:,.0f}")
    
    # Revenue by Ride Type
    st.markdown("### Revenue by Ride Type")
    ride_revenue = filtered_bookings.groupby('RideName').agg({
        'NetAmount': 'sum',
        'BookingID': 'count'
    }).reset_index()
    ride_revenue.columns = ['RideName', 'Revenue', 'Bookings']
    ride_revenue['Revenue_per_Booking'] = ride_revenue['Revenue'] / ride_revenue['Bookings']
    ride_revenue = ride_revenue.sort_values('Revenue', ascending=False)
    
    fig = px.bar(ride_revenue, x='RideName', y='Revenue',
                 title='Revenue by Ride Type',
                 labels={'Revenue': 'Revenue (₱)', 'RideName': 'Ride'})
    st.plotly_chart(fig, width='stretch')
    
    st.dataframe(ride_revenue.style.format({'Revenue': '₱{:,.0f}', 'Revenue_per_Booking': '₱{:,.0f}'}),
                 width='stretch')
    
    # MoM and YoY Analysis
    st.markdown("### Month-over-Month & Year-over-Year Analysis")
    monthly_revenue = filtered_bookings.groupby(['Year', 'Month'])['NetAmount'].sum().reset_index()
    monthly_revenue['YearMonth'] = monthly_revenue['Year'].astype(str) + '-' + monthly_revenue['Month'].astype(str).str.zfill(2)
    monthly_revenue = monthly_revenue.sort_values(['Year', 'Month'])
    monthly_revenue['MoM_Growth'] = monthly_revenue['NetAmount'].pct_change() * 100
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=monthly_revenue['YearMonth'], y=monthly_revenue['NetAmount'],
                         name='Revenue'))
    fig.add_trace(go.Scatter(x=monthly_revenue['YearMonth'], y=monthly_revenue['MoM_Growth'],
                            name='MoM Growth %', yaxis='y2'))
    fig.update_layout(
        title='Monthly Revenue & Growth Rate',
        yaxis=dict(title='Revenue (₱)'),
        yaxis2=dict(title='Growth %', overlaying='y', side='right')
    )
    st.plotly_chart(fig, width='stretch')
    
    # Expense Breakdown
    st.markdown("### Expense Breakdown")
    col1, col2 = st.columns(2)
    
    with col1:
        expense_type = filtered_expenses.groupby('ExpenseType')['Amount'].sum().reset_index()
        fig = px.pie(expense_type, values='Amount', names='ExpenseType',
                     title='Expenses by Type')
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        expense_cat = filtered_expenses.groupby('ExpenseCategory')['Amount'].sum().reset_index()
        fig = px.pie(expense_cat, values='Amount', names='ExpenseCategory',
                     title='Expenses by Category (Fixed/Variable)')
        st.plotly_chart(fig, width='stretch')
    
    # Profit Margin by Ride Category
    st.markdown("### Profit Margin by Ride Category")
    ride_profit = filtered_bookings.groupby('RideCategory')['NetAmount'].sum().reset_index()
    ride_profit.columns = ['RideCategory', 'Revenue']
    
    # Estimate expenses per category (simplified)
    category_expenses = filtered_expenses.groupby('ExpenseType')['Amount'].sum().to_dict()
    
    fig = px.bar(ride_profit, x='RideCategory', y='Revenue',
                 title='Revenue by Ride Category',
                 labels={'Revenue': 'Revenue (₱)'})
    st.plotly_chart(fig, width='stretch')

# ===== PAGE 3: OPERATIONAL PERFORMANCE =====
elif page == "⚙️ Operational Performance":
    st.title("⚙️ Operational Performance Dashboard")
    
    # Equipment Utilization
    st.markdown("### Equipment Utilization Rates")
    equip_util = equipment_df.groupby('EquipmentName').agg({
        'UtilizationRate': 'mean',
        'OperatingHours': 'sum',
        'IdleHours': 'sum',
        'FuelConsumed': 'sum'
    }).reset_index()
    equip_util['UtilizationRate'] = equip_util['UtilizationRate'] * 100
    equip_util = equip_util.sort_values('UtilizationRate', ascending=False)
    
    fig = px.bar(equip_util, x='EquipmentName', y='UtilizationRate',
                 title='Average Utilization Rate by Equipment',
                 labels={'UtilizationRate': 'Utilization (%)', 'EquipmentName': 'Equipment'},
                 color='UtilizationRate',
                 color_continuous_scale='RdYlGn')
    fig.add_hline(y=70, line_dash="dash", annotation_text="Target: 70%")
    st.plotly_chart(fig, width='stretch')
    
    st.dataframe(equip_util.style.format({
        'UtilizationRate': '{:.1f}%',
        'OperatingHours': '{:.1f}',
        'IdleHours': '{:.1f}',
        'FuelConsumed': '{:.1f} L'
    }), width='stretch')
    
    # Peak Hours Analysis
    st.markdown("### Peak Hours Analysis")
    hourly_bookings = bookings_df.groupby('Hour')['BookingID'].count().reset_index()
    hourly_bookings.columns = ['Hour', 'Bookings']
    
    fig = px.bar(hourly_bookings, x='Hour', y='Bookings',
                 title='Bookings by Hour of Day',
                 labels={'Bookings': 'Number of Bookings', 'Hour': 'Hour (24h)'})
    st.plotly_chart(fig, width='stretch')
    
    # Queue Management
    st.markdown("### Queue & Wait Time Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        avg_wait = bookings_df.groupby('RideName')['ActualWaitTime'].mean().reset_index()
        fig = px.bar(avg_wait, x='RideName', y='ActualWaitTime',
                     title='Average Wait Time by Ride',
                     labels={'ActualWaitTime': 'Wait Time (min)'})
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        wait_accuracy = bookings_df.copy()
        wait_accuracy['WaitTimeDiff'] = wait_accuracy['ActualWaitTime'] - wait_accuracy['EstimatedWaitTime']
        avg_diff = wait_accuracy.groupby('RideName')['WaitTimeDiff'].mean().reset_index()
        fig = px.bar(avg_diff, x='RideName', y='WaitTimeDiff',
                     title='Wait Time Accuracy (Actual - Estimated)',
                     labels={'WaitTimeDiff': 'Difference (min)'})
        st.plotly_chart(fig, width='stretch')
    
    # Weather Impact
    st.markdown("### Weather Impact on Bookings")
    weather_df = load_table('DimWeather')
    weather_df['DateID'] = weather_df['DateID'].astype(int)
    bookings_weather = bookings_df.merge(weather_df, on='DateID', how='left')
    weather_impact = bookings_weather.groupby('WeatherCondition')['BookingID'].count().reset_index()
    weather_impact.columns = ['WeatherCondition', 'Bookings']
    
    fig = px.bar(weather_impact, x='WeatherCondition', y='Bookings',
                 title='Bookings by Weather Condition',
                 color='WeatherCondition')
    st.plotly_chart(fig, width='stretch')
    
    # Staff Allocation
    st.markdown("### Staff Performance & Productivity")
    staff_perf = bookings_df.groupby('StaffName').agg({
        'BookingID': 'count',
        'NetAmount': 'sum'
    }).reset_index()
    staff_perf.columns = ['StaffName', 'BookingsProcessed', 'RevenueGenerated']
    staff_perf = staff_perf.sort_values('BookingsProcessed', ascending=False)
    
    fig = px.bar(staff_perf, x='StaffName', y='BookingsProcessed',
                 title='Bookings Processed by Staff',
                 labels={'BookingsProcessed': 'Bookings'})
    st.plotly_chart(fig, width='stretch')

# ===== PAGE 4: CUSTOMER ANALYTICS =====
elif page == "👥 Customer Analytics":
    st.title("👥 Customer Analytics Dashboard")
    
    # Customer Demographics
    st.markdown("### Customer Demographics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        age_dist = bookings_df.groupby('AgeGroup')['BookingID'].count().reset_index()
        fig = px.pie(age_dist, values='BookingID', names='AgeGroup',
                     title='Customers by Age Group')
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        type_dist = bookings_df.groupby('CustomerType')['BookingID'].count().reset_index()
        fig = px.pie(type_dist, values='BookingID', names='CustomerType',
                     title='Customers by Type')
        st.plotly_chart(fig, width='stretch')
    
    with col3:
        referral_dist = bookings_df.groupby('ReferralSource')['BookingID'].count().reset_index()
        fig = px.pie(referral_dist, values='BookingID', names='ReferralSource',
                     title='Customers by Referral Source')
        st.plotly_chart(fig, width='stretch')
    
    # Booking Patterns
    st.markdown("### Booking Patterns")
    col1, col2 = st.columns(2)
    
    with col1:
        weekend_bookings = bookings_df.groupby('IsWeekend')['BookingID'].count().reset_index()
        weekend_bookings['IsWeekend'] = weekend_bookings['IsWeekend'].map({'Y': 'Weekend', 'N': 'Weekday'})
        fig = px.bar(weekend_bookings, x='IsWeekend', y='BookingID',
                     title='Bookings: Weekday vs Weekend',
                     labels={'BookingID': 'Bookings'})
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        season_bookings = bookings_df.groupby('Season')['BookingID'].count().reset_index()
        fig = px.bar(season_bookings, x='Season', y='BookingID',
                     title='Bookings by Season',
                     labels={'BookingID': 'Bookings'})
        st.plotly_chart(fig, width='stretch')
    
    # Customer Lifetime Value
    st.markdown("### Top Customers by Lifetime Value")
    customer_ltv = bookings_df.groupby(['CustomerID', 'CustomerName']).agg({
        'NetAmount': 'sum',
        'BookingID': 'count'
    }).reset_index()
    customer_ltv.columns = ['CustomerID', 'CustomerName', 'TotalSpend', 'TotalBookings']
    customer_ltv = customer_ltv.sort_values('TotalSpend', ascending=False).head(20)
    
    fig = px.bar(customer_ltv, x='CustomerName', y='TotalSpend',
                 title='Top 20 Customers by Total Spend',
                 labels={'TotalSpend': 'Total Spend (₱)'})
    st.plotly_chart(fig, width='stretch')
    
    # Customer Satisfaction
    st.markdown("### Customer Satisfaction Metrics")
    col1, col2 = st.columns(2)
    
    with col1:
        sat_dist = feedback_df.groupby('SatisfactionScore')['FeedbackID'].count().reset_index()
        fig = px.bar(sat_dist, x='SatisfactionScore', y='FeedbackID',
                     title='Distribution of Satisfaction Scores',
                     labels={'FeedbackID': 'Count', 'SatisfactionScore': 'Score (1-5)'})
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        nps_dist = feedback_df.groupby('NPSScore')['FeedbackID'].count().reset_index()
        fig = px.bar(nps_dist, x='NPSScore', y='FeedbackID',
                     title='Distribution of NPS Scores',
                     labels={'FeedbackID': 'Count', 'NPSScore': 'Score (0-10)'})
        st.plotly_chart(fig, width='stretch')
    
    # Complaint Analysis
    st.markdown("### Complaint Resolution")
    complaint_analysis = feedback_df[feedback_df['ComplaintType'] != 'None'].groupby('ComplaintType')['FeedbackID'].count().reset_index()
    if not complaint_analysis.empty:
        fig = px.bar(complaint_analysis, x='ComplaintType', y='FeedbackID',
                     title='Complaints by Type',
                     labels={'FeedbackID': 'Count'})
        st.plotly_chart(fig, width='stretch')

# ===== PAGE 5: ACCOUNTING & REVENUE =====
elif page == "💳 Accounting & Revenue":
    st.title("💳 Accounting & Revenue Management Dashboard")
    
    # Cash Flow Management
    st.markdown("### Cash Flow Analysis")
    cash_flow = revenue_df.groupby('FullDate').agg({
        'OpeningCashBalance': 'first',
        'ClosingCashBalance': 'last',
        'BankDeposit': 'sum',
        'CashOnHand': 'last',
        'VarianceAmount': 'sum'
    }).reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=cash_flow['FullDate'], y=cash_flow['OpeningCashBalance'],
                            name='Opening Balance', mode='lines'))
    fig.add_trace(go.Scatter(x=cash_flow['FullDate'], y=cash_flow['ClosingCashBalance'],
                            name='Closing Balance', mode='lines'))
    fig.update_layout(title='Daily Cash Flow', yaxis_title='Amount (₱)')
    st.plotly_chart(fig, width='stretch')
    
    # Payment Method Reconciliation
    st.markdown("### Payment Method Reconciliation")
    payment_summary = revenue_df.groupby('PaymentType').agg({
        'NetRevenue': 'sum',
        'NumberOfTransactions': 'sum'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(payment_summary, values='NetRevenue', names='PaymentType',
                     title='Revenue by Payment Method')
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        fig = px.bar(payment_summary, x='PaymentType', y='NumberOfTransactions',
                     title='Transactions by Payment Method')
        st.plotly_chart(fig, width='stretch')
    
    # Accounts Receivable
    st.markdown("### Accounts Receivable Tracking")
    ar_data = bookings_df[bookings_df['PaymentStatus'] == 'Pending'].copy()
    ar_data['DaysOverdue'] = (pd.Timestamp.now() - pd.to_datetime(ar_data['DueDate'])).dt.days
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total AR", f"₱{ar_data['OutstandingAmount'].sum():,.0f}")
    col2.metric("Pending Bookings", len(ar_data))
    col3.metric("Avg Days Overdue", f"{ar_data['DaysOverdue'].mean():.0f}")
    
    if not ar_data.empty:
        st.dataframe(ar_data[['BookingID', 'CustomerName', 'NetAmount', 'OutstandingAmount', 
                               'DueDate', 'DaysOverdue']].head(20),
                     width='stretch')
    
    # Revenue vs Target
    st.markdown("### Revenue vs Target Analysis")
    revenue_target = revenue_df.groupby('FullDate').agg({
        'NetRevenue': 'sum',
        'RevenueTarget': 'first',
        'VarianceFromTarget': 'sum'
    }).reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=revenue_target['FullDate'], y=revenue_target['NetRevenue'],
                            name='Actual Revenue', mode='lines'))
    fig.add_trace(go.Scatter(x=revenue_target['FullDate'], y=revenue_target['RevenueTarget'],
                            name='Target Revenue', mode='lines', line=dict(dash='dash')))
    fig.update_layout(title='Revenue: Actual vs Target', yaxis_title='Revenue (₱)')
    st.plotly_chart(fig, width='stretch')
    
    # Cost per Ride Analysis
    st.markdown("### Cost per Ride Analysis")
    ride_costs = bookings_df.groupby('RideName').agg({
        'NetAmount': ['sum', 'count', 'mean']
    }).reset_index()
    ride_costs.columns = ['RideName', 'TotalRevenue', 'Bookings', 'AvgRevenue']
    
    # Estimate costs (simplified)
    ride_costs['EstimatedCost'] = ride_costs['TotalRevenue'] * 0.35  # Assume 35% cost
    ride_costs['Profit'] = ride_costs['TotalRevenue'] - ride_costs['EstimatedCost']
    ride_costs['ProfitMargin'] = (ride_costs['Profit'] / ride_costs['TotalRevenue']) * 100
    
    st.dataframe(ride_costs.style.format({
        'TotalRevenue': '₱{:,.0f}',
        'AvgRevenue': '₱{:,.0f}',
        'EstimatedCost': '₱{:,.0f}',
        'Profit': '₱{:,.0f}',
        'ProfitMargin': '{:.1f}%'
    }), width='stretch')

# ===== PAGE 6: ML - DEMAND FORECASTING =====
# Footer
st.markdown("---")
st.caption("BayRox BI Dashboard | Powered by Streamlit | Data: bayrox_bi.db")
