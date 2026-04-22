#Perform Feature engineering
df_ft = df.copy() #copy the data for practise
#perform time features
df_ft["order_year"] = df_ft["order_date"].dt.year
df_ft["order_month"] = df_ft["order_date"].dt.month
df_ft["order_day"] = df_ft["order_date"].dt.day
df_ft["order_quarter"] = df_ft["order_date"].dt.quarter
df_ft["order_week_day"] = df_ft["order_date"].dt.weekday
df_ft["is_weekend"] = df_ft["order_week_day"].isin([5,6]).astype(int)
#perform seasons features
def seasons(month):
    if month in [12,1,2]:
        return "Winter"
    elif month in [3,4,5]:
        return "Spring"
    elif month in [6,7,8]:
        return "Summer"
    else:
        return "Fall"
df_ft["seasons"] = df_ft["order_month"].apply(seasons)
#flag holiday seasons
df_ft["is_holiday_season"] = df_ft["order_month"].isin([10,11]).astype(int)

#business metrics
df_ft["profit_margin"] = (df_ft["profit"] / df_ft["revenue"]).round(2)
df_ft["avg_unit_price"] = (df_ft["revenue"] / df_ft["quantity"]).round(2)

#Perform customer features stats
#group by customer id
customer_stats = df_ft.groupby("customer_id").agg({
    "revenue" : "sum",
    "order_id" : "count",
    "order_date" : ["min","max"]
}).round(2)
customer_stats.columns = ["total_revenue","order_count","first_order","last_order"]
customer_stats = customer_stats.reset_index()
#calculate avearge order value
customer_stats["avg_order_value"] = customer_stats["total_revenue"]/customer_stats["order_count"]
#Calculate the customer lifetime
customer_stats["customer_lifetime"] = (customer_stats["last_order"] - customer_stats["first_order"]).dt.days
#Merge features back to the dataframe
df_ft = df_ft.merge(
    customer_stats[["customer_id","total_revenue","order_count","first_order","last_order","avg_order_value","customer_lifetime"]],
    on="customer_id",
    how="left"
)

#customer segmentation
def customer_segmentation(rows):
    if rows["total_revenue"] >= GOLD_CUSTOMER_THRESHOLD:
        return "Gold"
    elif rows["total_revenue"] >= GOLD_CUSTOMER_THRESHOLD * 0.5:
        return "Silver"
    else:
        return "Bronze"
df_ft["customer_tier"] = df_ft.apply(customer_segmentation,axis=1)
#product stats
#group by product name
product_stats = df_ft.groupby("product_name").agg({
    "revenue":"sum",
    "quantity":"sum"
}).round(2)
product_stats.columns = ["total_revenue","total_quantities"]
product_stats = product_stats.reset_index()
#Rank products by revenue and quantity
product_stats["revenue_rank"] = product_stats["total_revenue"].rank(ascending=False)
product_stats["quantities_rank"] = product_stats["total_quantities"].rank(ascending=False)
#merge back to df
df_ft = df_ft.merge(
    product_stats[["product_name","total_revenue","total_quantities","revenue_rank","quantities_rank"]],
    on="product_name",
    how="left"
)
#Regional performance
regional_stats = df_ft.groupby("region").agg({
    "revenue":"sum",
    "profit_margin":"mean",
    "shipping_efficiency":"mean"
}).round(2)
regional_stats.columns = ["total_revenue","regional_avg_profit_margin","regional_avg_shipping_efficincy"]
regional_stats = regional_stats.reset_index()
#merge back to df_ft
df_ft = df_ft.merge(regional_stats,on="region",how="left")

#Time based rolling feature
#first sort by date
df_ft = df_ft.sort_values("order_date")
#group by order date
monthly_trend = df_ft.groupby(["order_year","order_month"]).agg({
    "revenue":"sum"
}).round(2)
monthly_trend.columns = ["total_revenue"]
monthly_trend = monthly_trend.reset_index()
#trend rolling feature
monthly_trend["avg_3m_revenue"] = monthly_trend["total_revenue"].rolling(3,min_periods=1).mean()
#percentage change
monthly_trend["revenue_growth"] = monthly_trend["total_revenue"].pct_change()*100
#merge back 
df_ft = df_ft.merge(
    monthly_trend[["order_year","order_month","avg_3m_revenue","revenue_growth"]],
    on=["order_year","order_month"],
    how="left"
)
#Flag high value order
df_ft["is_high_value_order"] = (df_ft["revenue"] > df_ft["revenue"].quantile(0.75)).astype(int)
#daily revenue
df_ft["daily_revenue"] = df_ft["revenue"]/np.maximum(df_ft["customer_lifetime"],1)

#flag risks
df_ft["high_risk_orders"] = (
    (df_ft["profit_margin"] < 10)|
    (df_ft["is_returned"] == True)|
    (df_ft["shipping_efficiency"] > 3)
).astype(int)
def save_features_data(df_ft, filename='featured_sales_data.csv'):
    """Save data with features"""
    file_path =os.path.join(r"C:\Users\ken\desktop",filename)
    
    df_ft.to_csv(file_path, index=False)
    print(f"✅ Featured data saved to {file_path}")
    return file_path
save_features_data(df_ft)