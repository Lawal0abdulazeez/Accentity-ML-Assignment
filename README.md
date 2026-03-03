# From Bank Statement to Risk Signal — ML Assessment

## Introduction
The goal of this pipeline is to transition from raw transactional behaviors to a structured, predictive framework for loan origination. The approaches outlined prioritize **economic reality, interpretability, and robust risk management** over isolated algorithmic complexity. All corresponding Python logic is separated into modular scripts within the `src/` directory.

---

## Part 1 — Feature Engineering Strategy

A robust underwriting model relies more on behavioral truths than static attributes.

### 1. Behavioral Signals to Extract
*   **Betting & Discretionary Spend Ratio:** Total spent on betting/entertainment divided by total monthly income.
    *   *Economic context:* Measures risk appetite and financial discipline.
    *   *Expected correlation:* High betting spend strongly correlates with a higher probability of default (PD).
    *   *Where it misleads:* Transactions misclassified as betting by the merchant gateway.
*   **Essential Spend Coverage:** (Food + Utilities + Healthcare) / Monthly Income.
    *   *Economic context:* Indicates living costs vs. available cash.
    *   *Expected correlation:* Moderately high ratios indicate living paycheck-to-paycheck, leading to higher default during emergencies.
    *   *Where it misleads:* Customers who use cash primarily for essentials while keeping the bank account purely for digital transfers.
*   **Micro-Purchase Velocity (e.g., Airtime < ₦500):** Frequency of tiny volume purchases.
    *   *Economic context:* Signals a lack of lump-sum liquidity and a "hand-to-mouth" cash flow.
    *   *Expected correlation:* High frequency of micro-purchases correlates heavily with low liquidity and higher default risk.
    *   *Where it misleads:* Point of Sale (POS) agents or small business owners who buy and resell airtime.

### 2. Treating Customers with No Prior Loans
**Strategy:** Treat "New-to-Credit" (NTC) as a distinct segment rather than a missing data problem.
*   Add a boolean feature `is_new_to_credit`. For NTC customers, traditional credit variables (like past defaults) are kept at a safe baseline (e.g., 0).
*   The system falls back to **cash-flow underwriting**, relying entirely on the behavioral signals engineered above.

### 3. Normalizing Across Income Brackets
**Strategy:** Convert absolute values into relative ratios.
*   Instead of `total_amount_saved`, use `savings_rate_per_month` (Savings / Inflow).
*   *Why it matters:* A ₦10,000 debit is minor for someone earning ₦1M but a crisis for someone earning ₦30k. Normalization ensures the model learns **financial behavior**.

### 4. Avoiding Socioeconomic Bias
**Strategy:** Focus strictly on *repayment capacity characteristics* and execute blind algorithms.
*   Explicitly reduced implicitly biased features (geolocation proxies, names, inferred gender).
*   Implement **Disparate Impact Analysis** during model validation.

---

## Part 2 — Model Architecture

**Choice:** Gradient Boosting (**LightGBM**) combined with SHAP.

### Why this choice?
*   **Interpretability Needs:** With SHAP (SHapley Additive exPlanations), LightGBM provides localized feature importance for every single prediction, enabling clear adverse action codes.
*   **Deployment Constraints:** LightGBM models compile to highly optimized binaries. They offer lightning-fast inference for real-time endpoints.
*   **Lender Adoption:** Tabular tree-based models are industry standards. They handle non-linear relationships and missing data better than Logistic Regression.

### Prioritized Metrics for Nigeria’s Lending Environment
*   **Expected Loss:** This is the most critical metric. Approving a bad borrower loses the entire principal, whereas denying a good borrower only costs the margin (interest).
*   **Precision@K:** Crucial when constrained by capital. Ensures top `K` approved customers are truly low risk.

 *Code Reference:* [`src/expected_loss.py`](./src/expected_loss.py)

---

## Part 3 — Risk-Based Pricing Framework

Instead of a binary Yes/No, we orchestrate a continuous mapping: `Probability of Default (PD) → Credit Limit & Interest Rate`.

### Execution Strategy:
1.  **Cap Exposure (Limit Assignment):** 
    Determine the maximum Debt-To-Income (DTI) ratio. 
    `Limit = Monthly Income * Base_DTI * (1 - PD)`
2.  **Prevent Predatory Pricing & Poverty Traps:**
    *   **The Cap:** If an applicant's PD requires an interest rate of over 25% just to break even, reject them.
    *   **The Graduation Path:** Provide "micro-limits" at low baseline rates to NTC users. Upon successful repayment, limit dynamically expands while interest rate scales down.

 *Code Reference:* [`src/risk_pricing.py`](./src/risk_pricing.py)

---

## Part 4 — Adversarial Thinking & Gaming the System

Models face adversarial attacks when borrowers manipulate their behavior.

1.  **Salary routed through a second account:**
    *   *Failure:* Perceived as high raw outflow / low liquidity.
    *   *Detection:* Use fuzzy matching on account names or BVN check. Discard high-velocity pass-through money where Funds In = Funds Out within 24 hours.
2.  **Heavy cash user (low digital footprint):**
    *   *Failure:* Categorization as NTC or high assumed risk.
    *   *Detection:* Triangulate with alternative signals—telco data or prepaid electricity payments (cannot be bypassed).
3.  **High-income gambler:**
    *   *Failure:* High absolute income artificially masks the DTI.
    *   *Detection:* Rigid thresholds isolating Merchant Category Codes (MCC) belonging to betting platforms.
4.  **Borrows from multiple BNPL apps (Loan Stacking):**
    *   *Failure:* Undercalculated actual debt burden.
    *   *Detection:* Scan debit narratives using Regex for competitor keywords. Treat these specific debits as parallel credit liabilities.

 *Code Reference:* [`src/adversarial_detection.py`](./src/adversarial_detection.py)

---

## Part 5 — Minimal Code Implementation

A clean, modular script that ingests the raw customer dictionary and outputs a standardized, informative feature vector ready for modeling.

 *Code Reference:* [`src/feature_engineering.py`](./src/feature_engineering.py)
