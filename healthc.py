def calculate_health_score(growth, risk_score, anomaly_count):
    growth_component = min(max(growth * 2, 0), 40)
    risk_penalty = risk_score * 40
    anomaly_penalty = min(anomaly_count * 2, 20)

    score = 100 - risk_penalty - anomaly_penalty + growth_component
    return max(min(score, 100), 0)