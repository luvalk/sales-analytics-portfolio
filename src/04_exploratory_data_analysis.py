#Exploratory data analysis
"""Creates Visualizations and discovers Insights"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from  plotly.subplots import make_subplots
import os
import warnings
warnings.filterwarnings('ignore')

#set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
#load the featured data
file_path = r"C:\Users\ken\desktop\featured_sales_data.csv"
df = pd.read_csv(file_path)

def create_summary_statistics(df):
    """Generate comprehensive summary statistics"""
    print("📊 Generating summary statistics...")
    
    summary = {
        'Time Period': f"{df['order_date'].min()} to {df['order_date'].max()}",
        'Total Records': f"{len(df):,}",
        'Total Revenue': f"${df['revenue'].sum():,.2f}",
        'Total Profit': f"${df['profit'].sum():,.2f}",
        'Average Profit Margin': f"{df['profit_margin'].mean():.1f}%",
        'Number of Countries': df['country'].nunique(),
        'Number of Products': df['product_name'].nunique(),
        'Total Customers': df['customer_id'].nunique(),
        'Return Rate': f"{(df['is_returned'].sum() / len(df) * 100):.1f}%",
        'Average Order Value': f"${df['revenue'].mean():.2f}"
    }
    
    return pd.DataFrame.from_dict(summary, orient='index', columns=['Value'])

def plot_revenue_trends(df):
    #monthly revenue trends
    monthly_revenue = df.groupby(["order_year","order_month"])["revenue"].sum().reset_index()
    monthly_revenue["date"] = pd.to_datetime(
        monthly_revenue["order_year"].astype(str) + "-" + 
        monthly_revenue["order_month"].astype(str).str.zfill(2) + "-01"
    )
    fig1, (ax1, ax2) = plt.subplots(2,1, figsize=(15,10))
     # Line plot
    ax1.plot(monthly_revenue['date'], monthly_revenue['revenue'], 
             marker='o', linewidth=2, markersize=6)
    ax1.set_title('Monthly Revenue Trend (2018-2023)', fontsize=16, fontweight='bold')
    ax1.set_xlabel('Date', fontsize=12)
    ax1.set_ylabel('Revenue ($)', fontsize=12)
    ax1.grid(True, alpha=0.3)
    ax1.tick_params(axis='x', rotation=45)
     # Year-over-year comparison
    yearly_revenue = df.groupby('order_year')['revenue'].sum().reset_index()
    yearly_growth = yearly_revenue['revenue'].pct_change() * 100
    
    bars = ax2.bar(yearly_revenue['order_year'].astype(str), yearly_revenue['revenue'])
    ax2.set_title('Yearly Revenue with Growth Rate', fontsize=16, fontweight='bold')
    ax2.set_xlabel('Year', fontsize=12)
    ax2.set_ylabel('Revenue ($)', fontsize=12)
     # Add growth rate labels
    for i, (bar, growth) in enumerate(zip(bars, yearly_growth)):
        height = bar.get_height()
        if not pd.isna(growth):
            ax2.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{growth:+.1f}%', ha='center', va='bottom', fontsize=10,
                    color='green' if growth > 0 else 'red')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'revenue_trends.png'), dpi=300, bbox_inches='tight')
    plt.show()
    return monthly_revenue, yearly_revenue

    
def plot_product_analysis(df):
    """Analyze product performance"""
    
    
    # Top 10 products by revenue
    top_products = df.groupby('product_name').agg({
        'revenue': 'sum',
        'profit': 'sum',
        'quantity': 'sum',
        'profit_margin': 'mean'
    }).round(2).nlargest(10, 'revenue')
    
    fig2, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(18, 12))
    
    # Revenue by product
    colors1 = plt.cm.viridis(np.linspace(0, 1, len(top_products)))
    ax1.barh(top_products.index, top_products['revenue'], color=colors1)
    ax1.set_title('Top 10 Products by Revenue', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Revenue ($)')
    ax1.invert_yaxis()
    
    # Profit margin by product
    colors2 = plt.cm.plasma(np.linspace(0, 1, len(top_products)))
    ax2.barh(top_products.index, top_products['profit_margin'], color=colors2)
    ax2.set_title('Profit Margin by Product', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Profit Margin (%)')
    ax2.axvline(x=20, color='red', linestyle='--', alpha=0.5, label='20% Threshold')
    ax2.legend()
    ax2.invert_yaxis()
    
    # Quantity sold
    colors3 = plt.cm.cool(np.linspace(0, 1, len(top_products)))
    ax3.barh(top_products.index, top_products['quantity'], color=colors3)
    ax3.set_title('Quantity Sold by Product', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Quantity')
    ax3.invert_yaxis()
    
    # Product category performance
    category_performance = df.groupby('product_category').agg({
        'revenue': 'sum',
        'profit_margin': 'mean'
    }).sort_values('revenue', ascending=False)
    
    colors4 = plt.cm.spring(np.linspace(0, 1, len(category_performance)))
    x = range(len(category_performance))
    width = 0.35
    
    ax4.bar(x, category_performance['revenue'], width, label='Revenue', color=colors4)
    ax4.set_xlabel('Product Category')
    ax4.set_ylabel('Revenue ($)', color='black')
    ax4.set_title('Revenue and Margin by Category', fontsize=14, fontweight='bold')
    ax4.set_xticks(x)
    ax4.set_xticklabels(category_performance.index, rotation=45, ha='right')
    
    ax4_twin = ax4.twinx()
    ax4_twin.plot(x, category_performance['profit_margin'], 'ro-', 
                  linewidth=2, markersize=8, label='Profit Margin')
    ax4_twin.set_ylabel('Profit Margin (%)', color='red')
    ax4_twin.tick_params(axis='y', labelcolor='red')
    
    # Combine legends
    lines1, labels1 = ax4.get_legend_handles_labels()
    lines2, labels2 = ax4_twin.get_legend_handles_labels()
    ax4.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'product_analysis.png'), dpi=300, bbox_inches='tight')
    plt.show()
    
    return top_products, category_performance


def plot_geographic_analysis(df):
    """Analyze geographic performance"""
   
    
    # Revenue by region
    region_performance = df.groupby('region').agg({
        'revenue': 'sum',
        'profit_margin': 'mean',
        'is_returned': 'mean',
        'shipping_efficiency': 'mean'
    }).round(2).sort_values('revenue', ascending=False)
    
    region_performance['return_rate'] = region_performance['is_returned'] * 100
    
    fig3, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # Revenue by region
    colors1 = plt.cm.viridis(np.linspace(0, 1, len(region_performance)))
    ax1.bar(region_performance.index, region_performance['revenue'], color=colors1)
    ax1.set_title('Revenue by Region', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Region')
    ax1.set_ylabel('Revenue ($)')
    ax1.tick_params(axis='x', rotation=45)
    
    # Profit margin by region
    colors2 = plt.cm.plasma(np.linspace(0, 0.8, len(region_performance)))
    bars = ax2.bar(region_performance.index, region_performance['profit_margin'], color=colors2)
    ax2.set_title('Profit Margin by Region', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Region')
    ax2.set_ylabel('Profit Margin (%)')
    ax2.axhline(y=20, color='red', linestyle='--', alpha=0.5, label='20% Target')
    ax2.legend()
    ax2.tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{height:.1f}%', ha='center', va='bottom', fontsize=9)
    
    # Return rate by region
    colors3 = plt.cm.RdYlGn_r(np.linspace(0, 1, len(region_performance)))
    ax3.bar(region_performance.index, region_performance['return_rate'], color=colors3)
    ax3.set_title('Return Rate by Region', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Region')
    ax3.set_ylabel('Return Rate (%)')
    ax3.axhline(y=10, color='red', linestyle='--', alpha=0.5, label='10% Alert Threshold')
    ax3.legend()
    ax3.tick_params(axis='x', rotation=45)
    
    # Shipping efficiency
    colors4 = plt.cm.coolwarm(np.linspace(0, 1, len(region_performance)))
    ax4.bar(region_performance.index, region_performance['shipping_efficiency'], color=colors4)
    ax4.set_title('Shipping Efficiency (Days Late)', fontsize=14, fontweight='bold')
    ax4.set_xlabel('Region')
    ax4.set_ylabel('Average Days Late')
    ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3)
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'geographic_analysis.png'), dpi=300, bbox_inches='tight')
    plt.show()


    # Interactive world map using plotly
    country_performance = df.groupby('country').agg({
        'revenue': 'sum',
        'profit_margin': 'mean'
    }).reset_index()
    
    fig_map = px.choropleth(
        country_performance,
        locations='country',
        locationmode='country names',
        color='revenue',
        hover_name='country',
        hover_data=['profit_margin'],
        title='Global Revenue Distribution',
        color_continuous_scale='Viridis',
        projection='natural earth'
    )
    
    fig_map.update_layout(
        title_font_size=20,
        geo=dict(
            showcoastlines=True,
            coastlinecolor="RebeccaPurple",
            showland=True,
            landcolor="LightGreen"
        )
    )
    
    fig_map.write_html(os.path.join(OUTPUT_DIR, 'global_revenue_map.html'))
    
    return region_performance


def plot_customer_analysis(df):
    """Analyze customer behavior"""
    print("👥 Creating customer analysis visualizations...")
    
    # Customer segmentation analysis
    customer_tier_stats = df.groupby('customer_tier').agg({
        'customer_id': 'nunique',
        'revenue': 'sum',
        'profit_margin': 'mean',
        'avg_order_value': 'mean',
        'order_count': 'mean'
    }).round(2)
    
    customer_tier_stats['revenue_per_customer'] = customer_tier_stats['revenue'] / customer_tier_stats['customer_id']
    
    fig4, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # Customer distribution by tier
    colors1 = ['gold', 'silver', '#CD7F32']  # Gold, Silver, Bronze
    wedges, texts, autotexts = ax1.pie(
        customer_tier_stats['customer_id'],
        labels=customer_tier_stats.index,
        autopct='%1.1f%%',
        colors=colors1,
        startangle=90,
        explode=(0.1, 0, 0)
    )
    ax1.set_title('Customer Distribution by Tier', fontsize=14, fontweight='bold')
    
    # Revenue by customer tier
    colors2 = plt.cm.YlOrBr(np.linspace(0.3, 0.9, 3))
    bars = ax2.bar(customer_tier_stats.index, customer_tier_stats['revenue'], color=colors2)
    ax2.set_title('Revenue by Customer Tier', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Customer Tier')
    ax2.set_ylabel('Revenue ($)')
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'${height:,.0f}', ha='center', va='bottom', fontsize=10)
    
    # Average order value by tier
    colors3 = plt.cm.PuBu(np.linspace(0.5, 0.9, 3))
    ax3.bar(customer_tier_stats.index, customer_tier_stats['avg_order_value'], color=colors3)
    ax3.set_title('Average Order Value by Tier', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Customer Tier')
    ax3.set_ylabel('Average Order Value ($)')
    
    # Customer segment analysis
    segment_performance = df.groupby('customer_segment').agg({
        'revenue': 'sum',
        'profit_margin': 'mean'
    }).sort_values('revenue', ascending=False)
    
    colors4 = plt.cm.Set2(np.linspace(0, 1, len(segment_performance)))
    x = range(len(segment_performance))
    
    ax4.bar(x, segment_performance['revenue'], color=colors4)
    ax4.set_title('Revenue by Customer Segment', fontsize=14, fontweight='bold')
    ax4.set_xlabel('Customer Segment')
    ax4.set_ylabel('Revenue ($)')
    ax4.set_xticks(x)
    ax4.set_xticklabels(segment_performance.index, rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'customer_analysis.png'), dpi=300, bbox_inches='tight')
    plt.show()
    
    return customer_tier_stats, segment_performance

def create_interactive_dashboard(df):
    """Create interactive Plotly dashboard"""
    print("🎨 Creating interactive dashboard...")
    
    # Create subplots
    fig = make_subplots(
        rows=3, cols=3,
        subplot_titles=(
            'Monthly Revenue Trend', 'Top 10 Products', 'Revenue by Region',
            'Profit Margin by Region', 'Customer Tier Revenue', 'Return Rate Analysis',
            'Shipping Efficiency', 'Product Category Performance', 'Seasonal Trends'
        ),
        specs=[
            [{'type': 'scatter'}, {'type': 'bar'}, {'type': 'bar'}],
            [{'type': 'bar'}, {'type': 'pie'}, {'type': 'bar'}],
            [{'type': 'bar'}, {'type': 'bar'}, {'type': 'scatter'}]
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )
    
    # 1. Monthly Revenue Trend
    monthly_revenue = df.groupby(['order_year', 'order_month'])['revenue'].sum().reset_index()
    monthly_revenue['date'] = pd.to_datetime(
        monthly_revenue['order_year'].astype(str) + '-' + 
        monthly_revenue['order_month'].astype(str).str.zfill(2) + '-01'
    )
    
    fig.add_trace(
        go.Scatter(
            x=monthly_revenue['date'],
            y=monthly_revenue['revenue'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color='royalblue', width=3),
            marker=dict(size=6)
        ),
        row=1, col=1
    )
    
    # 2. Top 10 Products
    top_products = df.groupby('product_name')['revenue'].sum().nlargest(10).reset_index()
    
    fig.add_trace(
        go.Bar(
            x=top_products['revenue'],
            y=top_products['product_name'],
            orientation='h',
            marker=dict(color='crimson'),
            name='Top Products'
        ),
        row=1, col=2
    )
    
    # 3. Revenue by Region
    region_revenue = df.groupby('region')['revenue'].sum().reset_index()
    
    fig.add_trace(
        go.Bar(
            x=region_revenue['region'],
            y=region_revenue['revenue'],
            marker=dict(color='darkgreen'),
            name='Region Revenue'
        ),
        row=1, col=3
    )
    
    # 4. Profit Margin by Region
    region_margin = df.groupby('region')['profit_margin'].mean().reset_index()
    
    fig.add_trace(
        go.Bar(
            x=region_margin['region'],
            y=region_margin['profit_margin'],
            marker=dict(
                color=region_margin['profit_margin'],
                colorscale='RdYlGn',
                showscale=True,
                colorbar=dict(title="Margin %")
            ),
            name='Profit Margin'
        ),
        row=2, col=1
    )
    
    # 5. Customer Tier Revenue
    tier_revenue = df.groupby('customer_tier')['revenue'].sum().reset_index()
    
    fig.add_trace(
        go.Pie(
            labels=tier_revenue['customer_tier'],
            values=tier_revenue['revenue'],
            hole=0.4,
            marker=dict(colors=['gold', 'silver', '#CD7F32']),
            name='Tier Revenue'
        ),
        row=2, col=2
    )
    
    # 6. Return Rate Analysis
    return_rates = df.groupby('country')['is_returned'].mean().nlargest(10).reset_index()
    
    fig.add_trace(
        go.Bar(
            x=return_rates['country'],
            y=return_rates['is_returned'] * 100,
            marker=dict(
                color=return_rates['is_returned'] * 100,
                colorscale='Reds',
                showscale=True
            ),
            name='Return Rate'
        ),
        row=2, col=3
    )
    
    # Update layout
    fig.update_layout(
        title_text='Global Electronics Sales Dashboard',
        title_font_size=24,
        title_x=0.5,
        showlegend=False,
        height=1000,
        template='plotly_white'
    )
    
    # Update axes labels
    fig.update_xaxes(title_text="Date", row=1, col=1)
    fig.update_yaxes(title_text="Revenue ($)", row=1, col=1)
    fig.update_xaxes(title_text="Revenue ($)", row=1, col=2)
    fig.update_yaxes(title_text="Product", row=1, col=2)
    fig.update_xaxes(title_text="Region", row=1, col=3)
    fig.update_yaxes(title_text="Revenue ($)", row=1, col=3)
    fig.update_xaxes(title_text="Region", row=2, col=1)
    fig.update_yaxes(title_text="Profit Margin (%)", row=2, col=1)
    fig.update_xaxes(title_text="Country", row=2, col=3)
    fig.update_yaxes(title_text="Return Rate (%)", row=2, col=3)
    
    # Save interactive dashboard
    fig.write_html(os.path.join(OUTPUT_DIR, 'interactive_dashboard.html'))
    print(f"✅ Interactive dashboard saved to {OUTPUT_DIR}interactive_dashboard.html")
    
    return fig


def generate_insights_report(df, summary_stats, top_products, region_performance, 
                            customer_tier_stats, segment_performance):
    """Generate comprehensive insights report"""
    print("\n" + "="*60)
    print("📋 GENERATING BUSINESS INSIGHTS REPORT")
    print("="*60)
    
    insights = []
    
    # 1. Overall Performance
    total_revenue = df['revenue'].sum()
    total_profit = df['profit'].sum()
    avg_margin = df['profit_margin'].mean()
    
    insights.append("🎯 **OVERALL PERFORMANCE**")
    insights.append(f"   • Total Revenue: ${total_revenue:,.2f}")
    insights.append(f"   • Total Profit: ${total_profit:,.2f}")
    insights.append(f"   • Average Profit Margin: {avg_margin:.1f}%")
    insights.append(f"   • Customer Base: {df['customer_id'].nunique():,} unique customers")
    
    # 2. Top Products Insights
    insights.append("\n📦 **PRODUCT PERFORMANCE**")
    
    # Best performing product
    best_product = top_products.iloc[0]
    insights.append(f"   • **Star Product**: {best_product.name}")
    insights.append(f"     - Revenue: ${best_product['revenue']:,.2f}")
    insights.append(f"     - Profit Margin: {best_product['profit_margin']:.1f}%")
    
    # Most profitable product
    most_profitable = df.groupby('product_name')['profit_margin'].mean().idxmax()
    profitable_margin = df.groupby('product_name')['profit_margin'].mean().max()
    insights.append(f"   • **Most Profitable**: {most_profitable} ({profitable_margin:.1f}% margin)")
    
    # 3. Geographic Insights
    insights.append("\n🌍 **GEOGRAPHIC INSIGHTS**")
    
    # Top region by revenue
    top_region = region_performance.iloc[0]
    insights.append(f"   • **Top Region**: {top_region.name}")
    insights.append(f"     - Revenue: ${top_region['revenue']:,.2f}")
    insights.append(f"     - Profit Margin: {top_region['profit_margin']:.1f}%")
    
    # Region with highest return rate
    high_return_region = region_performance['return_rate'].idxmax()
    high_return_rate = region_performance['return_rate'].max()
    if high_return_rate > 10:
        insights.append(f"   • ⚠️ **Alert**: {high_return_region} has {high_return_rate:.1f}% return rate")
    
    # 4. Customer Insights
    insights.append("\n👥 **CUSTOMER INSIGHTS**")
    
    # Gold customer impact
    gold_customers = customer_tier_stats.loc['Gold', 'customer_id']
    gold_revenue = customer_tier_stats.loc['Gold', 'revenue']
    gold_percentage = (gold_revenue / total_revenue) * 100
    
    insights.append(f"   • **Gold Customers** ({gold_customers:,} customers):")
    insights.append(f"     - Generate {gold_percentage:.1f}% of total revenue")
    insights.append(f"     - Average order value: ${customer_tier_stats.loc['Gold', 'avg_order_value']:,.2f}")
    
    # Most valuable segment
    top_segment = segment_performance.iloc[0]
    insights.append(f"   • **Top Segment**: {top_segment.name}")
    insights.append(f"     - Revenue: ${top_segment['revenue']:,.2f}")
    insights.append(f"     - Profit Margin: {top_segment['profit_margin']:.1f}%")
    
    # 5. Seasonal Trends
    insights.append("\n📅 **SEASONAL TRENDS**")
    
    seasonal_revenue = df.groupby('seasons')['revenue'].sum().sort_values(ascending=False)
    for season, revenue in seasonal_revenue.items():
        percentage = (revenue / total_revenue) * 100
        insights.append(f"   • {season}: ${revenue:,.2f} ({percentage:.1f}%)")
    
    # 6. Recommendations
    insights.append("\n💡 **STRATEGIC RECOMMENDATIONS**")
    insights.append("   1. **Double down on top products**: Focus marketing on star performers")
    insights.append("   2. **Optimize regional strategies**: Address high return regions")
    insights.append("   3. **Gold customer retention**: Enhance loyalty programs for top 10%")
    insights.append("   4. **Seasonal planning**: Allocate resources based on peak seasons")
    insights.append("   5. **Product bundling**: Combine high-margin accessories with core products")
    
    # Write insights to file
    insights_file = os.path.join(OUTPUT_DIR, 'business_insights.txt')
    with open(insights_file, 'w',encoding='utf-8') as f:
        f.write('\n'.join(insights))
    
    # Print insights
    print('\n'.join(insights))
    print(f"\n✅ Complete insights report saved to {insights_file}")
    
    return insights

def main():
    summary_stats = create_summary_statistics(df)
    summary_stats.to_csv(os.path.join(OUTPUT_DIR, 'summary_statistics.csv'))
      # Create visualizations
    monthly_revenue, yearly_revenue = plot_revenue_trends(df)
    top_products, category_performance = plot_product_analysis(df)
    region_performance = plot_geographic_analysis(df)
    customer_tier_stats, segment_performance = plot_customer_analysis(df)
    
    # Create interactive dashboard
    dashboard = create_interactive_dashboard(df)
    
    # Generate insights report
    insights = generate_insights_report(
        df, summary_stats, top_products, region_performance,
        customer_tier_stats, segment_performance
    )
    
    print("\n" + "="*60)
    print("✅ EXPLORATORY ANALYSIS COMPLETE!")
    print("="*60)
    print(f"\n📁 Output files saved to: {OUTPUT_DIR}")
    print("   1. summary_statistics.csv")
    print("   2. revenue_trends.png")
    print("   3. product_analysis.png")
    print("   4. geographic_analysis.png")
    print("   5. customer_analysis.png")
    print("   6. global_revenue_map.html (interactive)")
    print("   7. interactive_dashboard.html (full dashboard)")
    print("   8. business_insights.txt")
    
    return df

if __name__ == "__main__":
    main()