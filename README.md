# Amazon Checkout Success Rate Analysis - 2026

> **"Finding the Goldilocks Zone: Where Customer Success Meets Revenue Value"**

A data-driven analysis to identify which product segments drive both customer satisfaction and revenue—guiding strategic placement and promotion decisions.

---

## The Business Problem

As Product Managers at Amazon, we want to maximize **Checkout Success Rate** by understanding:
1. Which product categories have the highest "stickiness" (customer satisfaction)
2. Which categories deliver the highest Average Order Value (AOV)
3. The **"Goldilocks Zone"** — categories that excel at BOTH

---

## The Approach

Since our dataset contains product/review data rather than transaction logs, we use:
- **Rating + Review Count** → Proxy for "Success/Satisfaction Rate"
- **Discounted Price** → AOV metric
- **Category** → Segmentation variable

---

## Key Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Success Score** | `Rating × 60% + Review Volume × 40%` | Combined satisfaction & engagement |
| **Completion Rate** | `Success Score / 5 × 100%` | Normalized success percentage |
| **AOV** | `Average Discounted Price` | Average value per transaction |
| **Revenue Efficiency** | `Completion Rate × AOV` | The "Goldilocks" metric |

---

## The Strategic Matrix

Our visualization plots categories on a 2x2 matrix:

```
        High AOV
            ▲
            │   ★ GOLDIOCKS ZONE ★
   Promote │   (High Success + High AOV)
            │
────────────┼────────────► High Success Rate
   Improve  │   Maintain
            │
        Low AOV
```

---

## Running the Analysis

```bash
# Install dependencies
pip install -r requirements.txt

# Run the analysis
python amazon_checkout_analysis.py
```

**Outputs:**
- `output/strategic_matrix.html` — Interactive bubble chart
- `output/strategic_matrix.png` — Static visualization
- `output/category_strategic_analysis.csv` — Full data export

---

## Strategic Recommendations

### Priority 1: Promote Goldilocks Zone Categories
- High completion rate + High AOV
- Feature on homepage, prime checkout placement

### Priority 2: Improve High-Value/Low-Success
- Investigate quality issues
- Consider price adjustments

### Priority 3: Maintain High-Success/Low-Value
- Bundle strategies to increase AOV
- Volume-based promotions

---

## Data Source

Amazon Product Dataset 2025 — Columns include:
- Product details (ID, name, category)
- Pricing (discounted, actual, discount %)
- Customer signals (rating, rating count, reviews)

---

## Author

**Sreeja Penke** — Product Analyst | January 2026
