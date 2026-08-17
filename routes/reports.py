from flask import Blueprint, render_template
import pandas as pd
import os


# =========================================================
# BLUEPRINT
# =========================================================

reports_bp = Blueprint("reports", __name__)


# =========================================================
# PROJECT PATH
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATASET_FOLDER = os.path.join(
    BASE_DIR,
    "dataset"
)


# =========================================================
# FIND DATASET
# =========================================================

def find_dataset():

    if not os.path.exists(DATASET_FOLDER):
        return None

    files = []

    for file in os.listdir(DATASET_FOLDER):

        if file.lower().endswith(
            (".xlsx", ".xls", ".csv")
        ):
            files.append(
                os.path.join(
                    DATASET_FOLDER,
                    file
                )
            )

    if not files:
        return None

    # Select dataset containing OTT/churn related columns
    best_file = None
    best_score = -1

    for file_path in files:

        try:

            if file_path.lower().endswith(".csv"):

                sample = pd.read_csv(
                    file_path,
                    nrows=5
                )

            else:

                sample = pd.read_excel(
                    file_path,
                    engine="openpyxl",
                    nrows=5
                )

            columns = [
                str(col).strip().lower()
                for col in sample.columns
            ]

            score = 0

            keywords = [
                "churn",
                "customer",
                "platform",
                "subscription",
                "watch"
            ]

            for keyword in keywords:

                if any(
                    keyword in column
                    for column in columns
                ):
                    score += 1

            if score > best_score:

                best_score = score
                best_file = file_path

        except Exception:
            continue

    if best_file is None:
        best_file = files[0]

    return best_file


# =========================================================
# FIND COLUMN
# =========================================================

def find_column(df, possible_names):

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

    # Exact match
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

    # Partial match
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
# CREATE CHURN FLAG
# =========================================================

def create_churn_flag(df, churn_column):

    result = pd.Series(
        0,
        index=df.index,
        dtype=int
    )

    if churn_column is None:
        return result

    raw = df[churn_column]

    numeric = pd.to_numeric(
        raw,
        errors="coerce"
    )

    result.loc[numeric == 1] = 1

    text = (
        raw
        .astype(str)
        .str.strip()
        .str.lower()
    )

    churn_values = {
        "yes",
        "y",
        "true",
        "churn",
        "churned",
        "1",
        "left",
        "inactive"
    }

    result.loc[
        text.isin(churn_values)
    ] = 1

    return result


# =========================================================
# SAFE ROUND
# =========================================================

def safe_round(value, digits=1):

    try:

        if pd.isna(value):
            return 0

        return round(
            float(value),
            digits
        )

    except Exception:

        return 0


# =========================================================
# REPORT ROUTE
# =========================================================

