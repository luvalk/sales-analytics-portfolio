import pandas as pd
import numpy as np

#load the dataset
file_path =r"C:\Users\ken\desktop\global_sales_data (2).csv"
df = pd.read_csv(file_path)
# A quick peek into the dataset
df.head()
df.info() #prints the data info
df.describe()
#drop unused columns
df = df.drop("year", axis=1)
#check and drop null values
df.isnull().sum()
df = df.dropna()
#check and remove duplicated values
df.duplicated().sum()
df = df.drop_duplicates()
df.dtypes # checks the datatypes
#convert the dates to datetime values
df["order_date"] = pd.to_datetime(df["order_date"])
df.dtypes


def save_cleaned_data(df, file_name='cleaned_sales_data.csv'):
    """Save cleaned data"""
    
    file_path = os.path.join(r"C:\Users\ken\desktop", file_name)
    df.to_csv(file_path, index=False)
    print(f"✅ Cleaned data saved to {file_path}")
    return file_path
save_cleaned_data(df)