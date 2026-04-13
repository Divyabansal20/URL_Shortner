"""
streamlit_app.py - Analytics Dashboard
========================================
A beautiful Streamlit dashboard that displays URL analytics.

How to run:
    streamlit run streamlit_app.py

This dashboard communicates with the Flask backend via HTTP API calls.
It does NOT connect to the database directly — it uses our API endpoints.

Why this architecture?
- Frontend and backend are decoupled (can run on different servers)
- API can serve multiple frontends (web, mobile, etc.)
- Streamlit just visualizes data — Flask handles the logic
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --------------------------------------------------
# Configuration
# --------------------------------------------------
API_BASE_URL = "http://127.0.0.1:5000"

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------
st.set_page_config(
    page_title="🔗 Smart URL Shortener",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# Custom CSS for Premium Look
# --------------------------------------------------
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }

    /* Card styling */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 16px;
        backdrop-filter: blur(10px);
    }

    /* Header styling */
    h1, h2, h3 {
        color: #e0e0ff !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(15, 12, 41, 0.95);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Success/Error messages */
    .stAlert {
        border-radius: 10px;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }

    /* Input fields */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 8px;
        color: white;
    }

    /* Dataframe */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 8px 16px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Helper Functions
# --------------------------------------------------
def api_request(endpoint, method="GET", data=None):
    """Make an API request to the Flask backend."""
    url = f"{API_BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        elif method == "DELETE":
            response = requests.delete(url, timeout=10)
        else:
            return None

        return response.json(), response.status_code
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to the backend server. Make sure Flask is running on port 5000.")
        return None, 0
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None, 0


# --------------------------------------------------
# Sidebar - Navigation & URL Creation
# --------------------------------------------------
with st.sidebar:
    st.markdown("## 🔗 Smart URL Shortener")
    st.markdown("---")

    # Navigation
    page = st.radio(
        "Navigate",
        ["📊 Dashboard", "➕ Create Short URL", "🔍 URL Details"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    # Quick Stats in sidebar
    health_data, health_status = api_request("/api/health")
    if health_status == 200:
        st.success("🟢 Backend is running")
    else:
        st.error("🔴 Backend is offline")

    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #888; font-size: 12px;'>
            Built with Flask + Streamlit<br/>
            Smart URL Shortener v1.0
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# Page 1: Dashboard
# --------------------------------------------------
if page == "📊 Dashboard":
    st.markdown("# 📊 Analytics Dashboard")
    st.markdown("Real-time insights into your shortened URLs")
    st.markdown("---")

    # Fetch analytics data
    analytics_data, status = api_request("/api/analytics")

    if analytics_data and status == 200:
        # --- Top Metrics ---
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="📎 Total URLs",
                value=analytics_data.get("total_urls", 0),
            )
        with col2:
            st.metric(
                label="👆 Total Clicks",
                value=analytics_data.get("total_clicks", 0),
            )
        with col3:
            total_urls = analytics_data.get("total_urls", 0)
            total_clicks = analytics_data.get("total_clicks", 0)
            avg_clicks = round(total_clicks / total_urls, 1) if total_urls > 0 else 0
            st.metric(
                label="📈 Avg Clicks/URL",
                value=avg_clicks,
            )

        st.markdown("---")

        # --- Clicks Over Time Chart ---
        clicks_over_time = analytics_data.get("clicks_over_time", {})
        if clicks_over_time:
            st.markdown("### 📈 Clicks Over Time (Last 30 Days)")

            df_clicks = pd.DataFrame(
                list(clicks_over_time.items()),
                columns=["Date", "Clicks"],
            )
            df_clicks["Date"] = pd.to_datetime(df_clicks["Date"])
            df_clicks = df_clicks.sort_values("Date")

            # Pad with surrounding empty days so the chart never looks cramped
            min_date = df_clicks["Date"].min()
            max_date = df_clicks["Date"].max()
            all_days = pd.date_range(
                start=min_date - pd.Timedelta(days=2),
                end=max_date + pd.Timedelta(days=2),
                freq="D",
            )
            df_full = pd.DataFrame({"Date": all_days})
            df_full = df_full.merge(df_clicks, on="Date", how="left").fillna(0)
            df_full["Clicks"] = df_full["Clicks"].astype(int)
            # Readable date labels  (e.g., "Apr 13")
            df_full["Date Label"] = df_full["Date"].dt.strftime("%b %d")

            num_points = len(df_clicks)
            max_clicks = int(df_full["Clicks"].max())

            if num_points <= 7:
                # --- Bar chart for sparse data (much clearer) ---
                fig = px.bar(
                    df_full,
                    x="Date Label",
                    y="Clicks",
                    color="Clicks",
                    color_continuous_scale=["#3a3a7c", "#667eea", "#a78bfa"],
                    text="Clicks",
                )
                fig.update_traces(
                    textposition="outside",
                    textfont=dict(color="#e0e0ff", size=13, family="Inter"),
                    marker_line_width=0,
                    width=0.5,
                )
                fig.update_layout(coloraxis_showscale=False)
            else:
                # --- Area chart for dense data ---
                fig = px.area(
                    df_full,
                    x="Date Label",
                    y="Clicks",
                    color_discrete_sequence=["#667eea"],
                )
                fig.update_traces(
                    fill="tozeroy",
                    fillcolor="rgba(102, 126, 234, 0.15)",
                    line=dict(width=3, color="#667eea"),
                    mode="lines+markers",
                    marker=dict(size=6, color="#a78bfa"),
                )

            # --- Common layout for both chart types ---
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e0e0ff", family="Inter, sans-serif"),
                xaxis=dict(
                    title="",
                    gridcolor="rgba(255,255,255,0.06)",
                    tickfont=dict(size=12),
                ),
                yaxis=dict(
                    title="Clicks",
                    gridcolor="rgba(255,255,255,0.06)",
                    tickfont=dict(size=12),
                    dtick=max(1, max_clicks // 5) if max_clicks > 0 else 1,  # integer ticks
                    rangemode="tozero",
                ),
                margin=dict(l=40, r=20, t=20, b=40),
                hoverlabel=dict(
                    bgcolor="#302b63",
                    font_size=13,
                    font_color="#e0e0ff",
                    bordercolor="#667eea",
                ),
                height=370,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📭 No click data yet. Create some short URLs and start clicking!")

        st.markdown("---")

        # --- Top URLs & All URLs ---
        col_left, col_right = st.columns([1, 1])

        with col_left:
            st.markdown("### 🏆 Most Popular Links")
            top_urls = analytics_data.get("top_urls", [])
            if top_urls:
                df_top = pd.DataFrame(top_urls)
                df_top = df_top[["short_code", "long_url", "click_count"]].head(10)
                df_top.columns = ["Short Code", "Original URL", "Clicks"]
                # Truncate long URLs for display
                df_top["Original URL"] = df_top["Original URL"].apply(
                    lambda x: x[:60] + "..." if len(x) > 60 else x
                )

                fig_bar = px.bar(
                    df_top,
                    x="Short Code",
                    y="Clicks",
                    color="Clicks",
                    color_continuous_scale=["#667eea", "#764ba2"],
                )
                fig_bar.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#e0e0ff",
                    showlegend=False,
                    margin=dict(l=20, r=20, t=20, b=20),
                    xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                    yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No URLs created yet.")

        with col_right:
            st.markdown("### 📋 All Short URLs")
            all_urls = analytics_data.get("all_urls", [])
            if all_urls:
                df_all = pd.DataFrame(all_urls)
                display_cols = ["short_code", "long_url", "click_count", "created_at"]
                available_cols = [c for c in display_cols if c in df_all.columns]
                df_display = df_all[available_cols].copy()

                # Rename columns for display
                col_rename = {
                    "short_code": "Code",
                    "long_url": "Original URL",
                    "click_count": "Clicks",
                    "created_at": "Created",
                }
                df_display = df_display.rename(columns=col_rename)

                if "Original URL" in df_display.columns:
                    df_display["Original URL"] = df_display["Original URL"].apply(
                        lambda x: x[:50] + "..." if isinstance(x, str) and len(x) > 50 else x
                    )

                st.dataframe(df_display, use_container_width=True, hide_index=True)
            else:
                st.info("No URLs created yet.")

    else:
        if status != 0:
            st.warning("⚠️ No analytics data available yet.")


# --------------------------------------------------
# Page 2: Create Short URL
# --------------------------------------------------
elif page == "➕ Create Short URL":
    st.markdown("# ➕ Create a Short URL")
    st.markdown("Enter a long URL and get a short, shareable link")
    st.markdown("---")

    # Input form
    with st.form("shorten_form"):
        long_url = st.text_input(
            "🌐 Enter your long URL",
            placeholder="https://www.example.com/some/very/long/path",
        )

        col1, col2 = st.columns(2)
        with col1:
            custom_alias = st.text_input(
                "✏️ Custom alias (optional)",
                placeholder="my-custom-link",
            )
        with col2:
            expires_in = st.number_input(
                "⏰ Expires in hours (0 = never)",
                min_value=0,
                max_value=8760,  # 1 year
                value=0,
                step=1,
            )

        submitted = st.form_submit_button("🚀 Shorten URL", use_container_width=True)

    if submitted and long_url:
        # Build request data
        data = {"long_url": long_url}
        if custom_alias:
            data["custom_alias"] = custom_alias
        if expires_in > 0:
            data["expires_in_hours"] = expires_in

        # Call the API
        result, status = api_request("/shorten", method="POST", data=data)

        if status == 201 and result:
            st.success("✅ URL shortened successfully!")

            # Display result in a nice card
            st.markdown(f"""
            <div style="
                background: rgba(255,255,255,0.05);
                border: 1px solid rgba(102, 126, 234, 0.5);
                border-radius: 12px;
                padding: 24px;
                margin-top: 16px;
            ">
                <p style="color: #888; margin: 0 0 8px 0;">Your Short URL:</p>
                <h2 style="color: #667eea; margin: 0 0 16px 0;">
                    🔗 {result.get('short_url', 'N/A')}
                </h2>
                <p style="color: #aaa; margin: 0;">
                    <strong>Short Code:</strong> {result.get('short_code', 'N/A')} &nbsp;|&nbsp;
                    <strong>Original:</strong> {result.get('long_url', 'N/A')[:80]}
                </p>
                {f'<p style="color: #ff9800; margin: 8px 0 0 0;">⏰ Expires: {result.get("expires_at", "N/A")}</p>' if result.get('expires_at') else ''}
            </div>
            """, unsafe_allow_html=True)

        elif result:
            st.error(f"❌ {result.get('error', 'Unknown error')}")

    elif submitted:
        st.warning("⚠️ Please enter a URL")


# --------------------------------------------------
# Page 3: URL Details
# --------------------------------------------------
elif page == "🔍 URL Details":
    st.markdown("# 🔍 URL Analytics Details")
    st.markdown("View detailed analytics for a specific short URL")
    st.markdown("---")

    short_code = st.text_input(
        "Enter short code",
        placeholder="e.g., abc123",
    )

    if short_code:
        # Fetch analytics for this URL
        data, status = api_request(f"/api/analytics/{short_code}")

        if status == 200 and data:
            url_info = data.get("url", {})

            # URL Info Card
            st.markdown(f"""
            <div style="
                background: rgba(255,255,255,0.05);
                border: 1px solid rgba(102, 126, 234, 0.3);
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 20px;
            ">
                <h3 style="color: #667eea; margin: 0 0 12px 0;">🔗 {short_code}</h3>
                <p style="color: #ccc; margin: 4px 0;">
                    <strong>Original URL:</strong> {url_info.get('long_url', 'N/A')}
                </p>
                <p style="color: #ccc; margin: 4px 0;">
                    <strong>Created:</strong> {url_info.get('created_at', 'N/A')}
                </p>
                {f'<p style="color: #ff9800; margin: 4px 0;"><strong>Expires:</strong> {url_info.get("expires_at", "N/A")}</p>' if url_info.get("expires_at") else ''}
            </div>
            """, unsafe_allow_html=True)

            # Metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("👆 Total Clicks", data.get("total_clicks", 0))
            with col2:
                clicks_by_date = data.get("clicks_by_date", {})
                st.metric("📅 Days Active", len(clicks_by_date))

            st.markdown("---")

            # Tabs for different views
            tab1, tab2, tab3 = st.tabs(["📈 Clicks Over Time", "⏰ Hourly Pattern", "📝 Recent Clicks"])

            with tab1:
                clicks_by_date = data.get("clicks_by_date", {})
                if clicks_by_date:
                    df = pd.DataFrame(
                        list(clicks_by_date.items()),
                        columns=["Date", "Clicks"],
                    )
                    df["Date"] = pd.to_datetime(df["Date"])
                    df = df.sort_values("Date")

                    fig = px.line(
                        df, x="Date", y="Clicks",
                        markers=True,
                        color_discrete_sequence=["#667eea"],
                    )
                    fig.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#e0e0ff",
                        xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                        yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                        margin=dict(l=20, r=20, t=20, b=20),
                    )
                    fig.update_traces(line=dict(width=3), marker=dict(size=8))
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No click data yet for this URL.")

            with tab2:
                # Fetch hourly data
                hourly_data, hourly_status = api_request(f"/api/analytics/{short_code}/hourly")
                if hourly_status == 200 and hourly_data:
                    clicks_by_hour = hourly_data.get("clicks_by_hour", {})
                    df_hourly = pd.DataFrame(
                        [(int(h), c) for h, c in clicks_by_hour.items()],
                        columns=["Hour", "Clicks"],
                    )
                    df_hourly = df_hourly.sort_values("Hour")
                    df_hourly["Hour Label"] = df_hourly["Hour"].apply(
                        lambda h: f"{h:02d}:00"
                    )

                    fig_hourly = px.bar(
                        df_hourly, x="Hour Label", y="Clicks",
                        color="Clicks",
                        color_continuous_scale=["#667eea", "#764ba2"],
                    )
                    fig_hourly.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#e0e0ff",
                        showlegend=False,
                        margin=dict(l=20, r=20, t=20, b=20),
                        xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                        yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                    )
                    st.plotly_chart(fig_hourly, use_container_width=True)
                else:
                    st.info("No hourly data available.")

            with tab3:
                recent_clicks = data.get("recent_clicks", [])
                if recent_clicks:
                    df_recent = pd.DataFrame(recent_clicks)
                    display_cols = ["clicked_at", "ip_address", "user_agent"]
                    available = [c for c in display_cols if c in df_recent.columns]
                    df_display = df_recent[available].copy()
                    df_display.columns = ["Timestamp", "IP Address", "User Agent"][:len(available)]

                    if "User Agent" in df_display.columns:
                        df_display["User Agent"] = df_display["User Agent"].apply(
                            lambda x: x[:60] + "..." if isinstance(x, str) and len(x) > 60 else x
                        )

                    st.dataframe(df_display, use_container_width=True, hide_index=True)
                else:
                    st.info("No clicks recorded yet.")

            # Delete URL button
            st.markdown("---")
            st.markdown("### ⚠️ Danger Zone")
            if st.button("🗑️ Delete this URL", type="secondary"):
                result, del_status = api_request(f"/{short_code}", method="DELETE")
                if del_status == 200:
                    st.success("✅ URL deleted successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to delete URL")

        elif status == 404:
            st.warning(f"⚠️ No URL found with short code: `{short_code}`")
        elif status != 0:
            st.error("❌ Failed to fetch analytics data")
