
import pandas as pd

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier

# 1. Load dataset
df = pd.read_csv("data/phishing.csv")

# 2. Remove duplicates
df = df.drop_duplicates()

# 3. Separate features and target
X = df.drop("result", axis=1)
y = df["result"]

# 4. Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 5. Define Random Forest
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# 6. Apply 5-Fold Cross-Validation
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=cv,
    scoring="accuracy"
)

# 7. Display results
print("Cross-Validation Results:")
print("Scores:", scores)

print("\nMean Accuracy:", round(scores.mean() * 100, 2), "%")
print("Standard Deviation:", round(scores.std() * 100, 2), "%")
