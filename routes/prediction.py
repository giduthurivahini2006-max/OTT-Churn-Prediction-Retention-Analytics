from flask import Blueprint, render_template, request
import os
import joblib
import pandas as pd

from services.customer_storage import (
    save_predicted_customer
)


# =========================================================
# BLUEPRINT
# =========================================================

prediction_bp = Blueprint(
    "prediction",
    __name__
)


# =========================================================
# PROJECT PATH
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


MODEL_PATH = os.path.join(
    BASE_DIR,
    "saved_models",
    "churn_pipeline.pkl"
)


FEATURES_PATH = os.path.join(
    BASE_DIR,
    "saved_models",
    "features.pkl"
)


DATASET_PATH = os.path.join(
    BASE_DIR,
    "dataset",
    "Final_Preprocessed_OTT_Dataset.xlsx"
)


# =========================================================
# LOAD MODEL
# =========================================================

try:

    pipeline = joblib.load(
        MODEL_PATH
    )

    print(
        "Churn pipeline loaded successfully."
    )

except Exception as e:

    pipeline = None

    print(
        "Model loading error:",
        e
    )


# =========================================================
# LOAD FEATURES
# =========================================================

try:

    model_features = joblib.load(
        FEATURES_PATH
    )

    if hasattr(
        model_features,
        "tolist"
    ):

        model_features = (
            model_features.tolist()
        )

    print(
        "Model features:",
        len(model_features)
    )

except Exception as e:

    model_features = []

    print(
        "Features loading error:",
        e
    )


# =========================================================
# LOAD DATASET
# =========================================================

try:

    dataset = pd.read_excel(
        DATASET_PATH,
        engine="openpyxl"
    )

    print(
        "Dataset loaded:",
        dataset.shape
    )

except Exception as e:

    dataset = None

    print(
        "Dataset loading error:",
        e
    )


# =========================================================
# DEFAULT VALUE
# =========================================================

def get_default_value(column):

    if dataset is None:

        return None

    if column not in dataset.columns:

        return None

    values = dataset[
        column
    ].dropna()

    if len(values) == 0:

        return None

    if pd.api.types.is_numeric_dtype(
        values
    ):

        return values.median()

    mode = values.mode()

    if len(mode) > 0:

        return mode.iloc[0]

    return None


# =========================================================
# CREATE MODEL INPUT
# =========================================================

def create_model_input(data):

    row = {}

    for feature in model_features:

        if feature in data:

            row[feature] = data[
                feature
            ]

        else:

            row[feature] = (
                get_default_value(
                    feature
                )
            )

    df = pd.DataFrame(
        [row]
    )

    df = df[
        model_features
    ]

    return df


# =========================================================
# PREDICTION ROUTE
# =========================================================

