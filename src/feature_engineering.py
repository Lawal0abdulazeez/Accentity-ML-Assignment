def extract_behavioral_features(customer: dict) -> dict:
    """
    Extracts 5 behavioral engineered features from a raw customer transaction payload.
    Focuses on ratios and behavioral counts to normalize across income classes.
    """
    # Prevent DivByZero for edge-case accounts
    monthly_income = max(customer.get("monthly_income", 1), 1)
    
    txns = customer.get("transactions", [])
    past_loans = customer.get("previous_loans", [])
    
    # Feature 1: Betting / Discretionary Ratio
    betting_spend = sum(t["amount"] for t in txns if t["type"] == "debit" and t["category"] == "betting")
    betting_ratio = betting_spend / monthly_income
    
    # Feature 2: Essential Spend Ratio (Living costs)
    essentials = {"food", "utility", "health", "education"}
    essential_spend = sum(t["amount"] for t in txns if t["type"] == "debit" and t["category"] in essentials)
    essential_ratio = essential_spend / monthly_income
    
    # Feature 3: Micro-Purchase Velocity (e.g., small airtime purchases <= ₦1k signaling low liquidity)
    micro_txn_freq = sum(1 for t in txns if t["type"] == "debit" and t["category"] == "airtime" and t["amount"] <= 1000)
    
    # Feature 4: Past Defaults Count
    # Isolates behavioral history if they have taken loans before
    past_defaults_count = sum(1 for loan in past_loans if loan.get("repaid") is False)
    
    # Feature 5: New-to-Credit (NTC) Flag
    # Binary flag allowing tree models to optimally branch shadow populations
    is_new_to_credit = 1 if len(past_loans) == 0 else 0

    return {
        "betting_spend_ratio": round(betting_ratio, 4),
        "essential_spend_ratio": round(essential_ratio, 4),
        "micro_transaction_frequency": micro_txn_freq,
        "past_defaults_count": past_defaults_count,
        "is_new_to_credit": is_new_to_credit
    }

if __name__ == "__main__":
    # Example Usage
    data = {
        "customer_id": "A102",
        "monthly_income": 180000,
        "transactions": [
            {"type": "credit", "amount": 150000, "category": "salary"},
            {"type": "debit", "amount": 45000, "category": "food"},
            {"type": "debit", "amount": 30000, "category": "betting"},
            {"type": "debit", "amount": 25000, "category": "transfer"},
            {"type": "debit", "amount": 12000, "category": "airtime"},
        ],
        "previous_loans": [
            {"amount": 50000, "repaid": True},
            {"amount": 30000, "repaid": False}
        ]
    }
    feature_vector = extract_behavioral_features(data)
    print("Extracted Features:", feature_vector)
