def prepare_dashboard_data(df):
    """
    Create aggregated datasets optimized for dashboard performance
    """
   
    
    # 1. Time-based aggregations (for time series charts)
    time_aggregations = []
    
    # Daily level (for detailed analysis)
    daily_sales = df.groupby('order_date').agg({
        'revenue': 'sum',
        'profit': 'sum',
        'quantity': 'sum',
        'order_id': 'count'
    }).reset_index()
    daily_sales['profit_margin'] = (daily_sales['profit'] / daily_sales['revenue'] * 100).round(2)
    daily_sales.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_daily_sales.csv'), index=False)
    time_aggregations.append('Daily')
    
    # Monthly level (for trend analysis)
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['year_month'] = df['order_date'].dt.strftime('%Y-%m')
    monthly_sales = df.groupby(['year_month', 'order_year', 'order_month']).agg({
        'revenue': 'sum',
        'profit': 'sum',
        'quantity': 'sum',
        'order_id': 'count',
        'customer_id': 'nunique'
    }).reset_index()
    monthly_sales['profit_margin'] = (monthly_sales['profit'] / monthly_sales['revenue'] * 100).round(2)
    monthly_sales['revenue_growth'] = monthly_sales['revenue'].pct_change() * 100
    monthly_sales.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_monthly_sales.csv'), index=False)
    time_aggregations.append('Monthly')
    
    # Quarterly level (for executive reporting)
    quarterly_sales = df.groupby(['order_year', 'order_quarter']).agg({
        'revenue': 'sum',
        'profit': 'sum',
        'quantity': 'sum'
    }).reset_index()
    quarterly_sales['profit_margin'] = (quarterly_sales['profit'] / quarterly_sales['revenue'] * 100).round(2)
    quarterly_sales.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_quarterly_sales.csv'), index=False)
    time_aggregations.append('Quarterly')
    
    # 2. Product performance aggregations
    product_performance = df.groupby(['product_category', 'product_name']).agg({
        'revenue': ['sum', 'mean', 'count'],
        'profit': 'sum',
        'profit_margin': 'mean',
        'quantity': 'sum',
        'is_returned': 'mean'
    }).round(2)
    
    product_performance.columns = ['total_revenue', 'avg_revenue', 'order_count',
                                   'total_profit', 'avg_profit_margin', 
                                   'total_quantity', 'return_rate']
    
    product_performance = product_performance.reset_index()
    product_performance['return_rate'] = product_performance['return_rate'] * 100
    
    # Add rankings
    product_performance['revenue_rank'] = product_performance.groupby('product_category')['total_revenue'].rank(ascending=False)
    product_performance['profit_rank'] = product_performance.groupby('product_category')['total_profit'].rank(ascending=False)
    
    product_performance.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_product_performance.csv'), index=False)
    
    # 3. Geographic aggregations
    geographic_performance = df.groupby(['region', 'country']).agg({
        'revenue': 'sum',
        'profit': 'sum',
        'profit_margin': 'mean',
        'order_id': 'count',
        'customer_id': 'nunique',
        'is_returned': 'mean',
        'shipping_efficiency': 'mean',
        'avg_order_value': 'mean'
    }).round(2).reset_index()
    
    geographic_performance.columns = ['region', 'country', 'revenue', 'profit', 
                                      'profit_margin', 'order_count', 'customer_count',
                                      'return_rate', 'avg_shipping_delay', 'avg_order_value']
    
    geographic_performance['return_rate'] = geographic_performance['return_rate'] * 100
    
    geographic_performance.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_geographic_performance.csv'), index=False)
    
    # 4. Customer segment aggregations
    customer_analysis = df.groupby(['customer_tier', 'customer_segment']).agg({
        'customer_id': 'nunique',
        'revenue': 'sum',
        'profit': 'sum',
        'order_count': 'sum',
        'avg_order_value': 'mean',
        'profit_margin': 'mean'
    }).round(2).reset_index()
    
    customer_analysis.columns = ['customer_tier', 'customer_segment', 'customer_count',
                                 'total_revenue', 'total_profit', 'total_orders',
                                 'avg_order_value', 'avg_profit_margin']
    
    customer_analysis['revenue_per_customer'] = (customer_analysis['total_revenue'] / customer_analysis['customer_count']).round(2)
    
    customer_analysis.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_customer_analysis.csv'), index=False)
    
    # 5. KPI summary table (for executive dashboard)
    kpi_summary = pd.DataFrame({
        'KPI': [
            'Total Revenue',
            'Total Profit',
            'Average Profit Margin',
            'Total Orders',
            'Total Customers',
            'Average Order Value',
            'Return Rate',
            'Customer Acquisition Cost',
            'Customer Lifetime Value',
            'Repeat Purchase Rate'
        ],
        'Value': [
            f"${df['revenue'].sum():,.0f}",
            f"${df['profit'].sum():,.0f}",
            f"{df['profit_margin'].mean():.1f}%",
            f"{df['order_id'].nunique():,.0f}",
            f"{df['customer_id'].nunique():,.0f}",
            f"${df['revenue'].mean():,.0f}",
            f"{(df['is_returned'].sum() / len(df) * 100):.1f}%",
            f"${(df['revenue'].sum() * 0.1 / df['customer_id'].nunique()):.0f}",  # Simulated CAC
            f"${(df.groupby('customer_id')['revenue'].sum().mean() * 3):.0f}",  # Simulated LTV
            f"{(df.groupby('customer_id')['order_id'].count() > 1).sum() / df['customer_id'].nunique() * 100:.1f}%"
        ],
        'Target': [
            '$10,000,000',
            '$2,000,000',
            '20%',
            '50,000',
            '25,000',
            '$250',
            '<5%',
            '$150',
            '$1,200',
            '30%'
        ],
        'Status': [
            '✅ Exceeded' if df['revenue'].sum() > 10000000 else '⚠️ Below Target',
            '✅ Exceeded' if df['profit'].sum() > 2000000 else '⚠️ Below Target',
            '✅ Met' if df['profit_margin'].mean() >= 20 else '⚠️ Below Target',
            '✅ Exceeded' if df['order_id'].nunique() > 50000 else '⚠️ Below Target',
            '✅ Exceeded' if df['customer_id'].nunique() > 25000 else '⚠️ Below Target',
            '✅ Exceeded' if df['revenue'].mean() > 250 else '⚠️ Below Target',
            '⚠️ Above Target' if (df['is_returned'].sum() / len(df) * 100) > 5 else '✅ Good',
            '✅ Good' if (df['revenue'].sum() * 0.1 / df['customer_id'].nunique()) < 150 else '⚠️ High',
            '✅ Good' if (df.groupby('customer_id')['revenue'].sum().mean() * 3) > 1200 else '⚠️ Low',
            '✅ Good' if (df.groupby('customer_id')['order_id'].count() > 1).sum() / df['customer_id'].nunique() * 100 > 30 else '⚠️ Low'
        ]
    })
    
    
    
    # 6. Create a date dimension table (for time intelligence in Power BI)
    date_range = pd.date_range(start=df['order_date'].min(), end=df['order_date'].max(), freq='D')
    date_dimension = pd.DataFrame({'Date': date_range})
    
    date_dimension['Year'] = date_dimension['Date'].dt.year
    date_dimension['Quarter'] = date_dimension['Date'].dt.quarter
    date_dimension['Month'] = date_dimension['Date'].dt.month
    date_dimension['MonthName'] = date_dimension['Date'].dt.strftime('%B')
    date_dimension['Week'] = date_dimension['Date'].dt.isocalendar().week
    date_dimension['DayOfWeek'] = date_dimension['Date'].dt.dayofweek
    date_dimension['DayName'] = date_dimension['Date'].dt.strftime('%A')
    date_dimension['IsWeekend'] = date_dimension['DayOfWeek'].isin([5, 6]).astype(int)
    date_dimension['IsHolidayMonth'] = date_dimension['Month'].isin([11, 12]).astype(int)  # Nov-Dec
    
    
    
    # 7. Create a product dimension table
    product_dimension = df[['product_category', 'product_name']].drop_duplicates()
    product_dimension['product_id'] = range(1, len(product_dimension) + 1)
    
    # Add product attributes (simulated)
    product_types = ['Electronics', 'Accessories', 'Home Appliances', 'Computing']
    product_dimension['product_type'] = np.random.choice(product_types, len(product_dimension))
    product_dimension['launch_year'] = np.random.randint(2016, 2023, len(product_dimension))
    
    product_dimension.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_product_dimension.csv'), index=False)
    
    # 8. Create a flattened fact table for direct querying
    fact_table = df[[
        'order_id', 'order_date', 'customer_id', 'country', 'region',
        'product_category', 'product_name', 'quantity', 'unit_price',
        'revenue', 'profit', 'profit_margin', 'customer_tier',
        'customer_segment', 'is_returned', 'shipping_efficiency',
        'avg_order_value', 'total_revenue', 'order_count'
    ]].copy()
    
    fact_table.to_csv(os.path.join(OUTPUT_DIR, 'dashboard_fact_table.csv'), index=False)
    
    print(f"✅ Created {len(time_aggregations)} time aggregations")
    print(f"✅ Created product performance dataset with {len(product_performance)} products")
    print(f"✅ Created geographic dataset with {len(geographic_performance)} countries")
    print(f"✅ Created customer analysis with {len(customer_analysis)} segments")
    print(f"✅ Created KPI summary with {len(kpi_summary)} metrics")
    print(f"✅ Created date dimension with {len(date_dimension)} days")
    print(f"✅ Created product dimension with {len(product_dimension)} products")
    print(f"✅ Created fact table with {len(fact_table):,} records")
    
    return {
        'daily_sales': daily_sales,
        'monthly_sales': monthly_sales,
        'product_performance': product_performance,
        'geographic_performance': geographic_performance,
        'customer_analysis': customer_analysis,
        'kpi_summary': kpi_summary,
        'date_dimension': date_dimension,
        'product_dimension': product_dimension,
        'fact_table': fact_table
    }



