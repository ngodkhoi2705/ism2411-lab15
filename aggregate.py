# ISM2411 Lab 15 - Aggregation and Visualization
# Author: Dang Khoi Ngo

# Self-Assessment
# 1. Yes for most charts. The sorted bar chart and the line chart with all 12 months make the finding clear fast, because the title and axis labels say what is plotted. The histogram is the hardest to read in 10 seconds, so I would add a vertical line for the median to point out the typical order.

# 2.
#    Q1: South drove $577,070.57, which is 28.9% above the average region ($447,633.02).
#    Q2: Month 12 was the peak at $195,214.59, which is 30.3% above the average month ($149,816.28).
#    Q3: The mean ($388.70) is above the median ($143.00), so the data is right-skewed. The median is the better typical order, because a few big orders pull the mean up.

# 3. The part I found most unclear was the difference between sum, count and mean inside groupby, because the same column can answer very different questions. Writing the question first in a comment helped me pick the right one.

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Make the charts folder if it is not there yet, so savefig does not crash.
os.makedirs('charts', exist_ok=True)

# parse_dates turns order_date back into datetime, because a CSV file only stores text.
df = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])
print(f'Loaded shape: {df.shape}')

print('--- Q1: Revenue by region ---')
# Bar chart, because we compare a few categories. Sorted high to low so the top region is easy to spot.
by_region = df.groupby('region')['revenue'].sum().reset_index()
by_region = by_region.sort_values('revenue', ascending=False)
print(by_region)

plt.figure(figsize=(10, 5))
plt.bar(by_region['region'], by_region['revenue'], color='steelblue')
plt.title('Total Revenue by Region')
plt.xlabel('Region')
plt.ylabel('Revenue ($)')
plt.savefig('charts/q1_revenue_by_region.png')
plt.close()

top_region = by_region.iloc[0]['region']
top_revenue = by_region.iloc[0]['revenue']
avg_region = by_region['revenue'].mean()
pct_above = (top_revenue / avg_region - 1) * 100
print(f'Q1: {top_region} drove ${top_revenue:,.2f}, which is {pct_above:.1f}% above the average region (${avg_region:,.2f}).')

print('--- Q2: Monthly revenue trend ---')
# Line chart, because months follow a time order and we want to see the trend.
df['month'] = df['order_date'].dt.month
monthly = df.groupby('month')['revenue'].sum()
# reindex keeps all 12 months even if one has no orders, so the line has no gaps.
monthly = monthly.reindex(range(1, 13), fill_value=0)
print(monthly)

plt.figure(figsize=(10, 5))
plt.plot(monthly.index, monthly.values, marker='o', color='darkgreen')
plt.xticks(range(1, 13))
plt.title('Monthly Revenue Trend')
plt.xlabel('Month')
plt.ylabel('Revenue ($)')
plt.grid(alpha=0.3)
plt.savefig('charts/q2_monthly_trend.png')
plt.close()

peak_month = monthly.idxmax()
peak_revenue = monthly.max()
avg_month = monthly.mean()
peak_pct = (peak_revenue / avg_month - 1) * 100
print(f'Q2: Month {peak_month} was the peak at ${peak_revenue:,.2f}, which is {peak_pct:.1f}% above the average month (${avg_month:,.2f}).')

print('--- Q3: Order size distribution ---')
# Histogram, because we want the shape of one number column. bins=20 is detailed enough to show the shape without too much noise.
# Exercise 5: this chart uses Seaborn instead of matplotlib.
plt.figure(figsize=(10, 5))
sns.histplot(df['revenue'], bins=20, color='coral')
plt.title('Distribution of Order Revenue')
plt.xlabel('Order Revenue ($)')
plt.ylabel('Number of Orders')
plt.savefig('charts/q3_order_distribution.png')
plt.close()

median_rev = df['revenue'].median()
mean_rev = df['revenue'].mean()
print(f'Median order: ${median_rev:,.2f}')
print(f'Mean order: ${mean_rev:,.2f}')
if mean_rev > median_rev:
    print(f'Q3: The mean (${mean_rev:,.2f}) is above the median (${median_rev:,.2f}), so the data is right-skewed. The median is the better typical order, because a few big orders pull the mean up.')
else:
    print(f'Q3: The mean (${mean_rev:,.2f}) is not above the median (${median_rev:,.2f}), so the data is not right-skewed.')
# Seaborn vs matplotlib: Seaborn gave a cleaner default look with one line of code, while matplotlib needed more lines for the same chart.

print('--- Q4: Return rate by region ---')
# Business question: which region has the highest share of returns?
# Bar chart, because we compare a few regions. I use a percent instead of a count so a big region does not look worse just because it has more orders.
df['is_return'] = df['revenue'] < 0
return_rate = df.groupby('region')['is_return'].mean() * 100
return_rate = return_rate.sort_values(ascending=False)
print(return_rate)

plt.figure(figsize=(10, 5))
plt.bar(return_rate.index, return_rate.values, color='crimson')
plt.title('Return Rate by Region')
plt.xlabel('Region')
plt.ylabel('Orders That Were Returns (%)')
plt.savefig('charts/q4_custom.png')
plt.close()

overall_rate = df['is_return'].mean() * 100
print(f'Q4: {return_rate.index[0]} had the highest return rate at {return_rate.iloc[0]:.1f}%, vs {overall_rate:.1f}% overall.')

print('--- Exercise 6: Multiple aggregations ---')
# .agg() gets the total and the count in one groupby, and avg order value comes from dividing them.
summary = df.groupby('region').agg(
    total_revenue=('revenue', 'sum'),
    order_count=('order_id', 'count')
).reset_index()
summary['avg_order_value'] = summary['total_revenue'] / summary['order_count']
print(summary)

most_orders = summary.loc[summary['order_count'].idxmax(), 'region']
best_avg = summary.loc[summary['avg_order_value'].idxmax(), 'region']
print(f'Most orders: {most_orders}')
print(f'Highest average order value: {best_avg}')
# Answer: South has the most orders (1465), but North has the highest average order value ($423.57). They are not the same region, because South wins on volume while North makes more money per order.