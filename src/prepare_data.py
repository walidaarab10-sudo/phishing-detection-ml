import pandas as pd
from sklearn.model_selection import train_test_split

# 1. Load dataset
df = pd.read_csv("data/phishing.csv")

# 2. Remove duplicate rows
df = df.drop_duplicates()

# 3. Separate features and target
X = df.drop("result", axis=1)
y = df["result"]

# 4. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 5. Display results
print("Data Preparation Completed!")

print("\nFeatures shape:", X.shape)
print("Target shape:", y.shape)

print("\nTraining data:", X_train.shape)
print("Testing data:", X_test.shape)

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())