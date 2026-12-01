
import re
import streamlit as st
import pandas as pd

from src.predict import predict_url_details, model
from src.feature_extraction import extract_features

from src.database import (
    initialize_database,
    create_user,
    authenticate_user,
    get_user_by_id,
    change_password,
    save_analysis,
    get_all_analyses,
    get_statistics,
    clear_database,
    delete_analysis
)


# =====================================================
# 1. CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Phishing Detection ML",
    page_icon="🛡️",
    layout="wide"
)

initialize_database()

st.markdown("""
<style>
    .main {
        background-color: #f8fafc;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #173b68;
    }

    .subtitle {
        color: #64748b;
        font-size: 16px;
    }

    .result-card {
        padding: 22px;
        border-radius: 12px;
        background-color: white;
        border: 1px solid #e2e8f0;
        margin-bottom: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e2e8f0;
        padding: 15px;
        border-radius: 10px;
    }

    .small-note {
        color: #64748b;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# 2. SESSION STATE
# =====================================================

if "user" not in st.session_state:
    st.session_state.user = None

if "current_analysis" not in st.session_state:
    st.session_state.current_analysis = None


# =====================================================
# 3. HELPER FUNCTIONS
# =====================================================

def valid_email(email):
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(pattern, email))


def valid_url(url):
    pattern = r"^https?://[^\s]+\.[^\s]+$"
    return bool(re.match(pattern, url.strip(), re.IGNORECASE))


def get_user_statistics(user_id):
    stats = get_statistics(user_id)

    if not isinstance(stats, dict):
        return {
            "total": 0,
            "phishing": 0,
            "legitimate": 0
        }

    return {
        "total": stats.get("total", stats.get("total_analyses", 0)),
        "phishing": stats.get("phishing", stats.get("phishing_count", 0)),
        "legitimate": stats.get("legitimate", stats.get("legitimate_count", 0))
    }


def show_header(title, subtitle=""):
    st.markdown(f'<div class="main-title">{title}</div>', unsafe_allow_html=True)

    if subtitle:
        st.markdown(
            f'<div class="subtitle">{subtitle}</div>',
            unsafe_allow_html=True
        )

    st.write("")


# =====================================================
# 4. LOGIN AND REGISTER
# =====================================================

def authentication_page():

    st.markdown(
        '<div class="main-title">🛡️ Phishing Detection ML</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Machine Learning Based Website Security Platform</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.write("")

    left, center, right = st.columns([1, 2, 1])

    with center:

        login_tab, register_tab = st.tabs(["🔐 Login", "📝 Register"])

        # ---------------- LOGIN ----------------

        with login_tab:

            st.subheader("Welcome Back")

            with st.form("login_form"):

                email = st.text_input(
                    "Email",
                    placeholder="example@email.com"
                )

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_button:

                    if not email or not password:
                        st.error("Please enter your email and password.")

                    else:
                        user = authenticate_user(email.strip(), password)

                        if user:
                            st.session_state.user = user
                            st.session_state.current_analysis = None
                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error("Incorrect email or password.")

        # ---------------- REGISTER ----------------

        with register_tab:

            st.subheader("Create New Account")

            with st.form("register_form"):

                username = st.text_input(
                    "Username",
                    placeholder="Your username"
                )

                email = st.text_input(
                    "Email",
                    placeholder="example@email.com",
                    key="register_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if register_button:

                    if not username or not email or not password:
                        st.error("Please complete all fields.")

                    elif len(username.strip()) < 3:
                        st.error("Username must contain at least 3 characters.")

                    elif not valid_email(email.strip()):
                        st.error("Please enter a valid email address.")

                    elif len(password) < 8:
                        st.error("Password must contain at least 8 characters.")

                    elif password != confirm_password:
                        st.error("Passwords do not match.")

                    else:
                        result = create_user(
                            username.strip(),
                            email.strip(),
                            password
                        )

                        if isinstance(result, tuple):
                            success, message = result
                        else:
                            success = bool(result)
                            message = (
                                "Account created successfully."
                                if success
                                else "Could not create account."
                            )

                        if success:
                            st.success(message)
                            st.info("You can now login using your account.")

                        else:
                            st.error(str(message))


# =====================================================
# 5. HOME PAGE
# =====================================================

def home_page():

    user = st.session_state.user
    user_id = user["id"]

    show_header(
        "🏠 Dashboard Home",
        "Welcome to your Phishing Detection platform."
    )

    st.subheader(f"Hello, {user['username']} 👋")

    st.write(
        "This platform uses Machine Learning to analyze URLs "
        "and identify potentially phishing websites."
    )

    stats = get_user_statistics(user_id)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Analyses", stats["total"])

    with col2:
        st.metric("Phishing Websites", stats["phishing"])

    with col3:
        st.metric("Legitimate Websites", stats["legitimate"])

    st.write("---")

    st.subheader("🚀 Main Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **🔍 Website Analysis**

        - Analyze a website URL
        - Extract 30 website features
        - Predict using Random Forest
        - Display the prediction result
        """)

    with col2:
        st.markdown("""
        **📊 Monitoring**

        - View analysis history
        - Track phishing detections
        - View statistics and charts
        - Manage your account
        """)

    st.info(
        "Important: This application is an educational ML prototype. "
        "Its predictions are not a guarantee that a website is safe."
    )


