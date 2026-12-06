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

pd.set_option("display.max_columns", None)   # show every column
pd.set_option("display.width", 200)          # don't wrap or cut the table
pd.set_option("display.max_rows", None)    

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

df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce", format="mixed")
# Reason: cannot attribute revenue without a valid purchase date
df = df.dropna(subset=["purchase_date"])

df["ticket_price"] = df["ticket_price"].str.replace("$", "", regex=False)
df["ticket_price"] = df["ticket_price"].str.replace(",", "", regex=False).astype(float)

# Reason: [use the reason from your card for the negative prices]
df = df[df["ticket_price"] >= 0]

# Reason: 9999 tickets is a placeholder someone typed, not a real order
df = df[df["tickets"] != 9999]

# Reason: only ~2% missing, so "Unknown" keeps the rows without guessing a channel.
df["sales_channel"] = df["sales_channel"].fillna("Unknown")
# Reason: ~2% missing, and the median is not pulled up by the long tail (max 149).
df["days_before_event"] = df["days_before_event"].fillna(df["days_before_event"].median())

for col in ["event_type", "seat_section", "sales_channel", "fan_type"]:
    df[col] = df[col].str.strip().str.title()
df["event_type"] = df["event_type"].replace({"Concrt": "Concert", "Family  Show": "Family Show"})

df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["ticket_price"] * df["tickets"]  # ticket_price is per ticket (average ranges from $52 in Upper Bowl to $438 in Suite), so revenue = ticket_price * tickets.
df["month"] = df["purchase_date"].dt.month
df["quarter"] = df["purchase_date"].dt.quarter


# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by event type:")
print(df.groupby("event_type")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1: CHANNEL MIX BY FAN TYPE ───────────
# Question: Do Season Members, Groups, and Single Game buyers prefer different sales channels?
# Chart: stacked bar, because each bar is one fan type split into parts that add up to 100%,
#        so the channel mix of each group can be compared directly.
channel_mix = pd.crosstab(df["fan_type"], df["sales_channel"], normalize="index") * 100
print("\nSales channel mix by fan type (% of orders):")
print(channel_mix.round(1))

ax = channel_mix.plot(kind="bar", stacked=True, figsize=(10, 6))

# Write each segment's percentage in the middle of that segment
# (segments under 3% are left blank so the labels don't crowd)
for container in ax.containers:
    ax.bar_label(container,
                 labels=[f"{v:.1f}%" if v >= 3 else "" for v in container.datavalues],
                 label_type="center", fontsize=9, color="white", fontweight="bold")

plt.title("Sales Channel Mix by Fan Type")
plt.xlabel("Fan Type")
plt.ylabel("Share of Orders (%)")
plt.xticks(rotation=0)
plt.legend(title="Sales Channel", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("charts/BQ1_channel_by_fan_type.png", dpi=150)
plt.show()
