
import pandas as pd
import joblib

# 1. Load dataset
df = pd.read_csv("data/phishing.csv")
df = df.drop_duplicates()

# 2. Separate features
X = df.drop("result", axis=1)

# 3. Load trained model
model = joblib.load("models/random_forest.pkl")

# 4. Get feature importance
importance = model.feature_importances_

# 5. Create DataFrame
feature_df = pd.DataFrame({
    "Feature": X.columns,
    "Importance": importance
})

# 6. Sort features
feature_df = feature_df.sort_values(
    by="Importance",
    ascending=False
)

# 7. Display top 10 features
print("Top 10 Most Important Features:")
print(feature_df.head(10).to_string(index=False))
