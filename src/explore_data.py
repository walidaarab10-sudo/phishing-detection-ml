import pandas as pd

# 1. Load dataset
df = pd.read_csv("data/phishing.csv")

# 2. Dataset information
print("Dataset Shape:")
print(df.shape)

print("\nFirst 5 rows:")
print(df.head())

print("\nDataset Information:")
df.info()

# 3. Check missing values
print("\nMissing Values:")
print(df.isnull().sum().sum())

# 4. Check duplicates
print("\nDuplicate Rows:")
print(df.duplicated().sum())

# 5. Target distribution
print("\nTarget Distribution:")
print(df["result"].value_counts())
# 6. Remove duplicate rows
df_clean = df.drop_duplicates()

print("\nDataset Shape After Removing Duplicates:")
print(df_clean.shape)

print("\nNew Target Distribution:")
print(df_clean["result"].value_counts())