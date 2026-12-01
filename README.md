
# 🛡️ Phishing Website Detection Using Machine Learning

## 📌 Project Overview

This project is a Machine Learning application designed to detect potentially phishing websites.

It analyzes website URLs, extracts 30 features, and uses a trained Random Forest classifier to predict whether a website is potentially legitimate or phishing.

The application provides an interactive interface built with Streamlit, user authentication, analysis history, and statistical dashboards.

## 🎯 Objectives

- Detect potentially phishing websites.
- Extract and analyze URL-related features.
- Train and evaluate Machine Learning models.
- Provide an interactive web application.
- Store users and analysis history using SQLite.

## 🧰 Technologies Used

- Python
- Pandas
- NumPy
- Scikit-learn
- Random Forest
- Streamlit
- SQLite
- Matplotlib

## 📂 Project Structure

```text
phishing-detection-ml/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   └── phishing.csv
│
├── models/
│   └── random_forest.pkl
│
├── src/
│   ├── __init__.py
│   ├── download_data.py
│   ├── explore_data.py
│   ├── prepare_data.py
│   ├── train_model.py
│   ├── test_model.py
│   ├── cross_validation.py
│   ├── feature_importance.py
│   ├── visualization.py
│   ├── feature_extraction.py
│   ├── html_analyzer.py
│   ├── predict.py
│   └── database.py
│
└── venv/
```

## 📊 Dataset

The project uses a phishing website dataset containing:

- 11,055 website records.
- 30 input features.
- 1 target column (`result`).

Target labels:

| Label | Meaning |
|---|---|
| 1 | Legitimate Website |
| -1 | Phishing Website |

## 🤖 Machine Learning

The project includes experiments with different Machine Learning algorithms.

The Random Forest classifier is used in the application to classify websites.

Previously obtained evaluation results:

| Model | Accuracy |
|---|---:|
| Logistic Regression | 91.28% |
| Random Forest | 94.19% |

Cross-validation result previously obtained for Random Forest: 94.61%.

These results relate to evaluation on the dataset and do not guarantee real-world detection performance.

## 🔍 Features

- URL analysis.
- Extraction of 30 website features.
- Random Forest prediction.
- Model feature importance visualization.
- User registration and login.
- Password hashing.
- Personal analysis history.
- CSV export.
- Statistics dashboard.
- Profile management.
- Password change.

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project

```bash
cd phishing-detection-ml
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

## 🖥️ Application Pages

### Home
Displays an overview and personal analysis statistics.

### Website Analysis
Allows users to enter a URL and obtain a prediction.

### Analysis History
Displays previous analyses and allows CSV export.

### Dashboard
Shows statistics about phishing and legitimate predictions.

### My Profile
Displays account information and allows password changes.

### About Project
Provides information about the project and its technologies.

## 🔐 Security and Limitations

This project is an educational prototype.

- A prediction is not a guarantee that a website is safe.
- The model score is not a calibrated probability.
- Some runtime features are approximations or placeholders.
- URL and HTML analysis can be incomplete.
- Additional protections are required before public deployment.

## 🚀 Future Improvements

- Improve real-time feature extraction.
- Add more Machine Learning algorithms.
- Improve model evaluation.
- Add advanced URL and domain analysis.
- Deploy the application online.
- Improve application security.

## 👨‍💻 Author

**Walid Aarab**

Master's Student – Data Science and Information Systems Security

Phishing Website Detection Using Machine Learning.
