import numpy as np

def calculate_expected_loss(y_true, y_pred_proba, loan_amounts, recovery_rate=0.1):
    """
    Evaluates model performance economically, not just statistically.
    Expected Loss = Probability of Default * Exposure At Default * Loss Given Default
    """
    loss_given_default = loan_amounts * (1 - recovery_rate)
    expected_financial_loss = np.sum(y_pred_proba * loss_given_default)
    return expected_financial_loss
