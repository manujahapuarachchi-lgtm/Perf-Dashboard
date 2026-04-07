import streamlit as st
import pandas as pd
import plotly.express as px

# ===================== PAGE CONFIG =====================
st.set_page_config(
    page_title="PickMe Passenger • Performance Analytics",
    page_icon= "https://upload.wikimedia.org/wikipedia/commons/0/0c/PickMe_SriLanka_Logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===================== MODERN + TACTICAL CSS =====================
st.markdown("""
<style>
    .main, .stApp { 
        background-color: #0a0b12; 
        background-image: 
            linear-gradient(rgba(59, 130, 246, 0.025) 1px, transparent 1px),
            linear-gradient(90deg, rgba(59, 130, 246, 0.025) 1px, transparent 1px);
        background-size: 60px 60px;
    }
    
    .header {
        font-size: 2.85rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -1.2px;
        margin-bottom: 4px;
        text-shadow: 0 0 12px rgba(59, 130, 246, 0.4);
    }
    
    .subheader {
        color: #94a3b8;
        font-size: 1.18rem;
        font-weight: 500;
        letter-spacing: 3px;
        margin-bottom: 16px;
    }
    
    .tactical-banner {
        background: linear-gradient(90deg, #0f172a, #1e2937);
        border: 1px solid rgba(239, 68, 68, 0.25);
        border-radius: 6px;
        padding: 12px 24px;
        color: rgba(239, 68, 68, 0.65);
        font-weight: 600;
        letter-spacing: 2.5px;
        text-align: center;
        box-shadow: 0 0 10px rgba(239, 68, 68, 0.10);
        margin-bottom: 24px;
    }
    
    .sci-fi-card {
        background-color: #161822;
        border: 1px solid #475569;
        border-radius: 8px;
        padding: 24px 26px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
        transition: all 0.3s ease;
    }
    
    .sci-fi-card:hover {
        border-color: #3b82f6;
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.25);
        transform: translateY(-2px);
    }
    
    .metric-label {
        color: #cbd5e1;
        font-size: 0.88rem;
        font-weight: 500;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }
    
    .metric-value {
        color: #f8fafc;
        font-size: 2.35rem;
        font-weight: 600;
        line-height: 1;
    }

    .stSidebar {
        background-color: #0a0b12 !important;
        border-right: 1px solid #1e2937;
    }
    
    .sidebar-header {
        background: linear-gradient(180deg, #0f172a, #1e2937);
        border: 1px solid #475569;
        border-radius: 8px;
        padding: 20px 18px;
        margin-bottom: 24px;
        text-align: center;
    }
    
    .sidebar-header h3 {
        color: #3b82f6;
        margin: 0 0 12px 0;
        font-size: 1.15rem;
        letter-spacing: 2px;
        text-align: center;
    }
    
    .filter-label {
        color: #94a3b8;
        font-size: 0.82rem;
        font-weight: 600;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    
    .pickme-logo {
        width: 52px;
        height: 52px;
        border-radius: 10px;
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.4);
        margin-right: 15px;
        vertical-align: middle;
    }
    
    .header-container {
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 8px;
    }
    
    .stDataFrame, .stPlotlyChart {
        border-radius: 8px;
        border: 1px solid #475569;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# ===================== HEADER WITH PICKME LOGO =====================
st.markdown("""
<div class="header-container">
    <img src="https://upload.wikimedia.org/wikipedia/commons/0/0c/PickMe_SriLanka_Logo.png" 
         class="pickme-logo" alt="PickMe Logo">
    <h1 class="header" style="margin: 0;">PICKME PASSENGER • TACTICAL PERFORMANCE CORE</h1>
</div>
""", unsafe_allow_html=True)

st.markdown('<p class="subheader">REGRESSION ANALYSIS • VERSION INTELLIGENCE </p>', unsafe_allow_html=True)
st.markdown('<div class="tactical-banner">🔴 LIVE SYSTEM • OPERATIONAL READINESS : HIGH • ACTIVE</div>', unsafe_allow_html=True)
st.markdown("---")

# ===================== FIXED DATA LOADING =====================
@st.cache_data
def load_data():
    file_name = 'passenger_performance_automation_results.xlsx'
    df = pd.read_excel(file_name, engine='openpyxl')
    df.columns = [col.strip() for col in df.columns]
    
    if 'App Version' in df.columns:
        df['App Version'] = df['App Version'].astype(str).str.strip()
        df = df[df['App Version'].notna() & (df['App Version'].str.lower() != 'nan')]
    
    return df

try:
    df = load_data()

    # ===================== TACTICAL FILTERS =====================
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h3>TACTICAL COMMAND FILTERS</h3>
            <div style="height:2px; background:linear-gradient(90deg, transparent, #3b82f6, transparent); 
                        margin: 12px auto 18px auto; width: 85%;">
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<p class="filter-label">APP VERSIONS</p>', unsafe_allow_html=True)
        
        # ===================== FIXED: BIGGER NUMBER = LATEST =====================
        def version_key(v):
            # Extracts only numbers from each part so higher numbers are always latest
            parts = []
            for p in str(v).split('.'):
                num = ''.join(c for c in p if c.isdigit())
                parts.append(int(num) if num else 0)
            return tuple(parts)
        
        all_versions = sorted(
            [v for v in df['App Version'].unique() if str(v).strip() and str(v).lower() != 'nan'],
            key=version_key,
            reverse=True
        )
        
        selected_versions = st.multiselect(
            "App Versions",
            options=all_versions,
            default=all_versions[:3] if all_versions else [],
            label_visibility="collapsed"
        )

        st.markdown("---")

        st.markdown('<p class="filter-label">MISSION SCENARIOS</p>', unsafe_allow_html=True)
        all_scenarios = sorted(df['Title'].unique())
        selected_scenarios = st.multiselect(
            "Scenarios",
            options=all_scenarios,
            default=all_scenarios,
            label_visibility="collapsed"
        )

        st.markdown("---")

        st.markdown('<p class="filter-label">PRIMARY OBSERVABLE METRIC</p>', unsafe_allow_html=True)
        
        metric_options = {
            "CPU Avg (%)": "CPU Avg (%)",
            "CPU Max (%)": "CPU Max (%)",
            "Memory Avg (KB)": "Memory Avg (KB)",
            "Memory Max (KB)": "Memory Max (KB)",
            "UI Jank Avg (%)": "UI Jank Avg (%)",
            "UI Jank Max (%)": "UI Jank Max (%)",
            "Temp Avg (°C)": "Temp Avg (°C)",
            "Temp Max (°C)": "Temp Max (°C)",
            "Net RX Avg (KB/s)": "Net RX Avg (KB/s)",
            "Net TX Avg (KB/s)": "Net TX Avg (KB/s)"
        }

        selected_metric_label = st.selectbox(
            "Primary Metric",
            options=list(metric_options.keys()),
            label_visibility="collapsed"
        )
        metric_col = metric_options[selected_metric_label]

        st.markdown("---")
        st.markdown(f"""
        <div style="background:#161822; border:1px solid #475569; border-radius:8px; padding:16px; text-align:center;">
            <div style="display:flex; align-items:center; justify-content:center; gap:10px; margin-bottom:8px;">
                <div style="width:12px; height:12px; background:#10b981; border-radius:50%;"></div>
                <span style="color:#94a3b8; font-size:0.85rem; font-weight:600; letter-spacing:1px;">SYSTEM STATUS: NOMINAL</span>
            </div>
            <div style="color:#cbd5e1; font-size:0.82rem;">
                • {len(selected_versions)} Versions • {len(selected_scenarios)} Scenarios<br>
                • {selected_metric_label}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ===================== FILTER DATA =====================
    filtered_df = df[
        (df['App Version'].isin(selected_versions)) &
        (df['Title'].isin(selected_scenarios))
    ]

    chart_data = filtered_df.groupby(['App Version', 'Title'])[metric_col].mean().reset_index()

    # ===================== KPI CARDS =====================
    st.markdown("### ✧ KEY PERFORMANCE INDICATORS")
    cols = st.columns(4)

    if not filtered_df.empty and len(selected_versions) >= 2:
        
        sorted_versions = sorted(selected_versions, key=version_key, reverse=True)
        
        latest_version = sorted_versions[0]
        prev_version = sorted_versions[1]

        latest_data = chart_data[chart_data['App Version'] == latest_version][metric_col].mean()
        prev_data = chart_data[chart_data['App Version'] == prev_version][metric_col].mean()
        delta = ((latest_data - prev_data) / prev_data * 100) if prev_data != 0 else 0

        with cols[0]:
            st.markdown(f"""
            <div class="sci-fi-card">
                <div class="metric-label">CURRENT BUILD</div>
                <div class="metric-value" style="color:#3b82f6">{latest_version}</div>
                <br><br>
            </div>
            """, unsafe_allow_html=True)

        with cols[1]:
            # ===================== CORRECTED DELTA LOGIC =====================
            # Matches your working Passenger screenshot:
            # Positive delta (worse) → red ▲
            # Negative delta (better) → green ▼
            delta_color = "#ef4444" if delta > 0 else "#10b981"
            arrow = "▲" if delta > 0 else "▼"
            st.markdown(f"""
            <div class="sci-fi-card">
                <div class="metric-label">DELTA VS PREVIOUS BUILD</div>
                <div class="metric-value" style="color:{delta_color}">{arrow} {abs(delta):.1f}%</div>
                <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 4px;">
                    ({latest_version} → {prev_version})
                </div>
                <br>
            </div>
            """, unsafe_allow_html=True)

        with cols[2]:
            is_lower_better = any(x in selected_metric_label for x in ["CPU", "Memory", "Jank", "Temp"])
            col_min = chart_data[metric_col].min()
            col_max = chart_data[metric_col].max()
            normalized = (latest_data - col_min) / (col_max - col_min + 0.001)
            stars = 5 - int(normalized * 4) if is_lower_better else int((1 - normalized) * 4) + 1
            stars = max(1, min(5, stars))
            st.markdown(f"""
            <div class="sci-fi-card">
                <div class="metric-label">PERFORMANCE INDEX</div>
                <div class="metric-value">{"★" * stars} <span style="font-size:1rem;">/ &nbsp 5</span></div>
                <br><br>
            </div>
            """, unsafe_allow_html=True)

        with cols[3]:
            st.markdown(f"""
            <div class="sci-fi-card">
                <div class="metric-label">TEST EXECUTIONS</div>
                <div class="metric-value">{len(filtered_df)}</div>
                <br><br>
            </div>
            """, unsafe_allow_html=True)

    # ===================== BAR CHART =====================
    st.markdown("### ✧ METRIC COMPARISON ACROSS SCENARIOS")

    if not chart_data.empty:
        google_style_palette = ['#2563eb', '#0ea5e9', '#14b8a6', '#6366f1', '#8b5cf6']

        fig = px.bar(
            chart_data,
            x="Title",
            y=metric_col,
            color="App Version",
            barmode="group",
            title=f"{selected_metric_label} — Cross-Version Analysis",
            height=580,
            template="plotly_dark",
            color_discrete_sequence=google_style_palette[:len(selected_versions)]
        )

        fig.update_traces(
            texttemplate='%{y:.1f}',
            textposition='outside',
            marker_line_color='rgba(255,255,255,0.2)',
            marker_line_width=1,
            opacity=0.65
        )

        fig.update_layout(
            plot_bgcolor='#11131f',
            paper_bgcolor='#0a0b12',
            font=dict(family="Inter, sans-serif", size=14, color="#e2e8f0"),
            title_font=dict(size=19, color="#f8fafc"),
            legend_title_text="Build Version",
            legend_font=dict(size=13.5),
            margin=dict(l=50, r=40, t=80, b=100)
        )

        st.plotly_chart(fig, use_container_width=True)

        # ===================== DETAILED TABLE - NO COLOR ON Δ % =====================
        st.markdown("### ✧ DETAILED REGRESSION TABLE")
        pivot = chart_data.pivot(index='Title', columns='App Version', values=metric_col)
        
        if len(pivot.columns) >= 2:
            cols_list = list(pivot.columns)
            latest = cols_list[-1]
            prev = cols_list[-2]
            pivot['Δ %'] = ((pivot[latest] - pivot[prev]) / pivot[prev] * 100).round(1)
            
            st.dataframe(
                pivot.style
                .format({"Δ %": "{:+.1f}%"})
                # No background gradient - completely neutral
                .set_properties(subset=['Δ %'], **{'opacity': '0.22', 'font-weight': '500'}),
                use_container_width=True,
                height=420
            )
        else:
            st.dataframe(chart_data, use_container_width=True)

        # ===================== MAX vs AVG ANALYSIS =====================
        st.markdown("---")
        st.markdown("### ✧ TACTICAL PEAK vs SUSTAINED ANALYSIS")

        metric_families = {
            "CPU":          ("CPU Avg (%)", "CPU Max (%)"),
            "Memory":       ("Memory Avg (KB)", "Memory Max (KB)"),
            "UI Jank":      ("UI Jank Avg (%)", "UI Jank Max (%)"),
            "Temperature":  ("Temp Avg (°C)", "Temp Max (°C)"),
            "Net RX":       ("Net RX Avg (KB/s)", "Net RX Max (KB/s)"),
            "Net TX":       ("Net TX Avg (KB/s)", "Net TX Max (KB/s)")
        }

        selected_family = st.selectbox(
            "Select Metric Family",
            options=list(metric_families.keys()),
            index=0
        )

        avg_col, max_col = metric_families[selected_family]

        compare_data = filtered_df.groupby(['App Version', 'Title'])[[avg_col, max_col]].mean().reset_index()

        if not compare_data.empty:
            compare_data['Difference'] = (compare_data[max_col] - compare_data[avg_col]).round(1)
            compare_data['Spike Ratio'] = (compare_data[max_col] / compare_data[avg_col]).round(2)
            compare_data['Spike %'] = ((compare_data[max_col] - compare_data[avg_col]) / compare_data[avg_col] * 100).round(1)

            display_df = compare_data[['App Version', 'Title', avg_col, max_col, 'Difference', 'Spike Ratio', 'Spike %']]

            st.dataframe(
                display_df.style.format({
                    avg_col: "{:.1f}",
                    max_col: "{:.1f}",
                    'Difference': "{:.1f}",
                    'Spike %': "{:+.1f}%"
                }),
                use_container_width=True,
                height=460
            )

            st.caption(f"**TACTICAL INSIGHT**: Higher Spike % indicates potential instability in {selected_family} under load.")

    else:
        st.warning("No data matches the selected tactical filters.")

except Exception as e:
    st.error(f"Data load error: {str(e)}")

st.caption("© PickMe • Tactical Performance Intelligence • Palantir-Inspired Gotham Protocol")