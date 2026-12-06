"""
ISM2411 Capstone — Arena Ticket Sales Analysis
Author: Samuel Soto
Date:   12/6/2026 

Business Questions:
  1. [Your question 1]
  2. [Your question 2]
  3. [Your question 3]

AI Disclosure: [What, if anything, you used AI for]
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_ticket_sales.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# # 1. Ticket Price is text: remove symbols/commas and convert to a number.
# 2. Purchase Date is text with 36 blanks: convert to datetime, decide how to handle the blanks.
# 3. Sales Channel has 103 missing values: fill with "Unknown" or drop.
# 4. Days Before Event has 110 missing values and a max of 149: check the outliers, decide how to handle the blanks.
# 5. Text categories (Event Type, Seat Section, Sales Channel, Fan Type): check value_counts for typos and inconsistent capitalization.
# 6. Check Order ID for duplicates and Tickets for zero or negative values.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Reason: cannot attribute revenue without a purchase date
df = df.dropna(subset=["purchase_date"])
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")

df["ticket_price"] = df["ticket_price"].str.replace("$", "", regex=False)
df["ticket_price"] = df["ticket_price"].str.replace(",", "", regex=False).astype(float)

# Reason: [only keep this if you find negative prices, see check 1 below]
df = df[df["ticket_price"] >= 0]

# Reason: [only keep this if you find a placeholder in tickets, see check 2 below]
df = df[df["tickets"] != 9999]

df["sales_channel"] = df["sales_channel"].fillna("Unknown")
df["days_before_event"] = df["days_before_event"].fillna(df["days_before_event"].median())

for col in ["event_type", "seat_section", "sales_channel", "fan_type"]:
    df[col] = df[col].str.strip().str.title()
# add .replace({...}) fixes here once value_counts shows the misspellings

df = df.drop_duplicates()
print("Clean shape:", df.shape)
