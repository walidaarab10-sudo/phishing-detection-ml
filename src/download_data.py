import os
import pandas as pd
from ucimlrepo import fetch_ucirepo

# 1. Download dataset
print("Downloading Phishing Websites dataset...")

phishing = fetch_ucirepo(id=327)

# 2. Get features and target
X = phishing.data.features
y = phishing.data.targets

# 3. Combine features and target
df = pd.concat([X, y], axis=1)

# 4. Create data folder
os.makedirs("data", exist_ok=True)

# 5. Save dataset
df.to_csv("data/phishing.csv", index=False)

# 6. Display information
print("\nDataset downloaded successfully!")
print("Dataset shape:", df.shape)

print("\nFirst 5 rows:")
print(df.head())

print("\nTarget distribution:")
print(y.iloc[:, 0].value_counts())