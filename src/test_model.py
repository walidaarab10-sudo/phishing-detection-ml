
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# 1. Load dataset
df = pd.read_csv("data/phishing.csv")
df = df.drop_duplicates()

# 2. Separate features and target
X = df.drop("result", axis=1)
y = df["result"]

# 3. Recreate the same test set
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 4. Load saved model
model = joblib.load("models/random_forest.pkl")

print("Saved model loaded successfully!")

# 5. Make predictions
y_pred = model.predict(X_test)

# 6. Evaluate model
print("\nModel Accuracy:")
print(round(accuracy_score(y_test, y_pred) * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))