# =====================================================
# 6. WEBSITE ANALYSIS
# =====================================================

def analysis_page():

    user = st.session_state.user

    show_header(
        "🔍 Website Analysis",
        "Enter a URL to analyze whether the website may be phishing."
    )

    with st.form("analysis_form"):

        url = st.text_input(
            "Website URL",
            placeholder="https://example.com"
        )

        analyze_button = st.form_submit_button(
            "🔎 Analyze Website",
            use_container_width=True
        )

    if analyze_button:

        url = url.strip()

        if not url:
            st.warning("Please enter a website URL.")

        elif not valid_url(url):
            st.error(
                "Invalid URL. Please enter a complete URL "
                "starting with http:// or https://"
            )

        else:

            with st.spinner("Analyzing website..."):

                try:
                    result = predict_url_details(url)

                    prediction = result["prediction"]
                    probability = float(result["probability"])

                    save_analysis(
                        url,
                        prediction,
                        probability,
                        user["id"]
                    )

                    st.session_state.current_analysis = {
                        "url": url,
                        "prediction": prediction,
                        "probability": probability
                    }

                except Exception as error:
                    st.error(f"Analysis error: {error}")

    # Display latest result

    result = st.session_state.current_analysis

    if result:

        st.write("---")
        st.subheader("📋 Analysis Result")

        st.write(f"**URL:** {result['url']}")

        if result["prediction"] == "Phishing Website":

            st.error("🚨 Prediction: Phishing Website")

        else:

            st.success("✅ Prediction: Legitimate Website")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Model Score",
                f"{result['probability']:.2f}%"
            )

        with col2:
            st.metric(
                "Prediction",
                result["prediction"]
            )

        st.caption(
            "The model score is the Random Forest predicted-class score. "
            "It is not a calibrated probability or a guarantee of safety."
        )

        st.write("---")
        st.subheader("🧩 Extracted Features")

        try:
            features = extract_features(result["url"])

            features_df = pd.DataFrame(
                list(features.items()),
                columns=["Feature", "Value"]
            )

            st.dataframe(
                features_df,
                use_container_width=True,
                hide_index=True
            )

        except Exception as error:
            st.warning(f"Could not display features: {error}")

        st.write("---")
        st.subheader("📈 Model Feature Importance")

        try:
            if hasattr(model, "feature_importances_"):

                importance_df = pd.DataFrame({
                    "Feature": model.feature_names_in_,
                    "Importance": model.feature_importances_
                })

                importance_df = importance_df.sort_values(
                    by="Importance",
                    ascending=False
                ).head(10)

                st.bar_chart(
                    importance_df.set_index("Feature")
                )

        except Exception as error:
            st.warning(f"Feature importance unavailable: {error}")


# =====================================================
# 7. ANALYSIS HISTORY
# =====================================================

def history_page():

    user = st.session_state.user

    show_header(
        "📜 Analysis History",
        "View and manage your previous website analyses."
    )

    history = get_all_analyses(user["id"])

    if history is None or history.empty:

        st.info("You have no analysis history yet.")

        return

    st.subheader("Your Analyses")

    search_text = st.text_input(
        "🔎 Search by URL",
        placeholder="Search website..."
    )

    filter_option = st.selectbox(
        "Filter by prediction",
        [
            "All",
            "Phishing Website",
            "Legitimate Website"
        ]
    )

    filtered_history = history.copy()

    if search_text:
        filtered_history = filtered_history[
            filtered_history["URL"].astype(str).str.contains(
                search_text,
                case=False,
                na=False
            )
        ]

    if filter_option != "All":
        filtered_history = filtered_history[
            filtered_history["Prediction"] == filter_option
        ]

    st.dataframe(
        filtered_history,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_history.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download History as CSV",
        data=csv_data,
        file_name="phishing_analysis_history.csv",
        mime="text/csv"
    )

    st.write("---")
    st.subheader("🗑️ Manage History")

    id_options = history["ID"].tolist()

    selected_id = st.selectbox(
        "Select an analysis to delete",
        id_options
    )

    if st.button("Delete Selected Analysis"):

        delete_analysis(
            int(selected_id),
            user["id"]
        )

        st.success("Analysis deleted successfully.")
        st.rerun()

    if st.button("Clear My Entire History"):

        st.session_state.confirm_clear_history = True

    if st.session_state.get("confirm_clear_history", False):

        st.warning("Are you sure you want to delete all your analyses?")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Yes, delete all"):

                clear_database(user["id"])

                st.session_state.confirm_clear_history = False

                st.success("Your history has been cleared.")
                st.rerun()

        with col2:

            if st.button("Cancel"):

                st.session_state.confirm_clear_history = False
                st.rerun()


