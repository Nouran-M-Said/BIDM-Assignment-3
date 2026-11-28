
import pandas as pd
import random
import os

random.seed(42)

branches = ["Cairo", "Alexandria", "Giza"]
categories = [
    "Electronics",
    "Home Appliances",
    "Fashion",
    "Beauty"
]
channels = ["Online", "Store", "Social Media"]

data = []

for i in range(1, 501):
    branch = random.choice(branches)
    category = random.choice(categories)
    channel = random.choice(channels)

    revenue = random.randint(500, 10000)
    marketing = random.randint(100, 2000)
    rating = round(random.uniform(2.5, 5.0), 1)
    units = random.randint(1, 10)

    date = pd.Timestamp("2025-01-01") + pd.Timedelta(
        days=random.randint(0, 364)
    )

    data.append({
        "Transaction_ID": i,
        "Date": date,
        "Branch": branch,
        "Category": category,
        "Channel": channel,
        "Revenue_EGP": revenue,
        "Marketing_Spend_EGP": marketing,
        "Customer_Rating": rating,
        "Units_Sold": units
    })

df = pd.DataFrame(data)

os.makedirs("data", exist_ok=True)

df.to_csv("data/retail_data.csv", index=False)

print("Dataset created successfully!")
print(df.head())
print("Dataset shape:", df.shape)
