import pandas as pd

# 1. Load raw messy data
df = pd.read_csv("data/transactions_raw.csv")
raw_count = len(df)
print(f"Raw rows loaded: {raw_count}")

# 2. Remove exact duplicate rows
df = df.drop_duplicates().copy()
after_dedup = len(df)
print(f"Duplicates removed: {raw_count - after_dedup}")

# 3. Clean & standardize merchant names
def standardize_merchant(name):
    text = str(name).strip().upper()
    if "SWIGGY" in text:
        return "Swiggy"
    elif "ZOMATO" in text:
        return "Zomato"
    elif "UBER" in text:
        return "Uber"
    elif "AMAZON" in text:
        return "Amazon"
    else:
        return str(name).strip()

df["Merchant"] = df["Merchant"].apply(standardize_merchant)

# 4. Fill missing categories based on Merchant
merchant_to_category = {
    "Swiggy": "Food",
    "Zomato": "Food",
    "Canteen": "Food",
    "DMart": "Food",
    "PG Hostel Rent": "Rent",
    "Uber": "Transport",
    "Rapido": "Transport",
    "Metro Card": "Transport",
    "IndianOil": "Transport",
    "Airtel Fiber": "Utilities",
    "Electricity Board": "Utilities",
    "Jio Recharge": "Utilities",
    "Amazon": "Shopping",
    "Flipkart": "Shopping",
    "Myntra": "Shopping",
    "BookMyShow": "Entertainment",
    "Spotify": "Entertainment",
    "Netflix": "Entertainment",
    "Bank Transfer": "Allowance/Salary"
}

missing_before = df["Category"].isna().sum() + (df["Category"] == "").sum()
df["Category"] = df["Category"].replace("", pd.NA)
df["Category"] = df["Category"].fillna(df["Merchant"].map(merchant_to_category))
missing_after = df["Category"].isna().sum()
print(f"Missing categories fixed: {missing_before - missing_after}")

# 5. Convert Date and add Month + Day_Type columns
df["Date"] = pd.to_datetime(df["Date"])
df["Month"] = df["Date"].dt.strftime("%Y-%m")
df["Day_Type"] = df["Date"].dt.dayofweek.apply(lambda d: "Weekend" if d >= 5 else "Weekday")

# 6. Sort by Date and save clean file
df = df.sort_values("Date").reset_index(drop=True)
df.to_csv("data/transactions_clean.csv", index=False)
print(f"Saved clean dataset to data/transactions_clean.csv with {len(df)} rows!")
