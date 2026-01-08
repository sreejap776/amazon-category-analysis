"""
=============================================================================
AMAZON CHECKOUT SUCCESS RATE ANALYSIS - 2026 STRATEGIC INSIGHTS
=============================================================================

BUSINESS PROBLEM:
-----------------
As Product Managers, we want to identify which product segments have:
1. Highest "stickiness" (customer satisfaction = proxy for success rate)
2. Highest Average Order Value (AOV)
3. Optimal "Revenue Efficiency" (sweet spot of satisfaction + value)

ANALYSIS APPROACH:
-----------------
Since this dataset contains product/review data rather than transaction logs,
we'll use:
- Rating & Review Count as proxies for "Customer Success/Satisfaction"
- Discounted Price as our value metric
- Category as our segmentation variable

This analysis helps identify which product categories drive both
customer satisfaction AND revenue - the "Goldilocks Zone" for investment.
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# SECTION 1: DATA LOADING & QUALITY CHECK
# ============================================================================

print("=" * 80)
print("AMAZON 2026 CHECKOUT SUCCESS RATE ANALYSIS")
print("=" * 80)

# Load data
df = pd.read_csv('data/amazon_sales_2025.csv')

print(f"\n[LOAD] Dataset loaded: {df.shape[0]:,} rows, {df.shape[1]} columns")
print(f"[LOAD] Columns: {', '.join(df.columns.tolist()[:10])}...")

# Display sample data
print("\n[SAMPLE] First 3 rows of key columns:")
key_cols = ['product_name', 'category', 'discounted_price', 'actual_price',
            'discount_percentage', 'rating', 'rating_count']
print(df[key_cols].head(3).to_string(index=False))

# ============================================================================
# SECTION 2: DATA CLEANING
# ============================================================================

print("\n" + "=" * 80)
print("DATA CLEANING & STANDARDIZATION")
print("=" * 80)

# 2.1 Handle missing values in price columns
original_count = len(df)
df = df.dropna(subset=['discounted_price', 'actual_price'])
print(f"\n[CLEAN] Dropped {original_count - len(df):,} rows with missing prices")

# 2.2 Parse price strings (remove currency symbol and commas, convert to float)
def clean_price(price_str):
    """Convert '₹1,099' string to float 1099.0"""
    try:
        return float(str(price_str).replace('₹', '').replace(',', '').strip())
    except:
        return np.nan

df['discounted_price_num'] = df['discounted_price'].apply(clean_price)
df['actual_price_num'] = df['actual_price'].apply(clean_price)
df['discount_pct_num'] = df['discount_percentage'].str.replace('%', '').astype(float)

# Remove any rows where price conversion failed
df = df.dropna(subset=['discounted_price_num', 'actual_price_num'])
print(f"[CLEAN] Price strings converted to numeric")

# 2.3 Parse rating count (remove commas, convert to float)
def clean_rating_count(count_str):
    """Convert '24,269' string to float 24269.0"""
    try:
        return float(str(count_str).replace(',', '').strip())
    except:
        return np.nan

df['rating_count_num'] = df['rating_count'].apply(clean_rating_count)

# 2.4 Clean and standardize rating
df['rating_num'] = pd.to_numeric(df['rating'], errors='coerce')

# 2.5 Extract top-level category (first level before pipe)
def extract_main_category(cat_str):
    """Extract primary category from 'Computers|Accessories|Cables' -> 'Computers'"""
    try:
        return str(cat_str).split('|')[0] if pd.notna(cat_str) else 'Unknown'
    except:
        return 'Unknown'

df['main_category'] = df['category'].apply(extract_main_category)

# 2.6 Create Success/Satisfaction Metric
# Higher rating + more reviews = Higher "Success Rate"
df['success_score'] = (
    df['rating_num'] * 0.6 +  # 60% weight on rating quality
    (np.log1p(df['rating_count_num']) / np.log1p(df['rating_count_num'].max()) * 5) * 0.4  # 40% weight on review volume
)

print(f"[CLEAN] Created 'success_score' metric (rating 60% + review volume 40%)")
print(f"[CLEAN] Main categories identified: {df['main_category'].nunique()}")

# ============================================================================
# SECTION 3: AGGREGATION BY CATEGORY (Segment Analysis)
# ============================================================================

print("\n" + "=" * 80)
print("SEGMENT ANALYSIS BY CATEGORY")
print("=" * 80)

# Aggregate by main category
category_metrics = df.groupby('main_category').agg(
    Total_Products=('product_id', 'count'),
    Avg_Rating=('rating_num', 'mean'),
    Avg_Discounted_Price=('discounted_price_num', 'mean'),
    Avg_Actual_Price=('actual_price_num', 'mean'),
    Avg_Discount_Percentage=('discount_pct_num', 'mean'),
    Total_Reviews=('rating_count_num', 'sum'),
    Avg_Success_Score=('success_score', 'mean'),
    Total_Revenue_Estimate=('discounted_price_num', lambda x: (x * df.loc[x.index, 'rating_count_num']).sum() / 1000)  # Proxy: price * reviews
).reset_index()

# Calculate additional metrics
category_metrics['AOV'] = category_metrics['Avg_Discounted_Price']  # Average Order Value
category_metrics['Completion_Rate'] = (category_metrics['Avg_Success_Score'] / 5) * 100  # Convert to percentage
category_metrics['Revenue_Efficiency'] = (
    (category_metrics['Completion_Rate'] / 100) *
    category_metrics['AOV']
)

# Filter to meaningful segments (at least 5 products)
category_metrics = category_metrics[category_metrics['Total_Products'] >= 5].copy()
category_metrics = category_metrics.sort_values('Revenue_Efficiency', ascending=False)

print(f"\n[AGGREGATE] Analyzing {len(category_metrics)} product categories")
print("\n[TOP 5] Categories by Revenue Efficiency:")
print(category_metrics[['main_category', 'Completion_Rate', 'AOV', 'Revenue_Efficiency']].head().to_string(index=False))

# ============================================================================
# SECTION 4: STRATEGIC SCATTER PLOT - "The Goldilocks Zone"
# ============================================================================

print("\n" + "=" * 80)
print("GENERATING STRATEGIC VISUALIZATION")
print("=" * 80)

# Create the strategic scatter plot
fig = px.scatter(
    category_metrics,
    x='Completion_Rate',
    y='AOV',
    size='Total_Revenue_Estimate',
    hover_data=['main_category', 'Total_Products', 'Avg_Rating', 'Total_Reviews'],
    text='main_category',
    title='<b>Amazon 2026: Product Category Strategic Matrix</b><br>' +
          '<sub>X: Completion/Success Rate | Y: AOV | Bubble Size: Revenue Impact</sub>',
    labels={
        'Completion_Rate': 'Customer Success Rate (%)',
        'AOV': 'Average Order Value (₹)',
        'Total_Revenue_Estimate': 'Estimated Revenue Impact (K)'
    },
    color='Revenue_Efficiency',
    color_continuous_scale='Viridis',
    size_max=60,
    template='plotly_white'
)

# Add quadrant lines for "Goldilocks Zone"
avg_x = category_metrics['Completion_Rate'].mean()
avg_y = category_metrics['AOV'].mean()

fig.add_hline(y=avg_y, line_dash="dash", line_color="gray", opacity=0.5, annotation_text="Avg AOV")
fig.add_vline(x=avg_x, line_dash="dash", line_color="gray", opacity=0.5, annotation_text="Avg Success")

# Add "Goldilocks Zone" annotation (top-right quadrant)
fig.add_annotation(
    x=95, y=category_metrics['AOV'].max() * 0.9,
    text="<b>★ GOLDILOCKS ZONE ★</b><br>High Success + High AOV<br>PROMOTE THESE",
    showarrow=False,
    bgcolor="rgba(0,255,0,0.2)",
    bordercolor="green",
    borderwidth=2,
    font=dict(size=10)
)

# Adjust text position
fig.update_traces(textposition='top center')
fig.update_layout(
    height=700,
    width=1000,
    font=dict(size=12)
)

# Save interactive plot
fig.write_html('output/strategic_matrix.html')
print(f"\n[EXPORT] Interactive strategic map saved to: output/strategic_matrix.html")

# Also create a static version
fig.write_image('output/strategic_matrix.png')
print(f"[EXPORT] Static version saved to: output/strategic_matrix.png")

# ============================================================================
# SECTION 5: STRATEGIC RANKING & RECOMMENDATIONS
# ============================================================================

print("\n" + "=" * 80)
print("STRATEGIC RECOMMENDATIONS - 2026")
print("=" * 80)

# Create ranking table
category_metrics['Rank'] = range(1, len(category_metrics) + 1)
category_metrics['Strategy'] = category_metrics.apply(
    lambda row: (
        "🟢 PROMOTE" if row['Completion_Rate'] > avg_x and row['AOV'] > avg_y else
        "🟡 IMPROVE" if row['Completion_Rate'] < avg_x and row['AOV'] > avg_y else
        "🟡 MAINTAIN" if row['Completion_Rate'] > avg_x and row['AOV'] < avg_y else
        "🔴 DE-PRIORITIZE"
    ), axis=1
)

# Display summary
summary_cols = ['Rank', 'main_category', 'Completion_Rate', 'AOV', 'Revenue_Efficiency', 'Total_Products', 'Strategy']
print("\n" + category_metrics[summary_cols].to_string(index=False))

# Export detailed CSV
category_metrics.to_csv('output/category_strategic_analysis.csv', index=False)
print(f"\n[EXPORT] Full analysis exported to: output/category_strategic_analysis.csv")

# ============================================================================
# SECTION 6: EXECUTIVE SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("EXECUTIVE SUMMARY")
print("=" * 80)

top_category = category_metrics.iloc[0]
bottom_category = category_metrics.iloc[-1]

print(f"""
┌──────────────────────────────────────────────────────────────────────────────┐
│                        📊 2026 STRATEGIC RECOMMENDATIONS                     │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  🎯 HIGHEST REVENUE EFFICIENCY                                                │
│     Category: {top_category['main_category']:<30}                            │
│     Success Rate: {top_category['Completion_Rate']:.1f}%  |  AOV: ₹{top_category['AOV']:,.0f}        │
│                                                                              │
│  💡 KEY INSIGHT: Products in the top-right quadrant (High Success + High AOV) │
│     should receive prime placement during checkout and in recommendations.    │
│                                                                              │
│  📈 IMMEDIATE ACTIONS:                                                        │
│     1. Feature top-performing categories on homepage                         │
│     2. Create bundles for high-AOV categories                               │
│     3. Investigate low-success categories for quality issues                 │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
""")

# Calculate overall metrics
overall_success_rate = category_metrics['Completion_Rate'].mean()
overall_aov = category_metrics['AOV'].mean()

print(f"Overall Portfolio Success Rate: {overall_success_rate:.1f}%")
print(f"Overall Portfolio AOV: ₹{overall_aov:,.0f}")
print(f"\nCategories in 'Goldilocks Zone' (above avg on both metrics): "
      f"{len(category_metrics[(category_metrics['Completion_Rate'] > avg_x) & (category_metrics['AOV'] > avg_y)])}")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
