"""
Local Food Wastage Management System
Exploratory Data Analysis (EDA)
--------------------------------------------------------------------------
What this script does, in order:
  1. Loads the 4 raw CSV files
  2. Cleans / validates them (types, nulls, duplicates, date parsing)
  3. Prints descriptive statistics to the console
  4. Generates 10 charts into ./eda_outputs/
  5. Writes a plain-text summary of key findings to ./eda_outputs/eda_summary.txt

Run from the project's `python/` folder:
    python eda.py

Requires: pandas, matplotlib, seaborn  (pip install pandas matplotlib seaborn)
--------------------------------------------------------------------------
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --------------------------------------------------------------------------
# 0. SETUP
# --------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "streamlit")

OUT_DIR = os.path.join(BASE_DIR, "eda_outputs")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
PALETTE = "viridis"
plt.rcParams["figure.dpi"] = 120

summary_lines = []


def log(line=""):
    """Print to console AND remember the line for the summary file."""
    print(line)
    summary_lines.append(line)


def savefig(name):
    path = os.path.join(OUT_DIR, name)
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  -> saved {name}")


# --------------------------------------------------------------------------
# 1. LOAD
# --------------------------------------------------------------------------
log("=" * 70)
log("STEP 1: LOAD RAW DATA")
log("=" * 70)

providers = pd.read_csv(os.path.join(DATA_DIR, "providers_data.csv"))
receivers = pd.read_csv(os.path.join(DATA_DIR, "receivers_data.csv"))
food = pd.read_csv(os.path.join(DATA_DIR, "food_listings_data.csv"))
claims = pd.read_csv(os.path.join(DATA_DIR, "claims_data.csv"))

for name, df in [("Providers", providers), ("Receivers", receivers),
                  ("Food_Listings", food), ("Claims", claims)]:
    log(f"{name}: {df.shape[0]} rows, {df.shape[1]} columns")

# --------------------------------------------------------------------------
# 2. CLEAN / VALIDATE
# --------------------------------------------------------------------------
log("")
log("=" * 70)
log("STEP 2: DATA CLEANING & VALIDATION")
log("=" * 70)

# 2a. Null checks
for name, df in [("Providers", providers), ("Receivers", receivers),
                  ("Food_Listings", food), ("Claims", claims)]:
    nulls = df.isnull().sum().sum()
    log(f"{name}: {nulls} total null values")

# 2b. Duplicate row / duplicate key checks
log(f"Providers duplicate Provider_ID: {providers['Provider_ID'].duplicated().sum()}")
log(f"Receivers duplicate Receiver_ID: {receivers['Receiver_ID'].duplicated().sum()}")
log(f"Food_Listings duplicate Food_ID: {food['Food_ID'].duplicated().sum()}")
log(f"Claims duplicate Claim_ID: {claims['Claim_ID'].duplicated().sum()}")

# 2c. Parse dates
food["Expiry_Date"] = pd.to_datetime(food["Expiry_Date"])
claims["Timestamp"] = pd.to_datetime(claims["Timestamp"])

# 2d. Referential integrity checks (orphan foreign keys)
orphan_food_provider = food[~food["Provider_ID"].isin(providers["Provider_ID"])]
orphan_claims_food = claims[~claims["Food_ID"].isin(food["Food_ID"])]
orphan_claims_receiver = claims[~claims["Receiver_ID"].isin(receivers["Receiver_ID"])]
log(f"Food_Listings rows with unknown Provider_ID: {len(orphan_food_provider)}")
log(f"Claims rows with unknown Food_ID: {len(orphan_claims_food)}")
log(f"Claims rows with unknown Receiver_ID: {len(orphan_claims_receiver)}")

# 2e. Negative / zero quantity check
bad_qty = food[food["Quantity"] <= 0]
log(f"Food_Listings rows with Quantity <= 0: {len(bad_qty)}")

# 2f. Build a single merged view used throughout the rest of the analysis
#     (one row per claim, enriched with food + provider + receiver details)
claims_full = (
    claims
    .merge(food, on="Food_ID", how="left")
    .merge(providers, on="Provider_ID", how="left", suffixes=("", "_provider"))
    .merge(receivers, on="Receiver_ID", how="left", suffixes=("", "_receiver"))
)

# --------------------------------------------------------------------------
# 3. DESCRIPTIVE STATISTICS
# --------------------------------------------------------------------------
log("")
log("=" * 70)
log("STEP 3: DESCRIPTIVE STATISTICS")
log("=" * 70)

log(f"Total food quantity listed: {food['Quantity'].sum():,}")
log(f"Average quantity per listing: {food['Quantity'].mean():.1f}")
log(f"Median quantity per listing: {food['Quantity'].median():.1f}")
log(f"Listing date range: {food['Expiry_Date'].min().date()} to {food['Expiry_Date'].max().date()}")
log(f"Claim date range: {claims['Timestamp'].min().date()} to {claims['Timestamp'].max().date()}")
log(f"Total claims: {len(claims)}")
log(f"Distinct providers with listings: {food['Provider_ID'].nunique()}")
log(f"Distinct receivers who claimed food: {claims['Receiver_ID'].nunique()}")

# --------------------------------------------------------------------------
# 4. VISUALIZATIONS
# --------------------------------------------------------------------------
log("")
log("=" * 70)
log("STEP 4: GENERATING CHARTS")
log("=" * 70)

# Chart 1: Provider type distribution (by listing count)
plt.figure(figsize=(7, 5))
order = providers["Type"].value_counts().index
sns.countplot(data=providers, y="Type", order=order, hue="Type", palette=PALETTE, legend=False)
plt.title("Provider Count by Type")
plt.xlabel("Number of Providers")
plt.ylabel("")
savefig("01_provider_type_distribution.png")

# Chart 2: Receiver type distribution
plt.figure(figsize=(7, 5))
order = receivers["Type"].value_counts().index
sns.countplot(data=receivers, y="Type", order=order, hue="Type", palette=PALETTE, legend=False)
plt.title("Receiver Count by Type")
plt.xlabel("Number of Receivers")
plt.ylabel("")
savefig("02_receiver_type_distribution.png")

# Chart 3: Food type share (pie)
plt.figure(figsize=(6, 6))
food["Food_Type"].value_counts().plot.pie(autopct="%1.1f%%", colors=sns.color_palette(PALETTE, 3))
plt.title("Share of Food Listings by Food Type")
plt.ylabel("")
savefig("03_food_type_share.png")

# Chart 4: Meal type distribution
plt.figure(figsize=(7, 5))
order = food["Meal_Type"].value_counts().index
sns.countplot(data=food, x="Meal_Type", order=order, hue="Meal_Type", palette=PALETTE, legend=False)
plt.title("Food Listings by Meal Type")
plt.xlabel("")
plt.ylabel("Number of Listings")
savefig("04_meal_type_distribution.png")

# Chart 5: Quantity distribution (histogram)
plt.figure(figsize=(7, 5))
sns.histplot(food["Quantity"], bins=30, color="#3b6e8f", kde=True)
plt.title("Distribution of Quantity per Food Listing")
plt.xlabel("Quantity")
plt.ylabel("Number of Listings")
savefig("05_quantity_distribution.png")

# Chart 6: Top 10 cities by number of food listings
plt.figure(figsize=(8, 5))
top_cities = food["Location"].value_counts().head(10)
sns.barplot(x=top_cities.values, y=top_cities.index, hue=top_cities.index,
            palette=PALETTE, legend=False)
plt.title("Top 10 Cities by Number of Food Listings")
plt.xlabel("Number of Listings")
plt.ylabel("")
savefig("06_top10_cities_by_listings.png")

# Chart 7: Claim status breakdown
plt.figure(figsize=(6, 5))
status_counts = claims["Status"].value_counts()
colors = sns.color_palette(PALETTE, len(status_counts))
bars = plt.bar(status_counts.index, status_counts.values, color=colors)
for bar, val in zip(bars, status_counts.values):
    pct = 100 * val / status_counts.sum()
    plt.text(bar.get_x() + bar.get_width() / 2, val + 5, f"{pct:.1f}%", ha="center")
plt.title("Claim Status Breakdown")
plt.ylabel("Number of Claims")
savefig("07_claim_status_breakdown.png")

# Chart 8: Claims volume over time (daily)
plt.figure(figsize=(9, 5))
daily_claims = claims.set_index("Timestamp").resample("D").size()
daily_claims.plot(color="#3b6e8f")
plt.title("Daily Claim Volume Over Time")
plt.xlabel("Date")
plt.ylabel("Number of Claims")
savefig("08_daily_claims_trend.png")

# Chart 9: Top 10 providers by total quantity donated
plt.figure(figsize=(8, 5))
provider_qty = (
    food.merge(providers, on="Provider_ID")
    .groupby("Name")["Quantity"].sum()
    .sort_values(ascending=False)
    .head(10)
)
sns.barplot(x=provider_qty.values, y=provider_qty.index, hue=provider_qty.index,
            palette=PALETTE, legend=False)
plt.title("Top 10 Providers by Total Quantity Donated")
plt.xlabel("Total Quantity")
plt.ylabel("")
savefig("09_top10_providers_by_quantity.png")

# Chart 10: Heatmap - Food Type vs Meal Type listing counts
plt.figure(figsize=(7, 5))
pivot = pd.crosstab(food["Food_Type"], food["Meal_Type"])
sns.heatmap(pivot, annot=True, fmt="d", cmap=PALETTE)
plt.title("Listing Counts: Food Type vs Meal Type")
savefig("10_foodtype_vs_mealtype_heatmap.png")

# --------------------------------------------------------------------------
# 5. KEY INSIGHTS (printed + written to summary file)
# --------------------------------------------------------------------------
log("")
log("=" * 70)
log("STEP 5: KEY INSIGHTS")
log("=" * 70)

top_provider_type = food.groupby("Provider_Type")["Quantity"].sum().idxmax()
top_city = food["Location"].value_counts().idxmax()
top_food_type = food["Food_Type"].value_counts().idxmax()
top_meal_type = claims_full["Meal_Type"].value_counts().idxmax()
completed_pct = (claims["Status"].value_counts(normalize=True) * 100).round(1)["Completed"]
unclaimed = food[~food["Food_ID"].isin(claims["Food_ID"])]

log(f"1. '{top_provider_type}' contributes the largest total quantity of food.")
log(f"2. '{top_city}' has the highest number of individual food listings.")
log(f"3. '{top_food_type}' is the most common food type among listings.")
log(f"4. '{top_meal_type}' is the meal type claimed most often.")
log(f"5. Only {completed_pct}% of claims reach 'Completed' status -- the remainder "
    f"are Pending or Cancelled, indicating a meaningful coordination gap.")
log(f"6. {len(unclaimed)} food listings ({len(unclaimed) / len(food) * 100:.1f}%) "
    f"have never received a single claim and represent at-risk surplus.")

# Write summary file
with open(os.path.join(OUT_DIR, "eda_summary.txt"), "w") as fh:
    fh.write("\n".join(summary_lines))

log("")
log(f"All charts + eda_summary.txt written to: {OUT_DIR}")