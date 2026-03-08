# preprocessing.py

import pandas as pd
import numpy as np


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Automated preprocessing pipeline:
    - Missing value handling
    - Date parsing
    - Feature engineering (Month, Growth Rate, Profit Margin)
    Returns cleaned dataframe
    """

    df = df.copy()

    # -----------------------------
    # 1️⃣ Handle Missing Values
    # -----------------------------

    # Numeric columns → fill with median
    numeric_cols = df.select_dtypes(include=np.number).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())

    # Categorical columns → fill with mode
    categorical_cols = df.select_dtypes(include="object").columns
    for col in categorical_cols:
        df[col] = df[col].fillna(df[col].mode()[0])

    # -----------------------------
    # 2️⃣ Date Parsing
    # -----------------------------

    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")
            df["Month"] = df[col].dt.month

    # -----------------------------
    # 3️⃣ Feature Engineering
    # -----------------------------

    # Growth Rate (if Sales column exists)
    if "Sales" in df.columns:
        df["Growth_Rate"] = df["Sales"].pct_change().fillna(0)

    # Profit Margin (if Profit & Sales exist)
    if "Profit" in df.columns and "Sales" in df.columns:
        df["Profit_Margin"] = (df["Profit"] / df["Sales"]).replace([np.inf, -np.inf], 0).fillna(0)

    return df
