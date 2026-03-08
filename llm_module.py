from typing import Dict, List


def generate_business_report(business_data: Dict) -> str:
    """
    Generates an executive-grade structured business intelligence report.

    Expected business_data keys:
        - predicted_growth_percent (float)
        - risk_score (float between 0 and 1)
        - anomaly_count (int)
        - main_causes (List[str])
    """

    # ---------------------------------------------------------
    # Input Extraction + Validation
    # ---------------------------------------------------------
    growth = float(business_data.get("predicted_growth_percent", 0.0))
    risk = float(business_data.get("risk_score", 0.0))
    anomaly_count = int(business_data.get("anomaly_count", 0))
    causes: List[str] = business_data.get("main_causes", [])

    risk = max(0.0, min(risk, 1.0))  # Clamp to valid probability range

    # ---------------------------------------------------------
    # Risk Classification
    # ---------------------------------------------------------
    if risk >= 0.75:
        risk_level = "HIGH"
        risk_severity = "🔴 Critical"
    elif risk >= 0.40:
        risk_level = "MODERATE"
        risk_severity = "🟠 Elevated"
    else:
        risk_level = "LOW"
        risk_severity = "🟢 Stable"

    # ---------------------------------------------------------
    # Growth Interpretation
    # ---------------------------------------------------------
    if growth < -5:
        growth_outlook = "Significant Contraction"
    elif growth < 0:
        growth_outlook = "Mild Contraction"
    elif growth <= 5:
        growth_outlook = "Stable / Modest Growth"
    else:
        growth_outlook = "Strong Expansion"

    if growth < 0:
        revenue_statement = (
            f"Revenue is projected to decline by {abs(growth):.2f}% "
            f"in the upcoming quarter."
        )
    else:
        revenue_statement = (
            f"Revenue is projected to grow by {growth:.2f}% "
            f"in the upcoming quarter."
        )

    # ---------------------------------------------------------
    # Risk Drivers
    # ---------------------------------------------------------
    if causes:
        risk_drivers = "\n".join([f"   • {c}" for c in causes])
    else:
        risk_drivers = "   • No significant structural risk drivers detected."

    # ---------------------------------------------------------
    # Risk-Growth Matrix Insight
    # ---------------------------------------------------------
    if risk >= 0.75 and growth < 0:
        scenario = "High-risk contraction scenario detected. Immediate intervention required."
    elif risk >= 0.75 and growth >= 0:
        scenario = "Growth under high volatility conditions. Risk containment is critical."
    elif risk < 0.40 and growth > 5:
        scenario = "Healthy expansion under controlled risk profile."
    else:
        scenario = "Balanced performance with moderate volatility exposure."

    # ---------------------------------------------------------
    # Strategic Recommendations Engine
    # ---------------------------------------------------------
    recommendations = []

    if growth < 0:
        recommendations.append("Deploy aggressive customer retention initiatives.")
        recommendations.append("Optimize CAC-to-LTV ratio through marketing reallocation.")

    if risk >= 0.75:
        recommendations.append("Initiate enterprise-wide risk mitigation protocol.")
        recommendations.append("Conduct structured root cause diagnostics on anomaly clusters.")

    if anomaly_count > 5:
        recommendations.append("Perform forensic-level anomaly investigation across revenue streams.")

    if risk < 0.40 and growth > 5:
        recommendations.append("Accelerate expansion strategy while maintaining governance controls.")

    if not recommendations:
        recommendations.append("Maintain current operating model with enhanced KPI monitoring cadence.")

    recommendation_text = "\n".join([f"   • {r}" for r in recommendations])

    # ---------------------------------------------------------
    # Confidence Indicator
    # ---------------------------------------------------------
    confidence_score = max(0, 100 - int(risk * 60) - anomaly_count * 2)
    confidence_score = max(10, min(confidence_score, 95))

    # ---------------------------------------------------------
    # Final Structured Report
    # ---------------------------------------------------------
    report = f"""

   📊 EXECUTIVE BUSINESS INTELLIGENCE REPORT
   
    🔹 Executive Summary: The organization is currently operating under a {risk_level} risk environment. 
    {revenue_statement} A total of {anomaly_count} anomalies were detected in recent operational patterns.
    🔹 Key Risk Drivers: {risk_drivers} 
    🔹 Financial Outlook: If current trends persist, performance volatility may impact short-term revenue stability. 
    🔹 Strategic Recommendations: {recommendation_text} """
    return report.strip()