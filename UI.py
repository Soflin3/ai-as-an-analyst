import streamlit as st
import pandas as pd
from preprocessing import clean_data
from analysis import automated_eda
from forecasting import revenue_forecast
from downfall_detection import downfall_risk_analysis
from llm_module import generate_business_report
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI Sales Intelligence",
    page_icon="📊",
    layout="wide"
)

# ======================================================
# 🎨 Modern Styling
# ======================================================
st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #111827, #1f2937);
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    color: white;
    box-shadow: 0px 4px 20px rgba(0,0,0,0.3);
}
.big-title {
    font-size:28px;
    font-weight:600;
}
</style>
""", unsafe_allow_html=True)

st.title("📊 AI Sales Intelligence Dashboard")
st.caption("Forecasting • Risk Detection • Executive AI Insights")

# ======================================================
# 🔁 Session State
# ======================================================
if "forecast_output" not in st.session_state:
    st.session_state.forecast_output = None

if "risk_output" not in st.session_state:
    st.session_state.risk_output = None

# ======================================================
# 📂 Sidebar Upload
# ======================================================
with st.sidebar:
    st.header("📁 Upload Dataset")
    uploaded_file = st.file_uploader(
        "Upload CSV / Excel / TSV",
        type=["csv", "xlsx", "xls", "txt", "tsv"]
    )
    st.divider()
    st.caption("Required columns: Date + Revenue (auto-detected if possible)")

# ======================================================
# 📊 MAIN LOGIC
# ======================================================
if uploaded_file:

    def read_file(file):
        ext = file.name.split(".")[-1].lower()
        if ext == "csv":
            return pd.read_csv(file, encoding="cp1252")
        elif ext in ["xlsx", "xls"]:
            return pd.read_excel(file)
        elif ext == "tsv":
            return pd.read_csv(file, delimiter="\t")
        elif ext == "txt":
            return pd.read_csv(file)
        return None

    raw_df = read_file(uploaded_file)
    df = clean_data(raw_df)

    # 🔎 Auto detect date & revenue
    for col in df.columns:
        if "date" in col.lower():
            df.rename(columns={col: "date"}, inplace=True)
        if "sale" in col.lower() or "revenue" in col.lower() or "amount" in col.lower():
            df.rename(columns={col: "revenue"}, inplace=True)

    # ======================================================
    # 📊 GLOBAL HEALTH
    # ======================================================
    st.divider()
    st.subheader("📊 Business Health Overview")

    risk_score = (
        st.session_state.risk_output["risk_score"]
        if st.session_state.risk_output else 0
    )

    growth = (
        st.session_state.forecast_output["predicted_growth_percent"]
        if st.session_state.forecast_output else 0
    )

    health_score = max(0, min(100, 100 - (risk_score * 50) + growth))

    col1, col2, col3 = st.columns(3)
    col1.metric("Health Score", f"{health_score:.0f}/100")
    col2.metric("Risk Score", f"{risk_score:.2f}")
    col3.metric("Growth Forecast", f"{growth:.2f}%")

    # 🎯 Gauge Chart
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=health_score,
        title={"text": "Business Health"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "green"},
            "steps": [
                {"range": [0, 40], "color": "#ef4444"},
                {"range": [40, 70], "color": "#f59e0b"},
                {"range": [70, 100], "color": "#22c55e"},
            ],
        }
    ))
    st.plotly_chart(fig_gauge, use_container_width=True)

    # ======================================================
    # 📑 Tabs
    # ======================================================
    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Data Overview",
        "📈 Forecasting",
        "🚨 Risk Analysis",
        "🧠 Executive Insight"
    ])

    # ======================================================
    # 📄 TAB 1
    # ======================================================
    with tab1:
        st.subheader("Dataset Summary")

        col1, col2, col3 = st.columns(3)
        col1.metric("Rows", df.shape[0])
        col2.metric("Columns", df.shape[1])
        col3.metric("File Type", uploaded_file.name.split(".")[-1])

        st.dataframe(df.head(), use_container_width=True)

        metrics = automated_eda(df)

        st.subheader("Business Metrics")
        cols = st.columns(3)
        i = 0
        for k, v in metrics.items():
            if k != "correlation_matrix":
                cols[i % 3].metric(k, v)
                i += 1

        if "correlation_matrix" in metrics:
            st.subheader("Correlation Matrix")
            st.dataframe(metrics["correlation_matrix"])

    # ======================================================
    # 📈 TAB 2 – Forecast
    # ======================================================
    with tab2:
        st.subheader("Revenue Forecast (Next 3 Months)")
        run_forecast = st.button("Run Forecast", key="forecast_btn")

        if run_forecast:
            model, forecast, growth = revenue_forecast(df)

            st.session_state.forecast_output = {
                "predicted_growth_percent": growth
            }

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=forecast["ds"],
                y=forecast["yhat"],
                mode="lines",
                name="Forecast"
            ))

            if "yhat_lower" in forecast.columns:
                fig.add_trace(go.Scatter(
                    x=forecast["ds"],
                    y=forecast["yhat_upper"],
                    fill=None,
                    mode="lines",
                    line_color="lightgray",
                    name="Upper Bound"
                ))

                fig.add_trace(go.Scatter(
                    x=forecast["ds"],
                    y=forecast["yhat_lower"],
                    fill='tonexty',
                    mode="lines",
                    line_color="lightgray",
                    name="Lower Bound"
                ))

            fig.update_layout(
                template="plotly_white",
                title="Revenue Forecast with Confidence Interval"
            )

            st.plotly_chart(fig, use_container_width=True)
            st.metric("Predicted Growth", f"{growth:.2f}%")

    # ======================================================
    # 🚨 TAB 3 – Risk
    # ======================================================
    with tab3:
        st.subheader("Downfall Risk Detection")
        run_risk = st.button("Run Risk Analysis", key="risk_btn")

        if run_risk:
            risk_output = downfall_risk_analysis(df)
            st.session_state.risk_output = risk_output

            st.metric("Risk Score", f"{risk_output['risk_score']:.2f}")
            st.metric("Anomaly Count", risk_output["anomaly_count"])

            if risk_output["main_causes"]:
                st.markdown("### Root Causes")
                for cause in risk_output["main_causes"]:
                    st.warning(cause)

    # ======================================================
    # 🧠 TAB 4 – Executive Insight
    # ======================================================
    with tab4:
        run_report = st.button("Generate Executive Report", key="report_btn")

        if run_report:
            if st.session_state.forecast_output and st.session_state.risk_output:

                combined = {
                    "predicted_growth_percent":
                        st.session_state.forecast_output["predicted_growth_percent"],
                    "risk_score":
                        st.session_state.risk_output["risk_score"],
                    "anomaly_count":
                        st.session_state.risk_output["anomaly_count"],
                    "main_causes":
                        st.session_state.risk_output["main_causes"]
                }

                report = generate_business_report(combined)

                st.success("Executive Report Generated")
                st.markdown("### 📄 Executive Summary")
                st.markdown(f"""
                <div class="metric-card">
                {report}
                </div>
                """, unsafe_allow_html=True)

            else:
                st.warning("Run Forecast and Risk Analysis first.")

else:
    st.info("Upload a dataset to begin.")