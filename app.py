import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ---------- PAGE SETUP & THEME ----------
st.set_page_config(
    page_title="Environmental Pollution Monitoring System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Power BI-style UI
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@400;500;600;700&display=swap');

html, body, [class*="css"], [class*="st-"] {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif !important;
}

[data-testid="stAppViewContainer"], .stApp {
    background: linear-gradient(135deg, #f8f9fa 0%, #eef0f8 100%) !important;
    background-attachment: fixed !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.custom-header {
    background-color: #ffffff;
    padding: 15px 25px;
    border-bottom: 2px solid #6f42c1;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-radius: 4px;
    margin-bottom: 20px;
}
.header-title-text {
    font-size: 22px;
    font-weight: 600;
    color: #212529;
}

[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #dee2e6 !important;
}

h1, h2, h3, h4, h5, h6, p, label {
    color: #212529 !important;
}

/* Premium Card Borders */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border-radius: 8px !important;
    border: 1px solid #e9ecef !important;
    box-shadow: 0 4px 6px rgba(0,0,0,0.04) !important;
    padding: 15px !important;
}

.kpi-title {
    font-size: 13px;
    font-weight: 600;
    color: #6c757d;
    text-transform: uppercase;
    margin-bottom: 5px;
}
.kpi-value {
    font-size: 28px;
    font-weight: 700;
    color: #6f42c1; 
    margin-bottom: 0px;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

div.row-widget.stRadio > div[role="radiogroup"] > label {
    padding: 6px 12px;
    margin-bottom: 2px;
    border-radius: 4px;
    transition: 0.3s;
    font-weight: 500;
    color: #495057 !important;
}
div.row-widget.stRadio > div[role="radiogroup"] > label:hover {
    background-color: #f8f9fa !important;
}

/* Compact Sidebar & Fixed Flow Lock */
[data-testid="stSidebarUserContent"] {
    padding-top: 1rem !important;
    padding-bottom: 1rem !important;
    overflow-y: hidden !important; /* Forces fixed behavior */
}
[data-testid="stSidebarUserContent"]:hover {
    overflow-y: auto !important; /* Keep accessible just in case strictly needed on tiny screens */
}
[data-testid="stSidebarUserContent"]::-webkit-scrollbar {
    width: 0px !important;
    display: none !important;
}
[data-testid="stSidebar"] {
    -ms-overflow-style: none; /* IE and Edge */
    scrollbar-width: none; /* Firefox */
}

/* Enhanced Button Styling */
.stButton > button, .stDownloadButton > button {
    background: linear-gradient(135deg, #6f42c1 0%, #d63384 100%) !important;
    color: #ffffff !important;
    border: none !important;
    padding: 10px 24px !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important;
}

.stButton > button *, .stDownloadButton > button * {
    color: #ffffff !important;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    background: linear-gradient(135deg, #59359a 0%, #ac296a 100%) !important;
    box-shadow: 0 6px 12px rgba(0,0,0,0.15) !important;
    transform: translateY(-1px) !important;
}

.stButton > button:active, .stDownloadButton > button:active {
    transform: translateY(1px) !important;
}

.stButton > button:disabled, .stDownloadButton > button:disabled {
    background: #e9ecef !important;
    color: #495057 !important;
    opacity: 1 !important;
    border: 1px solid #dee2e6 !important;
    box-shadow: none !important;
    transform: none !important;
}

.stButton > button:disabled *, .stDownloadButton > button:disabled * {
    color: #495057 !important;
}
</style>
""", unsafe_allow_html=True)

# Shared color palette
COLOR_PRIMARY = "#6f42c1"  # Purple
COLOR_SECONDARY = "#d63384" # Pink
COLOR_TERTIARY = "#0d6efd"  # Blue

# ---------- HEADER ----------
st.markdown("""
<div class="custom-header">
    <div class="header-title-text">Environmental Pollution Monitoring System</div>
</div>
""", unsafe_allow_html=True)

# ---------- GLOBAL FUNCTIONS ----------
def render_plotly_theme(fig):
    fig.update_layout(
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Segoe UI", color="black", size=14),
        margin=dict(t=40, b=30, l=10, r=10),
        title_font=dict(size=18, color="black", family="Segoe UI")
    )
    fig.update_xaxes(
        showgrid=True, 
        gridcolor="#e9ecef", 
        gridwidth=1,
        linecolor="black", 
        linewidth=1.5,
        title_font=dict(color="black", size=14, family="Segoe UI"),
        tickfont=dict(color="black", size=12, family="Segoe UI")
    )
    fig.update_yaxes(
        showgrid=True, 
        gridcolor="#e9ecef", 
        gridwidth=1,
        linecolor="black", 
        linewidth=1.5,
        title_font=dict(color="black", size=14, family="Segoe UI"),
        tickfont=dict(color="black", size=12, family="Segoe UI")
    )
    return fig

@st.cache_data
def load_data(file):
    if file.name.endswith('.csv'):
        return pd.read_csv(file)
    else:
        return pd.read_excel(file)

def get_column(df, search_terms):
    return next((c for c in df.columns if str(c).lower() in search_terms), None)

def get_column_fuzzy(df, search_terms):
    for c in df.columns:
        c_lower = str(c).lower()
        if any(term in c_lower for term in search_terms):
            return c
    return None

# ---------- SIDEBAR: UPLOAD ----------
st.sidebar.markdown("<h3 style='font-size: 16px; font-weight: 600; color: #6f42c1;'>Data Source Configuration</h3>", unsafe_allow_html=True)
uploaded_file = st.sidebar.file_uploader("Upload External Dataset (CSV/Excel)", type=["csv", "xlsx", "xls"])

st.sidebar.markdown("<hr style='margin: 15px 0; border-top: 1px solid #dee2e6;'>", unsafe_allow_html=True)

# Block dashboard rendering until file is uploaded
if uploaded_file is None:
    st.info("System Ready: Please upload a dataset in the sidebar to initialize the analytics dashboard engine.")
else:
    # Safely extract full dataset
    try:
        raw_df = load_data(uploaded_file)
        df = raw_df.copy()

        # ---------- COLUMN NORMALIZATION ----------
        col_map = {c: c.strip() for c in df.columns}
        df.rename(columns=col_map, inplace=True)

        date_col = get_column_fuzzy(df, ['date', 'time', 'period'])
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        
        aqi_col = get_column_fuzzy(df, ['aqi', 'air quality'])
        wqi_col = get_column_fuzzy(df, ['wqi', 'water quality'])
        pm25_col = get_column_fuzzy(df, ['pm2.5', 'pm25'])
        turb_col = get_column_fuzzy(df, ['turbidity'])
        
        aqi_cat_col = get_column_fuzzy(df, ['aqi_cat', 'aqi cat', 'air category'])
        wqi_cat_col = get_column_fuzzy(df, ['wqi_cat', 'wqi cat', 'water category'])

        # Auto-generation for categories if AQI exists but no category classification exists
        if aqi_col and not aqi_cat_col:
            bins = [-np.inf, 50, 100, 150, 200, 300, np.inf]
            labels = ["Good", "Moderate", "Unhealthy (SG)", "Unhealthy", "Very Unhealthy", "Hazardous"]
            df['AQI_Category'] = pd.cut(pd.to_numeric(df[aqi_col], errors='coerce').fillna(0), bins=bins, labels=labels)
            aqi_cat_col = 'AQI_Category'

        if wqi_col and not wqi_cat_col:
             bins = [-np.inf, 25, 50, 75, np.inf]
             labels = ["Excellent", "Good", "Poor", "Very Poor"]
             df['WQI_Category'] = pd.cut(pd.to_numeric(df[wqi_col], errors='coerce').fillna(0), bins=bins, labels=labels)
             wqi_cat_col = 'WQI_Category'

        # Lat / Lon variables completely removed as part of geographic cleanup

        loc_col = get_column_fuzzy(df, ['location', 'city', 'region', 'area', 'site', 'station'])
        if not loc_col:
            df['Location_Name'] = "Unknown Zone"
            loc_col = 'Location_Name'

        
        # ---------- SIDEBAR: NAVIGATION ----------
        st.sidebar.markdown("<h3 style='font-size: 16px; font-weight: 600; color: #6f42c1;'>Report Navigation</h3>", unsafe_allow_html=True)
        menu_items = [
            "Dashboard", 
            "AQI Analysis", 
            "Water Quality", 
            "Trends", 
            "Reports"
        ]
        selected_view = st.sidebar.radio("Pages", menu_items, label_visibility="collapsed")


        # ---------- SIDEBAR: FILTERS ----------
        st.sidebar.markdown("<hr style='margin: 15px 0; border-top: 1px solid #dee2e6;'>", unsafe_allow_html=True)
        st.sidebar.markdown("<h3 style='font-size: 14px; font-weight: 600; color: #495057; text-transform: uppercase;'>Global Filters</h3>", unsafe_allow_html=True)

        if aqi_col and pd.to_numeric(df[aqi_col], errors='coerce').notna().any():
            numeric_aqi = pd.to_numeric(df[aqi_col], errors='coerce')
            min_aqi_val = float(numeric_aqi.min())
            max_aqi_val = float(numeric_aqi.max())
            if min_aqi_val < max_aqi_val:
                aqi_range = st.sidebar.slider("AQI Range Selection", min_value=min_aqi_val, max_value=max_aqi_val, value=(min_aqi_val, max_aqi_val))
                df = df[(numeric_aqi >= aqi_range[0]) & (numeric_aqi <= aqi_range[1])]

        if aqi_cat_col:
            categories = df[aqi_cat_col].dropna().unique().tolist()
            if categories:
                selected_aqi_cats = st.sidebar.multiselect("AQI Category Selection", categories, default=categories)
                df = df[df[aqi_cat_col].isin(selected_aqi_cats)]

        if wqi_cat_col:
            wqi_categories = df[wqi_cat_col].dropna().unique().tolist()
            if wqi_categories:
                selected_wqi_cats = st.sidebar.multiselect("WQI Category Selection", wqi_categories, default=wqi_categories)
                df = df[df[wqi_cat_col].isin(selected_wqi_cats)]

        if date_col and df[date_col].notna().any():
            min_d, max_d = df[date_col].min(), df[date_col].max()
            if min_d != max_d:
                date_range = st.sidebar.date_input("Analysis Date Scope", [min_d, max_d])
                if len(date_range) == 2:
                    df = df[(df[date_col] >= pd.to_datetime(date_range[0])) & (df[date_col] <= pd.to_datetime(date_range[1]))]

        # Stop rendering specifically if filtering kills all output
        if df.empty:
            st.warning("Current filter parameters excluded all data records. Please re-adjust global filters.")

        else:
            # ---------- ROUTING ENGINE ----------

            if selected_view == "Dashboard":
                st.markdown("<h3 style='font-size: 20px; font-weight: 600; margin-bottom: 20px; color: #212529;'>Executive Dashboard Summary</h3>", unsafe_allow_html=True)
                
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    with st.container(border=True):
                        avg_aqi = pd.to_numeric(df[aqi_col], errors='coerce').mean() if aqi_col else 0
                        st.markdown(f'<div class="kpi-title">Average AQI</div><div class="kpi-value">{avg_aqi:.1f}</div>', unsafe_allow_html=True)
                
                with c2:
                    with st.container(border=True):
                        min_aqi = pd.to_numeric(df[aqi_col], errors='coerce').min() if aqi_col else 0
                        st.markdown(f'<div class="kpi-title">Minimum AQI</div><div class="kpi-value" style="color: {COLOR_TERTIARY};">{min_aqi:.1f}</div>', unsafe_allow_html=True)
                
                with c3:
                    with st.container(border=True):
                        max_aqi = pd.to_numeric(df[aqi_col], errors='coerce').max() if aqi_col else 0
                        st.markdown(f'<div class="kpi-title">Maximum AQI</div><div class="kpi-value" style="color: {COLOR_SECONDARY};">{max_aqi:.1f}</div>', unsafe_allow_html=True)
                
                with c4:
                    with st.container(border=True):
                        st.markdown(f'<div class="kpi-title">Total Records</div><div class="kpi-value" style="color: #212529;">{len(df):,}</div>', unsafe_allow_html=True)

                cc1, cc2 = st.columns(2)
                with cc1:
                    with st.container(border=True):
                        if aqi_cat_col:
                            cat_count = df[aqi_cat_col].value_counts().reset_index()
                            cat_count.columns = ['Category', 'Count']
                            fig = px.bar(cat_count, x='Category', y='Count', title="AQI Category Distribution", 
                                         labels={'Category': 'AQI Category', 'Count': 'Number of Records'}, 
                                         color_discrete_sequence=[COLOR_PRIMARY])
                            fig.update_layout(xaxis_title="AQI Category", yaxis_title="Number of Records")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                        else:
                            st.warning("Required attributes for AQI Distribution missing.")
                with cc2:
                    with st.container(border=True):
                        if wqi_cat_col:
                            wcat_count = df[wqi_cat_col].value_counts().reset_index()
                            wcat_count.columns = ['Category', 'Count']
                            fig = px.bar(wcat_count, x='Category', y='Count', title="WQI Category Distribution",
                                         labels={'Category': 'WQI Category', 'Count': 'Number of Records'}, 
                                         color_discrete_sequence=[COLOR_TERTIARY])
                            fig.update_layout(xaxis_title="WQI Category", yaxis_title="Number of Records")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                        else:
                            st.warning("Required attributes for WQI Distribution missing.")

            elif selected_view == "AQI Analysis":
                st.markdown("<h3 style='font-size: 20px; font-weight: 600; margin-bottom: 20px;'>Air Quality In-depth Analytics</h3>", unsafe_allow_html=True)
                
                with st.container(border=True):
                    if date_col and aqi_col:
                        trend_df = df.groupby(pd.Grouper(key=date_col, freq='D'))[aqi_col].mean().reset_index()
                        fig = px.line(trend_df, x=date_col, y=aqi_col, title="AQI Trend Over Time",
                                      labels={date_col: 'Date', aqi_col: 'AQI Value'},
                                      color_discrete_sequence=[COLOR_PRIMARY])
                        fig.update_traces(line_shape='spline')
                        fig.update_layout(xaxis_title="Date", yaxis_title="AQI Value")
                        st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                    else:
                        st.warning("Date / AQI dependencies missing for Time Analysis.")

                c1, c2 = st.columns(2)
                with c1:
                    with st.container(border=True):
                        if pm25_col and aqi_col:
                            fig = px.scatter(df, x=pm25_col, y=aqi_col, title="PM2.5 vs AQI Relationship",
                                             labels={pm25_col: 'PM2.5 Concentration (µg/m³)', aqi_col: 'Air Quality Index (AQI)'},
                                             opacity=0.7, color_discrete_sequence=[COLOR_SECONDARY])
                            fig.update_layout(xaxis_title="PM2.5 Concentration (µg/m³)", yaxis_title="Air Quality Index (AQI)")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                        else:
                            st.warning("System requires PM2.5 & AQI attributes for correlation engine.")
                with c2:
                    with st.container(border=True):
                        if aqi_col:
                            fig = px.histogram(df, x=aqi_col, title="AQI Distribution", nbins=30,
                                               labels={aqi_col: 'Air Quality Index (AQI)', 'count': 'Number of Records'},
                                               color_discrete_sequence=[COLOR_TERTIARY])
                            fig.update_layout(xaxis_title="Air Quality Index (AQI)", yaxis_title="Number of Records")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)

                with st.container(border=True):
                    if loc_col and aqi_col:
                        top_loc_df = df.groupby(loc_col)[aqi_col].mean().reset_index()
                        top_loc_df = top_loc_df.sort_values(by=aqi_col, ascending=False).head(5)
                        fig = px.bar(top_loc_df, x=loc_col, y=aqi_col, title="Top 5 Polluted Locations",
                                     labels={loc_col: 'Location Name', aqi_col: 'Air Quality Index (AQI)'},
                                     color=aqi_col, color_continuous_scale="Reds")
                        fig.update_layout(xaxis_title="Location Name", yaxis_title="Air Quality Index (AQI)")
                        st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                    else:
                        st.warning("System requires Location & AQI attributes to generate the Top 5 Polluted Locations.")


            elif selected_view == "Water Quality":
                st.markdown("<h3 style='font-size: 20px; font-weight: 600; margin-bottom: 20px;'>Water Quality Parameters</h3>", unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                with c1:
                    with st.container(border=True):
                        if wqi_cat_col:
                            wcat_count = df[wqi_cat_col].value_counts().reset_index()
                            wcat_count.columns = ['Category', 'Count']
                            fig = px.bar(wcat_count, x='Category', y='Count', title="WQI Evaluation Status",
                                         labels={'Category': 'WQI Category', 'Count': 'Number of Records'},
                                         color_discrete_sequence=[COLOR_TERTIARY])
                            fig.update_layout(xaxis_title="WQI Category", yaxis_title="Number of Records")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                        else:
                            st.warning("Missing categorical parameters for Water Quality tracking.")

                with c2:
                    with st.container(border=True):
                        if turb_col and wqi_col:
                            fig = px.scatter(df, x=turb_col, y=wqi_col, title="Turbidity vs WQI Relationship",
                                             labels={turb_col: 'Turbidity (NTU)', wqi_col: 'Water Quality Index'},
                                             opacity=0.7, color_discrete_sequence=[COLOR_PRIMARY])
                            fig.update_layout(xaxis_title="Turbidity (NTU)", yaxis_title="Water Quality Index")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                        else:
                            st.warning("System requires Turbidity and WQI fields for this metric.")

            

            elif selected_view == "Trends":
                st.markdown("<h3 style='font-size: 20px; font-weight: 600; margin-bottom: 20px;'>Macro Systems Temporal Analysis</h3>", unsafe_allow_html=True)
                
                if date_col:
                    with st.container(border=True):
                        if aqi_col:
                            trend_df = df.groupby(pd.Grouper(key=date_col, freq='W'))[aqi_col].mean().reset_index()
                            fig = px.line(trend_df, x=date_col, y=aqi_col, title="AQI Aggregated Smoothing Timeline",
                                          labels={date_col: 'Date', aqi_col: 'AQI Value'},
                                          color_discrete_sequence=[COLOR_PRIMARY])
                            fig.update_traces(line_shape='spline')
                            fig.update_layout(xaxis_title="Date", yaxis_title="AQI Value")
                            st.plotly_chart(render_plotly_theme(fig), use_container_width=True)
                    
                    with st.container(border=True):
                        if wqi_col:
                            trend_wqi = df.groupby(pd.Grouper(key=date_col, freq='W'))[wqi_col].mean().reset_index()
                            fig2 = px.line(trend_wqi, x=date_col, y=wqi_col, title="WQI Aggregated Smoothing Timeline",
                                           labels={date_col: 'Date', wqi_col: 'WQI Value'},
                                           color_discrete_sequence=[COLOR_TERTIARY])
                            fig2.update_traces(line_shape='spline')
                            fig2.update_layout(xaxis_title="Date", yaxis_title="WQI Value")
                            st.plotly_chart(render_plotly_theme(fig2), use_container_width=True)
                else:
                    st.warning("Time-Series modules strictly require compatible 'Date' configurations.")


            elif selected_view == "Reports":
                st.markdown("<h3 style='font-size: 20px; font-weight: 600; margin-bottom: 20px;'>Diagnostic Report Generation</h3>", unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                with c1:
                    with st.container(border=True):
                        st.markdown("<h4 style='font-size: 16px; margin-bottom: 15px;'>Summary Matrix Outputs</h4>", unsafe_allow_html=True)
                        if aqi_col and loc_col:
                            max_row = df.loc[pd.to_numeric(df[aqi_col], errors='coerce').idxmax()]
                            min_row = df.loc[pd.to_numeric(df[aqi_col], errors='coerce').idxmin()]
                            sys_avg = pd.to_numeric(df[aqi_col], errors='coerce').mean()
                            
                            st.markdown(f"**Highest Recorded Impact Zone:** {max_row[loc_col]} (AQI: {max_row[aqi_col]:.1f})")
                            st.markdown(f"**Safest Monitored Zone:** {min_row[loc_col]} (AQI: {min_row[aqi_col]:.1f})")
                            st.markdown(f"**Current System Average AQI Rate:** {sys_avg:.1f}")
                        else:
                            st.info("System lacks requisite columns to generate structural summarizations.")
                            
                with c2:
                    with st.container(border=True):
                        st.markdown("<h4 style='font-size: 16px; margin-bottom: 15px;'>Export Data Protocols</h4>", unsafe_allow_html=True)
                        st.write("Extract the current securely-filtered dataframe logic strictly to a comma-separated artifact file locally.")
                        csv_data = df.to_csv(index=False)
                        st.download_button("Initialize Report Download (.csv)", data=csv_data, file_name="Pollution_Metrics_Report.csv", mime="text/csv")
                
                with st.container(border=True):
                    st.markdown("<h4 style='font-size: 16px; margin-bottom: 15px;'>Raw Dataset Contextual View</h4>", unsafe_allow_html=True)
                    st.dataframe(df.head(200), use_container_width=True)

    except Exception as e:
        st.error(f"A generalized structural error bypassed safeguards: {e}")
