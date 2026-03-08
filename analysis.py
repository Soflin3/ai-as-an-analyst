# analysis.py

import pandas as pd
import numpy as np


def automated_eda(df: pd.DataFrame) -> dict:
    """
    Automated Business EDA Module
    Returns structured business health metrics
    """

    df = df.copy()

    metrics = {}

    # -----------------------------------
    # 1️⃣ Revenue Growth Calculation
    # -----------------------------------
    if "Sales" in df.columns:
        total_revenue = df["Sales"].sum()
        revenue_growth = df["Sales"].pct_change().mean()

        metrics["total_revenue"] = round(total_revenue, 2)
        metrics["avg_revenue_growth"] = round(revenue_growth, 4)

    # -----------------------------------
    # 2️⃣ Churn Trend
    # -----------------------------------
    # Assuming a column named "Churn" with 1 = churned, 0 = active
    if "Churn" in df.columns:
        churn_rate = df["Churn"].mean()
        metrics["churn_rate"] = round(churn_rate, 4)

    # -----------------------------------
    # 3️⃣ Correlation Matrix
    # -----------------------------------
    numeric_df = df.select_dtypes(include=np.number)

    if not numeric_df.empty:
        corr_matrix = numeric_df.corr()
        metrics["correlation_matrix"] = corr_matrix

    # -----------------------------------
    # 4️⃣ Rolling Average (Sales)
    # -----------------------------------
    if "Sales" in df.columns:
        df["rolling_avg_sales"] = df["Sales"].rolling(window=3).mean()
        rolling_trend = df["rolling_avg_sales"].iloc[-1]

        metrics["latest_rolling_avg_sales"] = (
            round(float(rolling_trend), 2)
            if not np.isnan(rolling_trend)
            else None
        )

    # -----------------------------------
    # 5️⃣ Business Health Score (Optional Bonus)
    # -----------------------------------
    health_score = 0

    if "avg_revenue_growth" in metrics:
        if metrics["avg_revenue_growth"] > 0:
            health_score += 1

    if "churn_rate" in metrics:
        if metrics["churn_rate"] < 0.2:
            health_score += 1

    metrics["business_health_score"] = health_score  # 0–2 scale

    return metrics
