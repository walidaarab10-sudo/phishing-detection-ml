import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# 1. Load dataset
df = pd.read_csv("data/phishing.csv")

# 2. Remove duplicates
df = df.drop_duplicates()

# 3. Separate features and target
X = df.drop("result", axis=1)
y = df["result"]

# 4. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 5. Define models
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )
}

# 6. Train and evaluate models
for name, model in models.items():

    print("\n" + "=" * 50)
    print("Model:", name)

    # Train
    model.fit(X_train, y_train)
# Save Random Forest model
if name == "Random Forest":
    joblib.dump(model, "models/random_forest.pkl")
    print("Random Forest model saved successfully!")
    # Predict
    y_pred = model.predict(X_test)

    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)

    print("Accuracy:", round(accuracy * 100, 2), "%")

    # Classification report
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))