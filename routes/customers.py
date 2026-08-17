from flask import Blueprint, render_template, request

import os
import pandas as pd

from services.customer_storage import (
    get_predicted_customers
)


# =========================================================
# BLUEPRINT
# =========================================================

customers_bp = Blueprint(
    "customers",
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

DATASET_DIR = os.path.join(
    BASE_DIR,
    "dataset"
)


# =========================================================
# FIND ORIGINAL DATASET
# =========================================================

def find_dataset():

    if not os.path.exists(
        DATASET_DIR
    ):

        return None

    files = []

    for file in os.listdir(
        DATASET_DIR
    ):

        if file.lower().endswith(
            (
                ".xlsx",
                ".xls",
                ".csv"
            )
        ):

            files.append(
                os.path.join(
                    DATASET_DIR,
                    file
                )
            )

    if not files:
        return None

    # Prefer final dataset
    preferred_names = [
        "Final_Preprocessed_OTT_Dataset.xlsx",
        "OTT_Customer_Churn_Dataset_500_Cleaned.xlsx",
        "OTT_Churn_Dataset_500_Rows.xlsx",
        "OTT_Churn_Dataset.xlsx"
    ]

    for preferred in preferred_names:

        preferred_path = os.path.join(
            DATASET_DIR,
            preferred
        )

        if os.path.exists(
            preferred_path
        ):

            return preferred_path

    return files[0]


# =========================================================
# LOAD ORIGINAL DATASET
# =========================================================

def load_original_dataset():

    dataset_path = find_dataset()

    if dataset_path is None:

        return pd.DataFrame()

    try:

        if dataset_path.lower().endswith(
            ".csv"
        ):

            return pd.read_csv(
                dataset_path
            )

        return pd.read_excel(
            dataset_path,
            engine="openpyxl"
        )

    except Exception as e:

        print(
            "Original dataset error:",
            str(e)
        )

        return pd.DataFrame()


# =========================================================
# FIND COLUMN
# =========================================================

def find_column(
    df,
    possible_names
):

    if df.empty:
        return None

    normalized = {}

    for column in df.columns:

        key = (
            str(column)
            .strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        normalized[key] = column

    # Exact
    for name in possible_names:

        key = (
            str(name)
            .strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        if key in normalized:

            return normalized[key]

    # Partial
    for column in df.columns:

        column_key = (
            str(column)
            .strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        for name in possible_names:

            name_key = (
                str(name)
                .strip()
                .lower()
                .replace(" ", "_")
                .replace("-", "_")
            )

            if (
                name_key in column_key
                or column_key in name_key
            ):

                return column

    return None


# =========================================================
# SAFE VALUE
# =========================================================

def safe_value(
    value,
    default=""
):

    if value is None:
        return default

    try:

        if pd.isna(value):
            return default

    except Exception:
        pass

    return value


# =========================================================
# CONVERT ROW TO CUSTOMER DICTIONARY
# =========================================================

def normalize_customer(
    row,
    source="Dataset"
):

    # -----------------------------------------------------
    # Customer ID
    # -----------------------------------------------------

    customer_id = (
        row.get("Customer_ID")
        or row.get("customer_id")
        or row.get("Customer ID")
        or row.get("customer id")
        or row.get("ID")
        or row.get("id")
        or "Unknown"
    )

    customer_id = str(
        safe_value(
            customer_id,
            "Unknown"
        )
    )

    # -----------------------------------------------------
    # Name
    # -----------------------------------------------------

    name = (
        row.get("Customer_Name")
        or row.get("customer_name")
        or row.get("Name")
        or row.get("name")
    )

    if not name:

        # Most OTT datasets don't have names.
        # So Customer ID is used as display name.
        name = customer_id

    name = str(
        safe_value(
            name,
            customer_id
        )
    )

    # -----------------------------------------------------
    # Platform
    # -----------------------------------------------------

    platform = (
        row.get("OTT_Platform")
        or row.get("Platform")
        or row.get("ott_platform")
        or "Unknown"
    )

    # -----------------------------------------------------
    # Subscription
    # -----------------------------------------------------

    subscription = (
        row.get("Subscription_Plan")
        or row.get("Subscription Plan")
        or row.get("subscription_plan")
        or "Unknown"
    )

    # -----------------------------------------------------
    # Churn
    # -----------------------------------------------------

    churn = (
        row.get("Prediction")
        or row.get("Churn")
        or row.get("Churn_Status")
        or row.get("Customer_Churn")
        or row.get("Churned")
        or "No"
    )

    churn = str(
        safe_value(
            churn,
            "No"
        )
    )

    churn_lower = churn.lower().strip()

    if churn_lower in [
        "yes",
        "1",
        "true",
        "churn",
        "churned"
    ]:

        churn = "Yes"

    else:

        churn = "No"

    # -----------------------------------------------------
    # Probability
    # -----------------------------------------------------

    probability = (
        row.get("Churn_Probability")
        or row.get("Probability")
        or row.get("churn_probability")
        or ""
    )

    probability = safe_value(
        probability,
        ""
    )

    try:

        if probability != "":

            probability = float(
                probability
            )

            probability = round(
                probability,
                2
            )

    except Exception:

        probability = ""

    # -----------------------------------------------------
    # Risk
    # -----------------------------------------------------

    risk = (
        row.get("Risk_Level")
        or row.get("risk_level")
        or row.get("Risk")
        or row.get("risk")
        or ""
    )

    risk = str(
        safe_value(
            risk,
            ""
        )
    )

    if not risk:

        if probability != "":

            if probability >= 70:

                risk = "High Risk"

            elif probability >= 40:

                risk = "Medium Risk"

            else:

                risk = "Low Risk"

        elif churn == "Yes":

            risk = "High Risk"

        else:

            risk = "Low Risk"

    # -----------------------------------------------------
    # Other information
    # -----------------------------------------------------

    age = safe_value(
        row.get("Age"),
        "-"
    )

    gender = safe_value(
        row.get("Gender"),
        "-"
    )

    monthly_fee = safe_value(
        row.get("Monthly_Fee"),
        "-"
    )

    tenure = safe_value(
        row.get("Subscription_Tenure_Months"),
        "-"
    )

    watch_hours = safe_value(
        row.get("Avg_Watch_Hours_Per_Week"),
        "-"
    )

    login_frequency = safe_value(
        row.get("Login_Frequency_Per_Week"),
        "-"
    )

    last_login = safe_value(
        row.get("Days_Since_Last_Login"),
        "-"
    )

    recommendation = safe_value(
        row.get("Recommendation"),
        "Continue regular engagement."
    )

    # -----------------------------------------------------
    # Final dictionary
    # -----------------------------------------------------

    customer = {

        "customer_id": customer_id,

        "name": name,

        "platform": str(
            safe_value(
                platform,
                "Unknown"
            )
        ),

        "subscription": str(
            safe_value(
                subscription,
                "Unknown"
            )
        ),

        "churn": churn,

        "probability": probability,

        "risk_level": risk,

        "age": age,

        "gender": str(
            safe_value(
                gender,
                "-"
            )
        ),

        "monthly_fee": monthly_fee,

        "tenure": tenure,

        "watch_hours": watch_hours,

        "login_frequency": login_frequency,

        "days_since_login": last_login,

        "recommendation": str(
            safe_value(
                recommendation,
                "Continue regular engagement."
            )
        ),

        "source": source

    }

    return customer


# =========================================================
# CUSTOMERS ROUTE
# =========================================================

@customers_bp.route(
    "/customers",
    methods=["GET"]
)
def customers():

    error_message = None

    # =====================================================
    # SEARCH
    # =====================================================

    search_query = request.args.get(
        "search",
        ""
    ).strip()

    # =====================================================
    # LOAD ORIGINAL DATASET
    # =====================================================

    original_df = load_original_dataset()

    customers_list = []

    # =====================================================
    # ORIGINAL DATASET CUSTOMERS
    # =====================================================

    if not original_df.empty:

        try:

            original_df.columns = [
                str(column).strip()
                for column in original_df.columns
            ]

            for _, row in original_df.iterrows():

                customer = normalize_customer(
                    row.to_dict(),
                    source="Dataset"
                )

                customers_list.append(
                    customer
                )

        except Exception as e:

            print(
                "Original customer conversion error:",
                str(e)
            )

    # =====================================================
    # PREDICTED CUSTOMERS
    # =====================================================

    predicted_df = get_predicted_customers()

    if (
        predicted_df is not None
        and not predicted_df.empty
    ):

        try:

            predicted_df.columns = [
                str(column).strip()
                for column in predicted_df.columns
            ]

            for _, row in predicted_df.iterrows():

                customer = normalize_customer(
                    row.to_dict(),
                    source="Prediction"
                )

                customers_list.append(
                    customer
                )

        except Exception as e:

            print(
                "Predicted customer conversion error:",
                str(e)
            )

    # =====================================================
    # REMOVE DUPLICATE CUSTOMER IDs
    # =====================================================

    unique_customers = {}

    for customer in customers_list:

        customer_id = customer.get(
            "customer_id",
            "Unknown"
        )

        # Prediction record should override
        # original dataset record
        unique_customers[
            str(customer_id)
        ] = customer

    customers_list = list(
        unique_customers.values()
    )

    # =====================================================
    # SEARCH
    # =====================================================

    if search_query:

        query = search_query.lower()

        filtered_customers = []

        for customer in customers_list:

            searchable_text = " ".join(
                [
                    str(
                        customer.get(
                            "customer_id",
                            ""
                        )
                    ),
                    str(
                        customer.get(
                            "name",
                            ""
                        )
                    ),
                    str(
                        customer.get(
                            "platform",
                            ""
                        )
                    ),
                    str(
                        customer.get(
                            "subscription",
                            ""
                        )
                    ),
                    str(
                        customer.get(
                            "churn",
                            ""
                        )
                    ),
                    str(
                        customer.get(
                            "risk_level",
                            ""
                        )
                    )
                ]
            ).lower()

            if query in searchable_text:

                filtered_customers.append(
                    customer
                )

        customers_list = filtered_customers

    # =====================================================
    # STATISTICS
    # =====================================================

    total_customers = len(
        customers_list
    )

    churned_customers = sum(
        1
        for customer in customers_list
        if customer.get("churn") == "Yes"
    )

    high_risk_customers = sum(
        1
        for customer in customers_list
        if customer.get("risk_level") == "High Risk"
    )

    prediction_customers = sum(
        1
        for customer in customers_list
        if customer.get("source") == "Prediction"
    )

    # =====================================================
    # RENDER
    # =====================================================

    return render_template(

        "customers.html",

        customers=customers_list,

        total_customers=total_customers,

        churned_customers=churned_customers,

        high_risk_customers=high_risk_customers,

        prediction_customers=prediction_customers,

        search_query=search_query,

        error_message=error_message

    )