import pandas as pd
import random
from datetime import datetime

random.seed(42)

merchants = {
    "Food": ["Swiggy", "SWIGGY*ORDER", "swiggy ", "Zomato", "ZOMATO ONLINE", "Canteen", "DMart"],
    "Rent": ["PG Hostel Rent"],
    "Transport": ["Uber", "UBER INDIA", "Rapido", "Metro Card", "IndianOil"],
    "Utilities": ["Airtel Fiber", "Electricity Board", "Jio Recharge"],
    "Shopping": ["Amazon", "AMAZON.IN", "Flipkart", "Myntra"],
    "Entertainment": ["BookMyShow", "Spotify", "Netflix"]
}

payment_modes = ["UPI", "Debit Card", "Credit Card", "Cash"]
rows = []

for year, month in [(2026, 7), (2026, 8), (2026, 9), (2026, 10), (2026, 11), (2026, 12)]:
    rows.append([datetime(year, month, 1).strftime("%Y-%m-%d"), "Income", "Allowance/Salary", "Bank Transfer", "Bank Transfer", random.randint(24000, 26000)])
    rows.append([datetime(year, month, 2).strftime("%Y-%m-%d"), "Expense", "Rent", "PG Hostel Rent", "UPI", 7500])
    for _ in range(25):
        day = datetime(year, month, random.randint(1, 28))
        cat = random.choice(["Food", "Transport", "Utilities", "Shopping", "Entertainment"])
        merchant = random.choice(merchants[cat])
        mode = random.choice(payment_modes)
        amount = random.randint(150, 1200) if cat != "Shopping" else random.randint(500, 2500)
        if random.random() < 0.05:
            cat = ""
        rows.append([day.strftime("%Y-%m-%d"), "Expense", cat, merchant, mode, amount])

df = pd.DataFrame(rows, columns=["Date", "Type", "Category", "Merchant", "Payment_Mode", "Amount"])
df = pd.concat([df, df.sample(6, random_state=1)], ignore_index=True)
df.to_csv("data/transactions_raw.csv", index=False)
print("Fixed! Created data/transactions_raw.csv with", len(df), "rows.")
