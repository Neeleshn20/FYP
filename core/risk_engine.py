def compute_risk(metrics):

    forecast_risk = metrics["MAPE"]
    volatility_risk = metrics["Allocation CV"]
    capital_risk = 1 - metrics["Capital Efficiency"]
    economic_risk = metrics["Loss Ratio"]

    # Normalize safely
    forecast_risk = min(forecast_risk, 1)
    volatility_risk = min(volatility_risk, 1)
    capital_risk = min(capital_risk, 1)
    economic_risk = min(economic_risk, 1)

    risk_score = (
        0.3 * forecast_risk +
        0.25 * volatility_risk +
        0.2 * capital_risk +
        0.25 * economic_risk
    )

    return risk_score