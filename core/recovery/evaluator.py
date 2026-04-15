# evaluator.py

def compute_metrics(demand, allocation):
    unmet = max(0, demand - allocation)
    overstock = max(0, allocation - demand)

    service_level = 1 - (unmet / (demand + 1e-5))
    volatility = abs(allocation - demand)

    return {
        "service_level": service_level,
        "unmet_demand": unmet,
        "overstock": overstock,
        "volatility": volatility
    }