def generate_dashboard_report(datasets):
    """Generate a comprehensive dashboard implementation report"""
    
    report = []
    report.append("# Dashboard Implementation Report")
    
    report.append("")
    
    report.append("## Dataset Summary")
    report.append("| Dataset | Rows | Columns | Size (approx) |")
    report.append("|---------|------|---------|---------------|")
    
    total_size = 0
    for name, data in datasets.items():
        rows = len(data)
        cols = len(data.columns)
        size_mb = (data.memory_usage(deep=True).sum() / 1024 / 1024)
        total_size += size_mb
        report.append(f"| {name} | {rows:,} | {cols} | {size_mb:.1f} MB |")
    
    report.append(f"| **Total** | **{sum(len(d) for d in datasets.values()):,}** | **-** | **{total_size:.1f} MB** |")
    report.append("")
    
    report.append("## Recommended Visualizations")
    report.append("")
    report.append("### 1. Executive Dashboard")
    report.append("- KPI Cards: Revenue, Profit, Margin, Orders, Customers")
    report.append("- Revenue Trend Line Chart (Monthly)")
    report.append("- Geographic Heat Map")
    report.append("- Top 10 Products Bar Chart")
    report.append("- Customer Tier Donut Chart")
    report.append("")
    
    report.append("### 2. Product Analysis Dashboard")
    report.append("- BCG Matrix: Revenue Growth vs Market Share")
    report.append("- Product Category Performance")
    report.append("- Margin Analysis by Product")
    report.append("- Return Rate Analysis")
    report.append("- Seasonality Trends")
    report.append("")
    
    report.append("### 3. Customer Insights Dashboard")
    report.append("- Customer Lifetime Value Distribution")
    report.append("- Segmentation Analysis")
    report.append("- Repeat Purchase Rate")
    report.append("- Customer Acquisition Cost vs Lifetime Value")
    report.append("- Churn Risk Analysis")
    report.append("")
    
    report.append("### 4. Geographic Dashboard")
    report.append("- Interactive World Map")
    report.append("- Regional Performance Comparison")
    report.append("- Shipping Efficiency Metrics")
    report.append("- Return Rate Heat Map")
    report.append("- Market Opportunity Analysis")
    report.append("")
    
    report.append("## Performance Optimizations")
    report.append("1. Use aggregated tables for dashboard visuals")
    report.append("2. Implement row-level security for regional managers")
    report.append("3. Schedule daily refreshes during off-peak hours")
    report.append("4. Use DirectQuery for real-time data requirements")
    report.append("5. Implement query folding in Power Query")
    
   
    
   

def main():
    """Main function"""
  
    
    # Load featured data
    from 04_exploratory_analysis import load_featured_data
    df = load_featured_data()
    
    # Create dashboard datasets
    datasets = prepare_dashboard_data(df)
    
    # Create Power BI connection files
    create_powerbi_connection_files()
    
    # Generate implementation report
    generate_dashboard_report(datasets)
    
  
    
    return datasets

if __name__ == "__main__":
    main()
