import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Nassau Candy Logistics", layout="wide")
st.title("📦 Factory-to-Customer Shipping Dashboard")
st.markdown("Analyzing route efficiency, geographic bottlenecks, and shipping performance.")

# --- DATA LOADING & CLEANING CACHE ---
@st.cache_data
def load_data():
    # Load data
    df = pd.read_csv('Nassau Candy Distributor.csv')
    
    # Clean Dates
    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, format='mixed')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], dayfirst=True, format='mixed')
    df['Shipping Lead Time'] = (df['Ship Date'] - df['Order Date']).dt.days
    
    # Standardize Geography
    df['State/Province'] = df['State/Province'].str.upper()
    df['Region'] = df['Region'].str.title()
    
    # Map Factories
    product_to_factory_map = {
        'Wonka Bar - Triple Dazzle Caramel': "Lot's O' Nuts",
        'Wonka Bar - Nutty Crunch Surprise': "Sugar Shack",
        'Wonka Bar -Scrumdiddlyumptious': "Secret Factory",
        'Wonka Bar - Milk Chocolate': "The Other Factory"
    }
    df['Factory'] = df['Product Name'].map(product_to_factory_map)
    df['Route_to_State'] = df['Factory'] + " -> " + df['State/Province']
    
    return df

df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filter Data")
selected_region = st.sidebar.multiselect("Select Region", df['Region'].unique(), default=df['Region'].unique())
selected_ship_mode = st.sidebar.multiselect("Select Ship Mode", df['Ship Mode'].unique(), default=df['Ship Mode'].unique())

# Apply filters to dataset
filtered_df = df[df['Region'].isin(selected_region) & df['Ship Mode'].isin(selected_ship_mode)]

# --- KPI CALCULATIONS ---
route_kpis = filtered_df.groupby('Route_to_State').agg(
    Average_Lead_Time=('Shipping Lead Time', 'mean'),
    Route_Volume=('Order ID', 'count')
).reset_index()

# --- DASHBOARD LAYOUT ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏆 Top 10 Most Efficient Routes")
    fastest = route_kpis.sort_values(by='Average_Lead_Time').head(10)
    st.dataframe(fastest, use_container_width=True)

with col2:
    st.subheader("🚨 Top 10 Geographic Bottlenecks")
    avg_vol = route_kpis['Route_Volume'].mean()
    bottlenecks = route_kpis[route_kpis['Route_Volume'] > avg_vol].sort_values(by='Average_Lead_Time', ascending=False).head(10)
    st.dataframe(bottlenecks, use_container_width=True)

st.divider()

# --- VISUALIZATIONS ---
st.subheader("Ship Mode Performance Comparison")
# Calculate average lead time by ship mode for the bar chart
ship_kpis = filtered_df.groupby('Ship Mode')['Shipping Lead Time'].mean().reset_index()
fig_ship = px.bar(ship_kpis, x='Ship Mode', y='Shipping Lead Time', color='Ship Mode', title="Average Lead Time by Ship Mode")
st.plotly_chart(fig_ship, use_container_width=True)