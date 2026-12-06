"""
ISM2411 Capstone — Arena Ticket Sales Analysis
Author: Samuel Soto
Date:   12/6/2026 

Business Questions:
  1. Do Season Members, Groups, and Single Game buyers prefer different sales channels?
  2. Are sports events (Hockey, Basketball) more reliant on last-minute purchases than other events?
  3. In which months does revenue peak for each event type, and by how much above that event type's average month?

AI Disclosure: I asked how to include percentages on the screen for my Business Question 1 chart, and how to color the sports bars green for Business Question 2. I also asked for it to touch up my PDF to look more organized and professional. 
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
# Reason: an order of 0 tickets has no revenue, so it is not a real sale
df = df[df["tickets"] > 0]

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
plt.savefig("charts/BQ1_channel_by_fan_type.png", dpi=150, bbox_inches="tight")
plt.show()

# The channel mix is nearly the same for all three fan types (website 36-38%, mobile app 29-33% of each group's orders), so marketing doesn't need a different channel strategy for each; the biggest gap is Season Members using the mobile app more (33.4%) than Groups (29.3%).

# ── 6. BUSINESS QUESTION 2: LAST-MINUTE BUYING ────────────────
# Question: Are sports events (Hockey, Basketball) more reliant on last-minute purchases
#           than other events?
# Definition: last-minute = bought 3 or fewer days before the event.
# Note: the 110 blank days_before_event values were filled with the median (9 days) in
#       cleaning, so they count as not last-minute.
# Chart: bar chart, because it compares one percentage across categories. Sports events are
#        colored green so the comparison stands out.
df["last_minute"] = df["days_before_event"] <= 3
last_minute_share = (df.groupby("event_type")["last_minute"].mean() * 100).sort_values(ascending=False)
print("\nLast-minute share by event type (%):")
print(last_minute_share.round(1))

# Compare the two groups directly
sports = ["Hockey", "Basketball"]
sports_pct = df[df["event_type"].isin(sports)]["last_minute"].mean() * 100
other_pct = df[~df["event_type"].isin(sports)]["last_minute"].mean() * 100
print(f"Sports events: {sports_pct:.1f}% | Other events: {other_pct:.1f}%")

# Green = sports events, gray = everything else
colors = ["#006747" if e in sports else "gray" for e in last_minute_share.index]

plt.figure(figsize=(10, 5))
bars = plt.bar(last_minute_share.index, last_minute_share.values, color=colors)
plt.bar_label(bars, fmt="%.1f%%", fontweight="bold")   # percentage on top of each bar
plt.title("Share of Orders Bought Within 3 Days of the Event")
plt.xlabel("Event Type (green = sports)")
plt.ylabel("Last-Minute Orders (%)")
plt.ylim(0, last_minute_share.max() * 1.15)            # leave room for the labels
plt.tight_layout()
plt.savefig("charts/BQ2_last_minute_by_event.png", dpi=150, bbox_inches="tight")
plt.show()

# Analysis: Sports events had slightly more last-minute orders (27.7%) than other events (25.4%), but the 2.3 point gap is small and Concerts (26.3%) fall in between, so event type barely changes how late fans buy. About three out of four orders for every event type come before the final 3 days, so one timing strategy works for all of them.

# ── 7. BUSINESS QUESTION 3: SEASONAL PATTERN BY EVENT TYPE ────
# Question: In which months does revenue peak for each event type, and by how much
#           above that event type's average month?
# Note: Months come from purchase_date, so this shows when fans buy tickets.
#       Sports run on a season that crosses the calendar year, so a first-half vs.
#       second-half comparison would mislead; peak months show the pattern directly.
# Chart: line chart with markers, because it shows each event type's pattern across months.

print("Years in data:", df["purchase_date"].dt.year.nunique()) 

monthly = df.groupby(["month", "event_type"])["revenue"].sum().unstack().reindex(range(1, 13))
print("\nMonthly revenue by event type:")
print(monthly.round(0))

# Note: .mean() skips NaN, so Basketball and Hockey are compared to their average in-season
# month; the other three event types use a full 12-month average.
avg_month = monthly.mean()
summary = pd.DataFrame({
    "peak_month": monthly.idxmax(),
    "peak_revenue": monthly.max().round(0),
    "pct_above_avg": ((monthly.max() - avg_month) / avg_month * 100).round(1)
})
print("\nPeak month for each event type:")
print(summary)

plt.figure(figsize=(10, 5))
for event in monthly.columns:
    plt.plot(monthly.index, monthly[event], marker="o", label=event)
plt.xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
plt.title("Monthly Revenue by Event Type")
plt.xlabel("Month Purchased")
plt.ylabel("Revenue ($)")
plt.legend(title="Event Type")
plt.tight_layout()
plt.savefig("charts/BQ3_event_type_trend.png", dpi=150, bbox_inches="tight")
plt.show()

# Analysis: Ticket revenue follows each event's season. Basketball and Hockey sell only from the fall through April and drop to zero in the offseason, so comparing the first half of the year to the second half would have mistaken the season cycle for a decline. Concerts are the most seasonal event type among those that sell year-round: revenue climbs from April ($100,652) to a June peak of $220,162, stays high through September, and then falls to $43,686 by December. This means the team's marketing and staffing for concerts should be heaviest from May to September, while sports promotion should be concentrated in the season months, with the preseason (September for Hockey) as the window to start selling. A limitation is that these months reflect when tickets were purchased, not when events took place, and I couldn't check whether the data covers more than one year.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")

# NOTE: After recording my video, I added df = df[df["tickets"] > 0] to remove 17 zero-ticket orders
# (they have $0 revenue). This changed a few order-count numbers slightly: the clean dataset is
# 4,768 rows (not 4,785 as said in the video), sports last-minute is 27.6% vs. 25.4% (a 2.2 point
# gap, not 2.3), and a few channel mix percentages moved by 0.1 to 0.4 points. All revenue
# numbers, including the Concert peak of $220,162 in June, are unchanged. The code and report
# have the final numbers.