# downfall_detection.py

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import shap


def downfall_risk_analysis(df):
    """
    Performs business downfall risk detection.

    Returns:
        {
            "risk_score": float,
            "main_causes": list,
            "anomaly_count": int
        }
    """

    # -----------------------------
    # 1️⃣ Basic Validation
    # -----------------------------
    if df is None or df.empty:
        raise ValueError("Input dataframe is empty.")

    df = df.copy()

    # Try to auto-detect revenue column
    revenue_col = None
    for col in df.columns:
        if col.lower() in ["revenue", "sales", "amount", "income", "total","expenses"]:
            revenue_col = col
            break

    if revenue_col is None:
        raise ValueError("No revenue column found in dataset.")

    # -----------------------------
    # 2️⃣ Feature Engineering
    # -----------------------------
    df["revenue_growth"] = df[revenue_col].pct_change().fillna(0)
    df["rolling_mean"] = df[revenue_col].rolling(window=3).mean().fillna(method="bfill")
    df["rolling_std"] = df[revenue_col].rolling(window=3).std().fillna(0)

    features = ["revenue_growth", "rolling_mean", "rolling_std"]

    X = df[features].fillna(0)

    # -----------------------------
    # 3️⃣ Scaling
    # -----------------------------
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # -----------------------------
    # 4️⃣ Anomaly Detection
    # -----------------------------
    iso = IsolationForest(contamination=0.15, random_state=42)
    df["anomaly"] = iso.fit_predict(X_scaled)

    anomaly_count = (df["anomaly"] == -1).sum()
    risk_score = round(anomaly_count / len(df), 2)

    # -----------------------------
    # 5️⃣ Feature Importance (Random Forest)
    # -----------------------------
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    rf.fit(X_scaled, df[revenue_col])

    importances = rf.feature_importances_

    feature_importance = pd.DataFrame({
        "feature": features,
        "importance": importances
    }).sort_values(by="importance", ascending=False)

    # -----------------------------
    # 6️⃣ SHAP Root Cause
    # -----------------------------
    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X_scaled)

    mean_shap = np.abs(shap_values).mean(axis=0)

    shap_importance = pd.DataFrame({
        "feature": features,
        "importance": mean_shap
    }).sort_values(by="importance", ascending=False)

    main_causes = shap_importance["feature"].head(2).tolist()

    # Convert technical names to business-friendly terms
    readable_causes = []
    for cause in main_causes:
        if cause == "revenue_growth":
            readable_causes.append("Negative or unstable revenue growth")
        elif cause == "rolling_mean":
            readable_causes.append("Declining average revenue trend")
        elif cause == "rolling_std":
            readable_causes.append("High revenue volatility")

    # -----------------------------
    # 7️⃣ Structured Output
    # -----------------------------
    result = {
        "risk_score": risk_score,
        "main_causes": readable_causes,
        "anomaly_count": int(anomaly_count)
    }

    return result