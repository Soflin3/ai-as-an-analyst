from prophet import Prophet
import pandas as pd


def revenue_forecast(df, date_col="date", revenue_col=None):

    df = df.copy()

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()

    # -----------------------------
    # Auto-detect revenue column
    # -----------------------------
    if revenue_col is None:
        possible_cols = ["revenue", "sales", "amount", "income", "total","expenses"]
        for col in df.columns:
            if col in possible_cols:
                revenue_col = col
                break

    if revenue_col is None:
        raise ValueError(
            f"No revenue column found. Available columns: {df.columns.tolist()}"
        )

    # -----------------------------
    # Auto-detect date column
    # -----------------------------
    if date_col.lower() not in df.columns:
        for col in df.columns:
            if "date" in col:
                date_col = col
                break

    if date_col not in df.columns:
        raise ValueError(
            f"No date column found. Available columns: {df.columns.tolist()}"
        )

    # -----------------------------
    # Convert date
    # -----------------------------
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])

    # Remove cancelled orders
    if "status" in df.columns:
        df = df[df["status"].str.lower() != "cancelled"]

    # -----------------------------
    # Aggregate daily revenue
    # -----------------------------
    daily_revenue = (
        df.groupby(date_col)[revenue_col]
        .sum()
        .reset_index()
    )

    daily_revenue.columns = ["ds", "y"]
    daily_revenue = daily_revenue.sort_values("ds")

    # -----------------------------
    # Prophet Model
    # -----------------------------
    model = Prophet()
    model.fit(daily_revenue)

    future = model.make_future_dataframe(periods=90)
    forecast = model.predict(future)

    # -----------------------------
    # Growth %
    # -----------------------------
    last_actual = daily_revenue["y"].iloc[-1]
    future_revenue = forecast["yhat"].iloc[-1]

    if last_actual == 0:
        growth_percent = 0
    else:
        growth_percent = ((future_revenue - last_actual) / last_actual) * 100

    return model, forecast, round(growth_percent, 2)