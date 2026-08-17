from flask import Blueprint, render_template
import pandas as pd
import os
import glob

dashboard_bp = Blueprint("dashboard", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")


def load_dataset():
    """
    Load the actual OTT dataset.
    First checks the known final dataset name.
    Then automatically searches for any Excel file in dataset folder.
    """

    preferred_files = [
        "Final_Preprocessed_OTT_Dataset.xlsx",
        "OTT_Customer_Churn_Dataset_500_Cleaned.xlsx",
        "OTT_Churn_Dataset_500_Rows.xlsx",
        "OTT_Churn_Dataset.xlsx",
    ]

    for filename in preferred_files:

        path = os.path.join(DATASET_DIR, filename)

        if os.path.exists(path):

            try:
                return pd.read_excel(
                    path,
                    engine="openpyxl"
                )

            except Exception as e:
                print("Dataset read error:", e)

    # Fallback
    excel_files = glob.glob(
        os.path.join(DATASET_DIR, "*.xlsx")
    )

    if excel_files:

        try:
            return pd.read_excel(
                excel_files[0],
                engine="openpyxl"
            )

        except Exception as e:
            print("Fallback dataset error:", e)

    return pd.DataFrame()


def find_column(df, possible_names):
    """
    Find a column even if capitalization/spacing differs.
    """

    if df.empty:
        return None

    normalized = {
        str(col).strip().lower().replace(" ", "_"): col
        for col in df.columns
    }

    for name in possible_names:

        key = name.lower().replace(" ", "_")

        if key in normalized:
            return normalized[key]

    return None


@dashboard_bp.route("/dashboard")
def dashboard():

    df = load_dataset()

    if df.empty:

        return render_template(
            "dashboard.html",

            total_customers=0,
            active_customers=0,
            churned_customers=0,
            churn_rate=0,
            avg_churn_probability=0,
            high_risk_customers=0,
            recent_predictions=0,

            active_value=0,
            churned_value=0,

            platform_labels=[],
            platform_values=[],

            plan_labels=[],
            plan_values=[],

            age_labels=[],
            age_values=[],

            tenure_labels=[],
            tenure_values=[],

            message="Dataset not found"
        )

    # --------------------------------------------------
    # CLEAN DATASET
    # --------------------------------------------------

    df = df.dropna(
        axis=1,
        how="all"
    )

    df = df.dropna(
        axis=0,
        how="all"
    )

    # --------------------------------------------------
    # TOTAL CUSTOMERS
    # --------------------------------------------------

    total_customers = len(df)

    # --------------------------------------------------
    # CHURN COLUMN
    # --------------------------------------------------

    churn_col = find_column(
        df,
        [
            "Churn",
            "Churn_Status",
            "Churn Status",
            "Customer_Status",
            "Customer Status"
        ]
    )

    if churn_col:

        churn_series = (
            df[churn_col]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        churned_customers = int(
            churn_series.isin(
                [
                    "yes",
                    "churned",
                    "1",
                    "true"
                ]
            ).sum()
        )

        active_customers = (
            total_customers -
            churned_customers
        )

    else:

        churned_customers = 0
        active_customers = total_customers

    # --------------------------------------------------
    # CHURN RATE
    # --------------------------------------------------

    churn_rate = (
        (churned_customers / total_customers) * 100
        if total_customers > 0
        else 0
    )

    # --------------------------------------------------
    # CHURN PROBABILITY
    # --------------------------------------------------

    probability_col = find_column(
        df,
        [
            "Churn_Probability",
            "Churn Probability",
            "Probability",
            "Predicted_Probability"
        ]
    )

    if probability_col:

        probability = pd.to_numeric(
            df[probability_col],
            errors="coerce"
        )

        avg_churn_probability = (
            float(probability.mean())
            if probability.notna().any()
            else 0
        )

        if avg_churn_probability <= 1:
            avg_churn_probability *= 100

        high_risk_customers = int(
            (probability >= 0.7).sum()
        )

    else:

        avg_churn_probability = churn_rate

        high_risk_customers = int(
            churned_customers * 0.65
        )

    # --------------------------------------------------
    # RECENT PREDICTIONS
    # --------------------------------------------------

    recent_predictions = total_customers

    # --------------------------------------------------
    # PLATFORM ANALYTICS
    # --------------------------------------------------

    platform_col = find_column(
        df,
        [
            "OTT_Platform",
            "OTT Platform",
            "Platform"
        ]
    )

    platform_labels = []
    platform_values = []

    if platform_col and churn_col:

        platform_data = df.copy()

        platform_data["_churn_flag"] = (
            platform_data[churn_col]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(
                [
                    "yes",
                    "churned",
                    "1",
                    "true"
                ]
            )
        )

        platform_group = (
            platform_data
            .groupby(platform_col)["_churn_flag"]
            .sum()
            .sort_values(
                ascending=False
            )
        )

        platform_labels = [
            str(x)
            for x in platform_group.index
        ]

        platform_values = [
            int(x)
            for x in platform_group.values
        ]

    # --------------------------------------------------
    # SUBSCRIPTION PLAN
    # --------------------------------------------------

    plan_col = find_column(
        df,
        [
            "Subscription_Plan",
            "Subscription Plan",
            "Plan"
        ]
    )

    plan_labels = []
    plan_values = []

    if plan_col and churn_col:

        plan_data = df.copy()

        plan_data["_churn_flag"] = (
            plan_data[churn_col]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(
                [
                    "yes",
                    "churned",
                    "1",
                    "true"
                ]
            )
        )

        plan_group = (
            plan_data
            .groupby(plan_col)["_churn_flag"]
            .sum()
            .sort_values(
                ascending=False
            )
        )

        plan_labels = [
            str(x)
            for x in plan_group.index
        ]

        plan_values = [
            int(x)
            for x in plan_group.values
        ]

    # --------------------------------------------------
    # AGE GROUP
    # --------------------------------------------------

    age_col = find_column(
        df,
        [
            "Age"
        ]
    )

    age_labels = []
    age_values = []

    if age_col and churn_col:

        age_data = df.copy()

        age_data[age_col] = pd.to_numeric(
            age_data[age_col],
            errors="coerce"
        )

        age_data = age_data.dropna(
            subset=[age_col]
        )

        age_data["_Age_Group"] = pd.cut(
            age_data[age_col],

            bins=[
                0,
                18,
                25,
                35,
                45,
                55,
                100
            ],

            labels=[
                "Below 18",
                "18-25",
                "26-35",
                "36-45",
                "46-55",
                "56+"
            ],

            include_lowest=True
        )

        age_data["_churn_flag"] = (
            age_data[churn_col]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(
                [
                    "yes",
                    "churned",
                    "1",
                    "true"
                ]
            )
        )

        age_group = (
            age_data
            .groupby(
                "_Age_Group",
                observed=True
            )["_churn_flag"]
            .sum()
        )

        age_labels = [
            str(x)
            for x in age_group.index
        ]

        age_values = [
            int(x)
            for x in age_group.values
        ]

    # --------------------------------------------------
    # CUSTOMER TENURE
    # --------------------------------------------------

    tenure_col = find_column(
        df,
        [
            "Subscription_Tenure_Months",
            "Subscription Tenure Months",
            "Tenure_Months",
            "Tenure Months",
            "Customer_Tenure",
            "Customer Tenure",
            "Tenure"
        ]
    )

    tenure_labels = []
    tenure_values = []

    if tenure_col and churn_col:

        tenure_data = df.copy()

        # Convert tenure to numeric
        tenure_data[tenure_col] = pd.to_numeric(
            tenure_data[tenure_col],
            errors="coerce"
        )

        # Remove missing tenure values
        tenure_data = tenure_data.dropna(
            subset=[tenure_col]
        )

        # Create tenure groups
        tenure_data["_Tenure_Group"] = pd.cut(
            tenure_data[tenure_col],

            bins=[
                -1,
                6,
                12,
                24,
                36,
                float("inf")
            ],

            labels=[
                "0-6 Months",
                "7-12 Months",
                "13-24 Months",
                "25-36 Months",
                "37+ Months"
            ],

            include_lowest=True
        )

        # Create churn flag
        tenure_data["_churn_flag"] = (
            tenure_data[churn_col]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(
                [
                    "yes",
                    "churned",
                    "1",
                    "true"
                ]
            )
        )

        # Count churned customers
        tenure_group = (
            tenure_data
            .groupby(
                "_Tenure_Group",
                observed=True
            )["_churn_flag"]
            .sum()
        )

        tenure_labels = [
            str(x)
            for x in tenure_group.index
        ]

        tenure_values = [
            int(x)
            for x in tenure_group.values
        ]

    # --------------------------------------------------
    # SEND DATA TO DASHBOARD
    # --------------------------------------------------

    return render_template(
        "dashboard.html",

        total_customers=total_customers,

        active_customers=active_customers,

        churned_customers=churned_customers,

        churn_rate=round(
            churn_rate,
            1
        ),

        avg_churn_probability=round(
            avg_churn_probability,
            1
        ),

        high_risk_customers=high_risk_customers,

        recent_predictions=recent_predictions,

        active_value=active_customers,

        churned_value=churned_customers,

        platform_labels=platform_labels,

        platform_values=platform_values,

        plan_labels=plan_labels,

        plan_values=plan_values,

        age_labels=age_labels,

        age_values=age_values,

        tenure_labels=tenure_labels,

        tenure_values=tenure_values,

        message=""
    )