"""
Project configuration
"""
import os
from pathlib import pathlib

#prject path
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"

#create directories if they dont exist
for dir_path in [DATA_DIR,OUTPUT_DIR,DASHBOARD_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

START_DATE = "2018-01-01"
END_DATE = "2023-12-31"

#Business rules
PROFIT_MARGIN_THRESHOLD = 20
HIGH_RETURN_THRESHOLD = 10
GOLD_CUSTOMER_THRESHOLD = 1000

#Files names
RAW_DATA_FILES = "global_sales_data.csv"
CLEANED_DATA_FILE = "cleaned_data.csv"
FEATURED_DATA = "Featured_data.csv"