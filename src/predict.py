
import joblib
import pandas as pd
from pathlib import Path

from src.feature_extraction import extract_features


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load trained model
MODEL_PATH = BASE_DIR / "models" / "random_forest.pkl"
model = joblib.load(MODEL_PATH)


def predict_url_details(url):

    # Extract features
    features = extract_features(url)

    # Keep the same feature order used during training
    columns = list(model.feature_names_in_)

    df = pd.DataFrame([features])
    df = df.reindex(columns=columns)

    # Prediction
    prediction = model.predict(df)[0]

    if prediction == 1:
        label = "Legitimate Website"
    else:
        label = "Phishing Website"

    # Prediction probability
    probabilities = model.predict_proba(df)[0]

    predicted_index = list(model.classes_).index(prediction)

    probability = float(probabilities[predicted_index]) * 100

    return {
        "prediction": label,
        "probability": probability
    }


def predict_url(url):

    result = predict_url_details(url)

    return result["prediction"]


if __name__ == "__main__":

    url = input("Enter a URL: ")

    try:
        result = predict_url_details(url)

        print("\nPrediction:", result["prediction"])
        print("Model probability:", round(result["probability"], 2), "%")

    except Exception as e:
        print("Error:", e)
