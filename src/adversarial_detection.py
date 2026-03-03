import re

def detect_loan_stacking(transactions: list[dict]) -> bool:
    """
    Detects if a user is burrowing from multiple BNPL apps (Loan Stacking).
    """
    competitors = r"(fairmoney|carbon|palmpay|renmoney|branch|okash)"
    external_loan_payments = 0
    
    for txn in transactions:
        if txn["type"] == "debit":
            # Search narrative/category (Assuming 'narrative' field might exist in real data)
            target_str = txn.get("narrative", "") + " " + txn.get("category", "")
            if re.search(competitors, target_str, re.IGNORECASE):
                external_loan_payments += txn["amount"]
                
    return external_loan_payments > 0 
