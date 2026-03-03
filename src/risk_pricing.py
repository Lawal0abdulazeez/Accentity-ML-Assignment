def risk_based_pricing(pd: float, monthly_income: float, max_dti: float = 0.3, base_rate: float = 0.05) -> dict:
    """
    Translates Probability of Default (PD) to a Credit Limit and Interest Rate.
    """
    # Hard bounds for predatory checks
    MAX_ALLOWABLE_PD = 0.25 
    if pd > MAX_ALLOWABLE_PD:
        return {"status": "reject", "limit": 0, "interest_rate": None}
    
    # Calculate limit via discounted DTI
    safe_limit = monthly_income * max_dti * (1 - pd)
    
    # Scale interest rate slightly by risk, but cap strictly to avoid poverty traps
    risk_premium = pd * 0.5 
    assigned_rate = min(base_rate + risk_premium, 0.20) # Capped at 20%
    
    return {
        "status": "approve", 
        "limit": round(safe_limit, -2), # Round to nearest 100
        "interest_rate": round(assigned_rate, 3)
    }