@prediction_bp.route(
    "/prediction",
    methods=[
        "GET",
        "POST"
    ]
)
def prediction():

    # =====================================================
    # GET
    # =====================================================

    if request.method == "GET":

        return render_template(
            "prediction.html"
        )

    # =====================================================
    # POST
    # =====================================================

    try:

        # -------------------------------------------------
        # Model check
        # -------------------------------------------------

        if pipeline is None:

            return render_template(
                "prediction.html",
                error=(
                    "Churn model could not be loaded."
                )
            )

        # -------------------------------------------------
        # Form values
        # -------------------------------------------------

        customer_id = request.form.get(
            "Customer_ID",
            ""
        ).strip()

        age = request.form.get(
            "Age",
            ""
        ).strip()

        gender = request.form.get(
            "Gender",
            ""
        ).strip()

        ott_platform = request.form.get(
            "OTT_Platform",
            ""
        ).strip()

        subscription_plan = request.form.get(
            "Subscription_Plan",
            ""
        ).strip()

        monthly_fee = request.form.get(
            "Monthly_Fee",
            ""
        ).strip()

        tenure = request.form.get(
            "Subscription_Tenure_Months",
            ""
        ).strip()

        watch_hours = request.form.get(
            "Avg_Watch_Hours_Per_Week",
            ""
        ).strip()

        login_frequency = request.form.get(
            "Login_Frequency_Per_Week",
            ""
        ).strip()

        days_since_login = request.form.get(
            "Days_Since_Last_Login",
            ""
        ).strip()

        # -------------------------------------------------
        # Validation
        # -------------------------------------------------

        values = [
            customer_id,
            age,
            gender,
            ott_platform,
            subscription_plan,
            monthly_fee,
            tenure,
            watch_hours,
            login_frequency,
            days_since_login
        ]

        if any(
            str(value).strip() == ""
            for value in values
        ):

            return render_template(
                "prediction.html",
                error=(
                    "Please fill all 10 fields."
                )
            )

        # -------------------------------------------------
        # Customer input
        # -------------------------------------------------

        customer_data = {

            "Age": int(age),

            "Gender": gender,

            "OTT_Platform": (
                ott_platform
            ),

            "Subscription_Plan": (
                subscription_plan
            ),

            "Monthly_Fee": float(
                monthly_fee
            ),

            "Subscription_Tenure_Months": int(
                tenure
            ),

            "Avg_Watch_Hours_Per_Week": float(
                watch_hours
            ),

            "Login_Frequency_Per_Week": float(
                login_frequency
            ),

            "Days_Since_Last_Login": int(
                days_since_login
            )
        }

        # -------------------------------------------------
        # Create model input
        # -------------------------------------------------

        input_df = create_model_input(
            customer_data
        )

        # -------------------------------------------------
        # Numeric columns
        # -------------------------------------------------

        numeric_columns = [

            "Age",

            "Monthly_Fee",

            "Subscription_Tenure_Months",

            "Avg_Watch_Hours_Per_Week",

            "Login_Frequency_Per_Week",

            "Days_Since_Last_Login"

        ]

        for column in numeric_columns:

            if column in input_df.columns:

                input_df[column] = pd.to_numeric(
                    input_df[column],
                    errors="coerce"
                )

        # -------------------------------------------------
        # Prediction
        # -------------------------------------------------

        prediction_value = pipeline.predict(
            input_df
        )[0]

        prediction_text = (
            str(
                prediction_value
            )
            .lower()
            .strip()
        )

        if prediction_text in [
            "yes",
            "1",
            "true",
            "churn",
            "churned"
        ]:

            prediction_result = "Yes"

        else:

            prediction_result = "No"

        # =================================================
        # PROBABILITY
        # =================================================

        probability = None

        if hasattr(
            pipeline,
            "predict_proba"
        ):

            probabilities = (
                pipeline.predict_proba(
                    input_df
                )[0]
            )

            if len(
                probabilities
            ) >= 2:

                probability = round(
                    float(
                        probabilities[-1]
                    ) * 100,
                    2
                )

        # =================================================
        # RISK
        # =================================================

        if probability is not None:

            if probability >= 70:

                risk_level = (
                    "High Risk"
                )

            elif probability >= 40:

                risk_level = (
                    "Medium Risk"
                )

            else:

                risk_level = (
                    "Low Risk"
                )

        else:

            if prediction_result == "Yes":

                risk_level = (
                    "High Risk"
                )

            else:

                risk_level = (
                    "Low Risk"
                )

        # =================================================
        # RECOMMENDATION
        # =================================================

        if risk_level == "High Risk":

            recommendation = (
                "Offer a personalized discount, "
                "targeted content and proactive "
                "customer support."
            )

        elif risk_level == "Medium Risk":

            recommendation = (
                "Increase customer engagement "
                "with personalized content and offers."
            )

        else:

            recommendation = (
                "Customer appears stable. "
                "Continue regular engagement."
            )

        # =================================================
        # SAVE PREDICTION
        # =================================================

        prediction_record = {

            "Customer_ID": customer_id,

            "Age": int(age),

            "Gender": gender,

            "OTT_Platform": (
                ott_platform
            ),

            "Subscription_Plan": (
                subscription_plan
            ),

            "Monthly_Fee": float(
                monthly_fee
            ),

            "Subscription_Tenure_Months": int(
                tenure
            ),

            "Avg_Watch_Hours_Per_Week": float(
                watch_hours
            ),

            "Login_Frequency_Per_Week": float(
                login_frequency
            ),

            "Days_Since_Last_Login": int(
                days_since_login
            ),

            "Prediction": (
                prediction_result
            ),

            "Churn_Probability": (
                probability
            ),

            "Risk_Level": (
                risk_level
            ),

            "Recommendation": (
                recommendation
            )

        }

        # -------------------------------------------------
        # Save to predicted_customers.csv
        # -------------------------------------------------

        save_success = (
            save_predicted_customer(
                prediction_record
            )
        )

        if save_success:

            print(
                "Prediction record saved successfully."
            )

        else:

            print(
                "WARNING: Prediction was not saved."
            )

        # =================================================
        # SHOW RESULT
        # =================================================

        return render_template(

            "prediction.html",

            prediction=(
                prediction_result
            ),

            probability=(
                probability
            ),

            risk_level=(
                risk_level
            ),

            recommendation=(
                recommendation
            ),

            customer_id=(
                customer_id
            )

        )

    # =====================================================
    # ERROR
    # =====================================================

    except Exception as e:

        print(
            "Prediction error:",
            str(e)
        )

        return render_template(

            "prediction.html",

            error=(
                "Prediction failed: "
                + str(e)
            )

        )