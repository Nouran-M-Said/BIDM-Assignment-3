
import pandas as pd

# Load dataset
df = pd.read_csv("data/retail_data.csv")

print("Original Data:")
print(df.head())

# Check dataset information
print("\nDataset Information:")
print(df.info())

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicates
print("\nDuplicates:", df.duplicated().sum())

# Remove duplicate rows
df = df.drop_duplicates()

# Convert Date column
df["Date"] = pd.to_datetime(df["Date"])

# Handle missing values
df["Revenue_EGP"] = df["Revenue_EGP"].fillna(
    df["Revenue_EGP"].median()
)

df["Customer_Rating"] = df["Customer_Rating"].fillna(
    df["Customer_Rating"].mean()
)

# Save cleaned dataset
df.to_csv("data/retail_data_cleaned.csv", index=False)

print("\nData cleaning completed!")
print("Cleaned shape:", df.shape)