@reports_bp.route("/reports")
def reports():

    # =====================================================
    # DEFAULT VALUES
    # =====================================================

    total_customers = 0
    active_customers = 0
    churned_customers = 0
    churn_rate = 0

    average_watch_hours = 0
    average_satisfaction = 0
    average_tenure = 0

    failed_payment_customers = 0
    high_support_customers = 0
    inactive_customers = 0

    top_churn_driver = "Not available"

    findings = []
    recommendations = []

    error_message = None

    # =====================================================
    # LOAD DATASET
    # =====================================================

    try:

        dataset_path = find_dataset()

        if dataset_path is None:

            raise FileNotFoundError(
                "No suitable dataset found."
            )

        if dataset_path.lower().endswith(".csv"):

            df = pd.read_csv(
                dataset_path
            )

        else:

            df = pd.read_excel(
                dataset_path,
                engine="openpyxl"
            )

        df.columns = [
            str(column).strip()
            for column in df.columns
        ]

        # =================================================
        # FIND IMPORTANT COLUMNS
        # =================================================

        churn_col = find_column(
            df,
            [
                "Churn",
                "Churn_Status",
                "Customer_Churn",
                "Churned",
                "Is_Churn",
                "Churn_Flag"
            ]
        )

        watch_col = find_column(
            df,
            [
                "Avg_Watch_Hours_Per_Week",
                "Average_Watch_Hours_Per_Week",
                "Watch_Hours_Per_Week",
                "Avg Watch Hours Per Week",
                "Watch_Hours"
            ]
        )

        satisfaction_col = find_column(
            df,
            [
                "Customer_Satisfaction",
                "Satisfaction",
                "Customer Satisfaction"
            ]
        )

        tenure_col = find_column(
            df,
            [
                "Subscription_Tenure_Months",
                "Subscription Tenure Months",
                "Tenure_Months",
                "Subscription_Tenure"
            ]
        )

        payment_col = find_column(
            df,
            [
                "Failed_Payments_Last_6_Months",
                "Failed Payments Last 6 Months",
                "Failed_Payments"
            ]
        )

        support_col = find_column(
            df,
            [
                "Customer_Support_Tickets",
                "Support_Tickets",
                "Customer Support Tickets"
            ]
        )

        login_col = find_column(
            df,
            [
                "Days_Since_Last_Login",
                "Days Since Last Login",
                "Inactive_Days"
            ]
        )

        # =================================================
        # CHURN
        # =================================================

        df["_Report_Churn"] = create_churn_flag(
            df,
            churn_col
        )

        total_customers = int(
            len(df)
        )

        churned_customers = int(
            df["_Report_Churn"].sum()
        )

        active_customers = int(
            total_customers
            - churned_customers
        )

        if total_customers > 0:

            churn_rate = safe_round(
                (
                    churned_customers
                    / total_customers
                ) * 100,
                1
            )

        # =================================================
        # WATCH HOURS
        # =================================================

        if watch_col is not None:

            watch = pd.to_numeric(
                df[watch_col],
                errors="coerce"
            )

            average_watch_hours = safe_round(
                watch.mean(),
                1
            )

        # =================================================
        # SATISFACTION
        # =================================================

        if satisfaction_col is not None:

            satisfaction = pd.to_numeric(
                df[satisfaction_col],
                errors="coerce"
            )

            average_satisfaction = safe_round(
                satisfaction.mean(),
                1
            )

        # =================================================
        # TENURE
        # =================================================

        if tenure_col is not None:

            tenure = pd.to_numeric(
                df[tenure_col],
                errors="coerce"
            )

            average_tenure = safe_round(
                tenure.mean(),
                1
            )

        # =================================================
        # PAYMENT ISSUES
        # =================================================

        if payment_col is not None:

            payments = pd.to_numeric(
                df[payment_col],
                errors="coerce"
            ).fillna(0)

            failed_payment_customers = int(
                (
                    payments > 0
                ).sum()
            )

        # =================================================
        # SUPPORT ISSUES
        # =================================================

        if support_col is not None:

            support = pd.to_numeric(
                df[support_col],
                errors="coerce"
            ).fillna(0)

            # Customers with 3 or more tickets
            high_support_customers = int(
                (
                    support >= 3
                ).sum()
            )

        # =================================================
        # INACTIVITY
        # =================================================

        if login_col is not None:

            login_days = pd.to_numeric(
                df[login_col],
                errors="coerce"
            ).fillna(0)

            # 30+ days without login
            inactive_customers = int(
                (
                    login_days >= 30
                ).sum()
            )

        # =================================================
        # FIND CHURN-ASSOCIATED FACTORS
        # =================================================

        driver_scores = {}

        # -------------------------------------------------
        # Failed Payments
        # -------------------------------------------------

        if payment_col is not None:

            payments = pd.to_numeric(
                df[payment_col],
                errors="coerce"
            ).fillna(0)

            churn_payment = (
                payments[
                    df["_Report_Churn"] == 1
                ].mean()
            )

            active_payment = (
                payments[
                    df["_Report_Churn"] == 0
                ].mean()
            )

            difference = (
                churn_payment
                - active_payment
            )

            driver_scores[
                "Failed Payments"
            ] = max(
                float(difference),
                0
            )

        # -------------------------------------------------
        # Buffering Issues
        # -------------------------------------------------

        buffering_col = find_column(
            df,
            [
                "Buffering_Issues",
                "Buffering Issues",
                "Buffering"
            ]
        )

        if buffering_col is not None:

            buffering = pd.to_numeric(
                df[buffering_col],
                errors="coerce"
            ).fillna(0)

            churn_buffer = (
                buffering[
                    df["_Report_Churn"] == 1
                ].mean()
            )

            active_buffer = (
                buffering[
                    df["_Report_Churn"] == 0
                ].mean()
            )

            difference = (
                churn_buffer
                - active_buffer
            )

            driver_scores[
                "Buffering Issues"
            ] = max(
                float(difference),
                0
            )

        # -------------------------------------------------
        # Satisfaction
        # -------------------------------------------------

        if satisfaction_col is not None:

            satisfaction = pd.to_numeric(
                df[satisfaction_col],
                errors="coerce"
            )

            churn_sat = (
                satisfaction[
                    df["_Report_Churn"] == 1
                ].mean()
            )

            active_sat = (
                satisfaction[
                    df["_Report_Churn"] == 0
                ].mean()
            )

            difference = (
                active_sat
                - churn_sat
            )

            driver_scores[
                "Low Satisfaction"
            ] = max(
                float(difference),
                0
            )

        # -------------------------------------------------
        # Engagement
        # -------------------------------------------------

        if watch_col is not None:

            watch = pd.to_numeric(
                df[watch_col],
                errors="coerce"
            )

            churn_watch = (
                watch[
                    df["_Report_Churn"] == 1
                ].mean()
            )

            active_watch = (
                watch[
                    df["_Report_Churn"] == 0
                ].mean()
            )

            difference = (
                active_watch
                - churn_watch
            )

            driver_scores[
                "Low Engagement"
            ] = max(
                float(difference),
                0
            )

        # -------------------------------------------------
        # Support
        # -------------------------------------------------

        if support_col is not None:

            support = pd.to_numeric(
                df[support_col],
                errors="coerce"
            ).fillna(0)

            churn_support = (
                support[
                    df["_Report_Churn"] == 1
                ].mean()
            )

            active_support = (
                support[
                    df["_Report_Churn"] == 0
                ].mean()
            )

            difference = (
                churn_support
                - active_support
            )

            driver_scores[
                "Support Issues"
            ] = max(
                float(difference),
                0
            )

        # -------------------------------------------------
        # Inactivity
        # -------------------------------------------------

        if login_col is not None:

            login = pd.to_numeric(
                df[login_col],
                errors="coerce"
            ).fillna(0)

            churn_login = (
                login[
                    df["_Report_Churn"] == 1
                ].mean()
            )

            active_login = (
                login[
                    df["_Report_Churn"] == 0
                ].mean()
            )

            difference = (
                churn_login
                - active_login
            )

            driver_scores[
                "Long Inactivity"
            ] = max(
                float(difference),
                0
            )

        # =================================================
        # TOP DRIVER
        # =================================================

        if driver_scores:

            top_churn_driver = max(
                driver_scores,
                key=driver_scores.get
            )

        # =================================================
        # DATA-DRIVEN FINDINGS
        # =================================================

        findings.append(
            f"{churn_rate}% of customers in the dataset "
            f"are classified as churned."
        )

        if watch_col is not None:

            churn_watch = safe_round(
                pd.to_numeric(
                    df.loc[
                        df["_Report_Churn"] == 1,
                        watch_col
                    ],
                    errors="coerce"
                ).mean(),
                1
            )

            active_watch = safe_round(
                pd.to_numeric(
                    df.loc[
                        df["_Report_Churn"] == 0,
                        watch_col
                    ],
                    errors="coerce"
                ).mean(),
                1
            )

            findings.append(
                f"Average weekly watch time is "
                f"{active_watch} hours for active customers "
                f"and {churn_watch} hours for churned customers."
            )

        if payment_col is not None:

            findings.append(
                f"{failed_payment_customers} customers "
                f"have at least one failed payment."
            )

        if satisfaction_col is not None:

            findings.append(
                f"Average customer satisfaction score "
                f"is {average_satisfaction}."
            )

        if login_col is not None:

            findings.append(
                f"{inactive_customers} customers "
                f"have not logged in for 30 or more days."
            )

        # =================================================
        # RECOMMENDATIONS
        # =================================================

        if payment_col is not None:

            recommendations.append(
                {
                    "title": "Payment Recovery",
                    "description":
                        "Prioritize customers with repeated "
                        "payment failures and provide payment "
                        "reminders or payment-method updates."
                }
            )

        if watch_col is not None:

            recommendations.append(
                {
                    "title": "Improve Engagement",
                    "description":
                        "Use personalized content recommendations "
                        "and re-engagement campaigns for low-usage customers."
                }
            )

        if satisfaction_col is not None:

            recommendations.append(
                {
                    "title": "Improve Customer Experience",
                    "description":
                        "Identify low-satisfaction customers and "
                        "prioritize feedback collection and support follow-up."
                }
            )

        if login_col is not None:

            recommendations.append(
                {
                    "title": "Re-engage Inactive Customers",
                    "description":
                        "Target customers with long periods since "
                        "their last login using personalized notifications."
                }
            )

        if support_col is not None:

            recommendations.append(
                {
                    "title": "Prioritize Support Issues",
                    "description":
                        "Escalate customers with repeated support "
                        "tickets and unresolved service issues."
                }
            )

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        error_message = str(e)

        print()
        print("=" * 60)
        print("REPORT ERROR")
        print("=" * 60)
        print(error_message)
        print("=" * 60)

    # =====================================================
    # RENDER
    # =====================================================

    return render_template(

        "reports.html",

        total_customers=int(
            total_customers
        ),

        active_customers=int(
            active_customers
        ),

        churned_customers=int(
            churned_customers
        ),

        churn_rate=float(
            churn_rate
        ),

        average_watch_hours=float(
            average_watch_hours
        ),

        average_satisfaction=float(
            average_satisfaction
        ),

        average_tenure=float(
            average_tenure
        ),

        failed_payment_customers=int(
            failed_payment_customers
        ),

        high_support_customers=int(
            high_support_customers
        ),

        inactive_customers=int(
            inactive_customers
        ),

        top_churn_driver=str(
            top_churn_driver
        ),

        findings=findings,

        recommendations=recommendations,

        error_message=error_message

    )