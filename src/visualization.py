
import os
import pandas as pd
import matplotlib.pyplot as plt
import joblib

# Create output folder
os.makedirs("results", exist_ok=True)

# ==================================
# 1. Target Distribution
# ==================================

df = pd.read_csv("data/phishing.csv")
df = df.drop_duplicates()

target_counts = df["result"].value_counts()

plt.figure(figsize=(8, 5))
target_counts.plot(kind="bar")

plt.title("Phishing vs Legitimate Websites")
plt.xlabel("Website Type")
plt.ylabel("Number of Websites")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("results/target_distribution.png")
plt.close()


# ==================================
# 2. Model Comparison
# ==================================

models = [
    "Logistic Regression",
    "Decision Tree",
    "Random Forest"
]

accuracies = [91.28, 91.71, 94.19]

plt.figure(figsize=(8, 5))
plt.bar(models, accuracies)

plt.title("Machine Learning Models Comparison")
plt.xlabel("Models")
plt.ylabel("Accuracy (%)")
plt.ylim(0, 100)
plt.tight_layout()

plt.savefig("results/model_comparison.png")
plt.close()


# ==================================
# 3. Feature Importance
# ==================================

X = df.drop("result", axis=1)

model = joblib.load("models/random_forest.pkl")

importance = model.feature_importances_

feature_df = pd.DataFrame({
    "Feature": X.columns,
    "Importance": importance
})

feature_df = feature_df.sort_values(
    by="Importance",
    ascending=False
).head(10)

plt.figure(figsize=(10, 6))

plt.barh(
    feature_df["Feature"],
    feature_df["Importance"]
)

plt.title("Top 10 Important Features")
plt.xlabel("Importance")
plt.ylabel("Features")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig("results/feature_importance.png")
plt.close()

print("All visualizations generated successfully!")
print("Check the results folder.")
