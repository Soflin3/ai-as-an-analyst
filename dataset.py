import pandas as pd
import numpy as np

np.random.seed(42)

# Date range (1 year)
dates = pd.date_range(start="2023-01-01", periods=365)

data = pd.DataFrame()
data["date"] = dates

# Growth phase
revenue = []
marketing = []
churn = []
customers = []
expenses = []

for i in range(365):
    
    if i < 180:  # Growth phase
        base = 10000 + i * 20
        revenue.append(base + np.random.normal(0, 500))
        marketing.append(3000 + np.random.normal(0, 200))
        churn.append(np.random.uniform(0.02, 0.05))
        
    elif i < 270:  # Stable phase
        base = 14000 + np.random.normal(0, 300)
        revenue.append(base)
        marketing.append(2800 + np.random.normal(0, 200))
        churn.append(np.random.uniform(0.04, 0.06))
        
    else:  # Downfall phase
        base = 14000 - (i - 270) * 50
        revenue.append(base + np.random.normal(0, 400))
        marketing.append(2000 - (i - 270) * 10)
        churn.append(np.random.uniform(0.08, 0.15))

    customers.append(200 + np.random.normal(0, 20))
    expenses.append(7000 + np.random.normal(0, 300))

data["revenue"] = revenue
data["marketing_spend"] = marketing
data["new_customers"] = customers
data["churn_rate"] = churn
data["expenses"] = expenses

# Introduce Missing Values
for col in ["revenue", "marketing_spend", "churn_rate"]:
    missing_idx = np.random.choice(data.index, size=20, replace=False)
    data.loc[missing_idx, col] = np.nan

# Save
data.to_csv("synthetic_business_data.csv", index=False)

print("Dataset generated successfully!")