import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
import os

# --- Configuration Section ---

# 1. Database Connection Details
# NOTE: Replace the placeholders with your actual details from etl_loader.py
# Using os.environ.get is a more secure way to handle secrets,
# but for simplicity, you can hardcode them temporarily.
DB_USER = 'postgres'
DB_HOST = 'localhost'
DB_PORT = '5432'
DB_NAME = 'MYDB'
DB_PASSWORD = 'Pradip@107' # REPLACE WITH YOUR ACTUAL PASSWORD

# Table name from your ETL script
DB_TABLE_NAME = 'demo_records'

# Create the SQLAlchemy Connection String
# Using quote_plus to handle special characters in the password
from urllib.parse import quote_plus
ENCODED_PASSWORD = quote_plus(DB_PASSWORD)
POSTGRES_URL = f"postgresql://{DB_USER}:{ENCODED_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# --- Data Loading Function (Caching for Performance) ---

@st.cache_data
def load_data():
    """Connects to PostgreSQL and fetches all data from the compliance table."""
    try:
        engine = create_engine(POSTGRES_URL)
        df = pd.read_sql_table(DB_TABLE_NAME, engine)

        # Convert date columns to datetime objects for proper sorting and calculations
        for col in ['Obs_Shared_on', 'Timeline', 'Status_Shared_Date']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Clean up column names by stripping leading/trailing whitespace
        df.columns = df.columns.str.strip()
        
        return df
    except Exception as e:
        st.error(f"❌ Error connecting to the database or loading data: {e}")
        st.stop()
        return pd.DataFrame() # Return empty DataFrame on failure

df = load_data()

# Check if data was loaded successfully
if df.empty:
    st.title("Audit Compliance Tracker - Dashboard Initialization Error")
    st.stop()


# --- Streamlit Dashboard Layout ---

# 1. Page Configuration (Sets the UCO Bank Logo in the top-left)
# NOTE: You will need a publicly accessible URL for the logo or save it locally.
# For simplicity, we are using a placeholder or assuming a local file named 'uco_bank_logo.png'
# If you save the logo as 'uco_bank_logo.png' in the same directory, use:
# st.image('uco_bank_logo.png', width=50) # Use this if you have the file locally

st.set_page_config(
    page_title="UCO Bank - Audit Compliance Tracker",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Sidebar for Filters (Drill-Down Feature)
st.sidebar.title("Drill Down Filters")

# Option 1: Filter by Department
departments = ['All'] + list(df['Department'].unique())
selected_department = st.sidebar.selectbox("Select Department:", departments)

# Option 2: Filter by Compliance Status
statuses = ['All'] + list(df['Compliance_Status'].unique())
selected_status = st.sidebar.multiselect("Filter by Status:", statuses, default=['Not Complied'])

# Apply filters
df_filtered = df.copy()

if selected_department != 'All':
    df_filtered = df_filtered[df_filtered['Department'] == selected_department]

if selected_status:
    # Handle the case where 'All' is selected, or where no selections are made
    if 'All' not in selected_status and selected_status:
        df_filtered = df_filtered[df_filtered['Compliance_Status'].isin(selected_status)]
    elif not selected_status:
        # If the user deselects everything, show nothing or all.
        # Showing all is usually better for clarity.
        df_filtered = df_filtered # Show all if all filters are empty

# --- Main Dashboard Content ---

st.title("UCO Bank - Audit Compliance Tracker")

# 3. Key Metrics (KPIs)
col1, col2, col3, col4 = st.columns(4)

total_vulnerabilities = len(df_filtered)
total_complied = len(df_filtered[df_filtered['Compliance_Status'] == 'Complied'])
total_not_complied = total_vulnerabilities - total_complied

col1.metric("Total Findings", total_vulnerabilities)
col2.metric("Complied", total_complied)
col3.metric("Not Complied", total_not_complied, delta=-total_not_complied) # Negative delta for attention
col4.metric("Open Critical Risks", len(df_filtered[(df_filtered['Compliance_Status'] == 'Not Complied') & (df_filtered['RISK'] == 'Critical')]))

st.markdown("---")

# 4. Charts Section

chart_col1, chart_col2 = st.columns(2)

# Chart 1: Compliance Status Breakdown
with chart_col1:
    st.subheader("Compliance Status Breakdown")
    status_counts = df_filtered['Compliance_Status'].value_counts().reset_index()
    status_counts.columns = ['Compliance_Status', 'Count']
    fig_status = px.pie(
        status_counts,
        values='Count',
        names='Compliance_Status',
        title='Compliance Status',
        color='Compliance_Status',
        color_discrete_map={'Complied':'green', 'Not Complied':'red'}
    )
    st.plotly_chart(fig_status, use_container_width=True)

# Chart 2: Findings by RISK Level
with chart_col2:
    st.subheader("Findings by Risk Level (Filtered Status)")
    risk_counts = df_filtered.groupby(['RISK', 'Compliance_Status']).size().reset_index(name='Count')
    risk_counts['Sort_Order'] = risk_counts['RISK'].apply(lambda x: 0 if x == 'Critical' else (1 if x == 'Medium' else 2))
    risk_counts = risk_counts.sort_values('Sort_Order', ascending=True).drop('Sort_Order', axis=1)
    
    fig_risk = px.bar(
        risk_counts,
        x='RISK',
        y='Count',
        color='Compliance_Status',
        title='Findings by Risk and Status',
        color_discrete_map={'Complied':'green', 'Not Complied':'red'},
        text='Count'
    )
    st.plotly_chart(fig_risk, use_container_width=True)

st.markdown("---")

# 5. Detail Table (Drill-Down Result)
st.subheader("Detailed Vulnerability List (Filtered)")
# Select and display relevant columns for the table
display_cols = ['Vulnerability_Id', 'Vulnerability_Name', 'Department', 'RISK', 'Compliance_Status', 'Timeline', 'Remaing_Days', 'Compliace_Remarks']

st.dataframe(df_filtered[display_cols], use_container_width=True)