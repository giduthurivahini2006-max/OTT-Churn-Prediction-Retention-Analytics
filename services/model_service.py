import os
import joblib
import pandas as pd


# =========================================================
# MODEL PATH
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


# =========================================================
# LOAD MODEL
# =========================================================

pipeline = joblib.load(
    MODEL_PATH
)


# =========================================================
# PREDICT CHURN
# =========================================================

def predict_churn(data):

    # -----------------------------------------------------
    # CUSTOMER NAME / ID
    # -----------------------------------------------------

    customer_name = data.get(
        "Customer_ID",
        "Customer"
    )


    # -----------------------------------------------------
    # DEFAULT VALUES FOR MODEL
    # -----------------------------------------------------

    data = data.copy()

    data["Customer_Satisfaction"] = 5

    data["Engagement_Score"] = 50


    # -----------------------------------------------------
    # DATAFRAME
    # -----------------------------------------------------

    df = pd.DataFrame(
        [data]
    )


    # -----------------------------------------------------
    # NUMERIC COLUMNS
    # -----------------------------------------------------

    numeric_columns = [

        "Age",

        "Monthly_Fee",

        "Subscription_Tenure_Months",

        "Avg_Watch_Hours_Per_Week",

        "Login_Frequency_Per_Week",

        "Days_Since_Last_Login",

        "Customer_Satisfaction",

        "Engagement_Score"

    ]


    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )


    # -----------------------------------------------------
    # PREDICTION
    # -----------------------------------------------------

    prediction = pipeline.predict(
        df
    )[0]


    # -----------------------------------------------------
    # PROBABILITY
    # -----------------------------------------------------

    probability = pipeline.predict_proba(
        df
    )[0]


    churn_probability = round(
        probability[1] * 100,
        2
    )


    # -----------------------------------------------------
    # STATUS
    # -----------------------------------------------------

    if (
        prediction == "Yes"
        or prediction == 1
    ):

        status = "Customer Will Churn"

    else:

        status = "Customer Will Stay"


    # -----------------------------------------------------
    # RISK LEVEL
    # -----------------------------------------------------

    if churn_probability >= 70:

        risk_level = "High"

    elif churn_probability >= 40:

        risk_level = "Medium"

    else:

        risk_level = "Low"


    # -----------------------------------------------------
    # REASONS
    # -----------------------------------------------------

    reasons = []


    watch_hours = float(
        df[
            "Avg_Watch_Hours_Per_Week"
        ].iloc[0]
    )

    login_frequency = float(
        df[
            "Login_Frequency_Per_Week"
        ].iloc[0]
    )

    tenure = int(
        df[
            "Subscription_Tenure_Months"
        ].iloc[0]
    )

    monthly_fee = float(
        df[
            "Monthly_Fee"
        ].iloc[0]
    )

    days_since_login = int(
        df[
            "Days_Since_Last_Login"
        ].iloc[0]
    )


    if watch_hours < 8:

        reasons.append(
            "Low weekly watch hours"
        )


    if login_frequency < 3:

        reasons.append(
            "Low login frequency"
        )


    if tenure < 6:

        reasons.append(
            "New customer with low tenure"
        )


    if monthly_fee > 700:

        reasons.append(
            "Higher subscription cost"
        )


    if days_since_login > 14:

        reasons.append(
            "Customer has not logged in recently"
        )


    # -----------------------------------------------------
    # DEFAULT REASONS
    # -----------------------------------------------------

    default_reasons = [

        "Customer engagement needs improvement",

        "Customer behavior shows possible churn risk",

        "Regular engagement can improve retention"

    ]


    for reason in default_reasons:

        if len(reasons) >= 3:

            break

        if reason not in reasons:

            reasons.append(reason)


    # -----------------------------------------------------
    # RECOMMENDATION
    # -----------------------------------------------------

    if risk_level == "High":

        recommendation = (

            "Offer a special discount, "
            "recommend personalized content, "
            "and contact the customer through "
            "a retention campaign."

        )

    elif risk_level == "Medium":

        recommendation = (

            "Send personalized recommendations, "
            "loyalty rewards, and engagement "
            "notifications."

        )

    else:

        recommendation = (

            "Maintain regular engagement with "
            "new content and reward customer loyalty."

        )


    # -----------------------------------------------------
    # RESULT
    # -----------------------------------------------------

    return {

        "customer": customer_name,

        "prediction": status,

        "probability": churn_probability,

        "risk_level": risk_level,

        "reason1": reasons[0],

        "reason2": reasons[1],

        "reason3": reasons[2],

        "recommendation": recommendation

    }