# =====================================================
# 8. DASHBOARD PAGE
# =====================================================

def dashboard_page():

    user = st.session_state.user

    show_header(
        "📊 Statistics Dashboard",
        "Visual overview of your website analysis activity."
    )

    stats = get_user_statistics(user["id"])

    total = stats["total"]
    phishing = stats["phishing"]
    legitimate = stats["legitimate"]

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Analyses", total)
    col2.metric("Phishing", phishing)
    col3.metric("Legitimate", legitimate)

    st.write("---")

    if total == 0:

        st.info("No data available. Analyze some websites first.")

        return

    chart_data = pd.DataFrame({
        "Category": ["Phishing", "Legitimate"],
        "Number of Websites": [phishing, legitimate]
    })

    st.subheader("Website Classification")

    st.bar_chart(
        chart_data.set_index("Category")
    )

    st.subheader("Distribution")

    distribution = pd.DataFrame({
        "Category": ["Phishing", "Legitimate"],
        "Percentage": [
            phishing / total * 100,
            legitimate / total * 100
        ]
    })

    st.dataframe(
        distribution,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 9. MY PROFILE PAGE
# =====================================================

def profile_page():

    user = st.session_state.user

    show_header(
        "👤 My Profile",
        "View your account information and change your password."
    )

    # Get updated account information

    current_user = get_user_by_id(user["id"])

    if current_user:
        user = current_user
        st.session_state.user = current_user

    st.subheader("Account Information")

    col1, col2 = st.columns(2)

    with col1:
        st.text_input(
            "Username",
            value=user.get("username", ""),
            disabled=True
        )

    with col2:
        st.text_input(
            "Email",
            value=user.get("email", ""),
            disabled=True
        )

    st.text_input(
        "Account Created",
        value=str(user.get("created_at", "Not available")),
        disabled=True
    )

    st.write("---")
    st.subheader("🔐 Change Password")

    with st.form("change_password_form"):

        old_password = st.text_input(
            "Current Password",
            type="password"
        )

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_new_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        change_button = st.form_submit_button(
            "Change Password",
            use_container_width=True
        )

        if change_button:

            if not old_password or not new_password or not confirm_new_password:

                st.error("Please complete all password fields.")

            elif len(new_password) < 8:

                st.error("New password must contain at least 8 characters.")

            elif new_password != confirm_new_password:

                st.error("New passwords do not match.")

            elif old_password == new_password:

                st.error("New password must be different from the current password.")

            else:

                success, message = change_password(
                    user["id"],
                    old_password,
                    new_password
                )

                if success:

                    st.success(message)

                else:

                    st.error(message)


# =====================================================
# 10. ABOUT PAGE
# =====================================================

def about_page():

    show_header(
        "ℹ️ About Project",
        "Phishing Website Detection using Machine Learning."
    )

    st.subheader("Project Overview")

    st.write("""
    This project aims to detect phishing websites using Machine Learning.

    The system analyzes website URLs and extracts 30 features.
    These features are then processed by a trained Random Forest model
    to classify websites as potentially phishing or legitimate.
    """)

    st.subheader("Technologies Used")

    technologies = [
        "Python",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "Random Forest",
        "Streamlit",
        "SQLite",
        "HTML Analysis"
    ]

    for technology in technologies:
        st.markdown(f"- {technology}")

    st.subheader("Machine Learning Workflow")

    st.markdown("""
    1. Dataset collection
    2. Data exploration
    3. Data preprocessing
    4. Model training
    5. Model evaluation
    6. Feature extraction from URLs
    7. Website prediction
    8. Results storage in SQLite
    """)

    st.info(
        "This project is intended for educational and research purposes. "
        "It should not be used as the only security tool for deciding "
        "whether a website is safe."
    )


# =====================================================
# 11. MAIN APPLICATION
# =====================================================

def main():

    # Show Login/Register if user is not logged in

    if st.session_state.user is None:

        authentication_page()

        return

    user = st.session_state.user

    # Sidebar

    st.sidebar.title("🛡️ Phishing Detection")

    st.sidebar.write(f"Welcome, **{user['username']}**")

    st.sidebar.write("---")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Home",
            "Website Analysis",
            "Analysis History",
            "Dashboard",
            "My Profile",
            "About Project"
        ]
    )

    st.sidebar.write("---")

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.user = None
        st.session_state.current_analysis = None
        st.rerun()

    # Page navigation

    if page == "Home":

        home_page()

    elif page == "Website Analysis":

        analysis_page()

    elif page == "Analysis History":

        history_page()

    elif page == "Dashboard":

        dashboard_page()

    elif page == "My Profile":

        profile_page()

    elif page == "About Project":

        about_page()


# =====================================================
# 12. RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    main()
