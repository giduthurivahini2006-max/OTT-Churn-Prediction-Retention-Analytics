from flask import Blueprint, render_template
import pandas as pd
import numpy as np
import os


# =========================================================
# BLUEPRINT
# =========================================================

analytics_bp = Blueprint("analytics", __name__)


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
        raise FileNotFoundError(
            "Dataset folder not found: " + DATASET_FOLDER
        )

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
        raise FileNotFoundError(
            "No Excel or CSV dataset found."
        )

    best_file = None
    best_score = -1

    important_words = [
        "churn",
        "age",
        "ott",
        "platform",
        "subscription",
        "plan",
        "watch",
        "payment",
        "satisfaction",
        "support",
        "tenure"
    ]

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

            for word in important_words:

                if any(
                    word in col
                    for col in columns
                ):
                    score += 1

            if score > best_score:

                best_score = score
                best_file = file_path

        except Exception:
            continue

    if best_file is None:
        best_file = files[0]

    print("=" * 70)
    print("ANALYTICS DATASET")
    print(best_file)
    print("=" * 70)

    return best_file


# =========================================================
# FIND COLUMN
# =========================================================

def find_column(df, names):

    normalized = {}

    for col in df.columns:

        key = (
            str(col)
            .strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        normalized[key] = col

    # Exact match
    for name in names:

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
    for col in df.columns:

        col_key = (
            str(col)
            .strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        for name in names:

            name_key = (
                str(name)
                .strip()
                .lower()
                .replace(" ", "_")
                .replace("-", "_")
            )

            if (
                name_key in col_key
                or col_key in name_key
            ):
                return col

    return None


# =========================================================
# CHURN FLAG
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

    # Numeric values
    numeric = pd.to_numeric(
        raw,
        errors="coerce"
    )

    result.loc[numeric == 1] = 1

    # Text values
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
# SAFE NUMBER
# =========================================================

def safe_float(value, default=0):

    try:

        if pd.isna(value):
            return default

        value = float(value)

        if np.isnan(value) or np.isinf(value):
            return default

        return value

    except Exception:

        return default


# =========================================================
# SAFE STRING
# =========================================================

def safe_string(value):

    if pd.isna(value):
        return "Unknown"

    return str(value)


# =========================================================
# ANALYTICS ROUTE
# =========================================================

@analytics_bp.route("/analytics")
def analytics():

    # =====================================================
    # DEFAULT VARIABLES
    # =====================================================

    total_customers = 0
    active_customers = 0
    churned_customers = 0
    churn_rate = 0

    avg_watch_hours = 0
    avg_login_frequency = 0
    avg_satisfaction = 0
    avg_inactive_days = 0

    # -----------------------------------------------------
    # CHURN DRIVERS
    # -----------------------------------------------------

    churn_drivers_labels = []
    churn_drivers_values = []

    # -----------------------------------------------------
    # ENGAGEMENT
    # -----------------------------------------------------

    engagement_labels = [
        "Active",
        "Churned"
    ]

    engagement_values = [
        0,
        0
    ]

    engagement_watch_values = [
        0,
        0
    ]

    engagement_login_values = [
        0,
        0
    ]

    # -----------------------------------------------------
    # SATISFACTION
    # -----------------------------------------------------

    satisfaction_labels = []
    satisfaction_active_values = []
    satisfaction_churned_values = []

    # -----------------------------------------------------
    # TENURE
    # -----------------------------------------------------

    tenure_labels = [
        "0-3 Months",
        "4-6 Months",
        "7-12 Months",
        "13-24 Months",
        "25+ Months"
    ]

    tenure_values = [
        0,
        0,
        0,
        0,
        0
    ]

    # -----------------------------------------------------
    # PAYMENT
    # -----------------------------------------------------

    payment_labels = []
    payment_values = []

    payment_churn_labels = []
    payment_churn_values = []

    # -----------------------------------------------------
    # RISK MATRIX
    # -----------------------------------------------------

    risk_labels = [
        "High Risk / Low Engagement",
        "High Risk / High Engagement",
        "Low Risk / Low Engagement",
        "Low Risk / High Engagement"
    ]

    risk_values = [
        0,
        0,
        0,
        0
    ]

    # -----------------------------------------------------
    # INSIGHTS
    # -----------------------------------------------------

    insight_messages = []

    action_messages = []

    error_message = None

    # =====================================================
    # LOAD DATASET
    # =====================================================

    try:

        dataset_path = find_dataset()

        if dataset_path.lower().endswith(".csv"):

            df = pd.read_csv(
                dataset_path
            )

        else:

            df = pd.read_excel(
                dataset_path,
                engine="openpyxl"
            )

        # =================================================
        # CLEAN COLUMNS
        # =================================================

        df.columns = [
            str(col).strip()
            for col in df.columns
        ]

        print()
        print("DATASET SHAPE:", df.shape)
        print("DATASET COLUMNS:")
        print(list(df.columns))
        print()

        total_customers = int(
            len(df)
        )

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
                "Watch_Hours",
                "Average_Watch_Hours"
            ]
        )

        login_col = find_column(
            df,
            [
                "Login_Frequency_Per_Week",
                "Login Frequency Per Week",
                "Login_Frequency"
            ]
        )

        satisfaction_col = find_column(
            df,
            [
                "Customer_Satisfaction",
                "Customer Satisfaction",
                "Satisfaction"
            ]
        )

        tenure_col = find_column(
            df,
            [
                "Subscription_Tenure_Months",
                "Subscription Tenure Months",
                "Subscription_Tenure",
                "Tenure_Months"
            ]
        )

        payment_status_col = find_column(
            df,
            [
                "Payment_Status",
                "Payment Status"
            ]
        )

        failed_payment_col = find_column(
            df,
            [
                "Failed_Payments_Last_6_Months",
                "Failed Payments Last 6 Months",
                "Failed_Payments"
            ]
        )

        buffering_col = find_column(
            df,
            [
                "Buffering_Issues",
                "Buffering Issues",
                "Buffering"
            ]
        )

        support_col = find_column(
            df,
            [
                "Customer_Support_Tickets",
                "Customer Support Tickets",
                "Support_Tickets"
            ]
        )

        inactive_col = find_column(
            df,
            [
                "Days_Since_Last_Login",
                "Days Since Last Login",
                "Days_Inactive"
            ]
        )

        engagement_col = find_column(
            df,
            [
                "Engagement_Score",
                "Engagement Score",
                "Engagement"
            ]
        )

        # =================================================
        # CHURN FLAG
        # =================================================

        df["_Analytics_Churn"] = create_churn_flag(
            df,
            churn_col
        )

        churned_customers = int(
            df["_Analytics_Churn"].sum()
        )

        active_customers = int(
            total_customers
            - churned_customers
        )

        if total_customers > 0:

            churn_rate = round(
                (
                    churned_customers
                    /
                    total_customers
                ) * 100,
                1
            )

        # =================================================
        # NUMERIC COLUMNS
        # =================================================

        if watch_col:

            watch_numeric = pd.to_numeric(
                df[watch_col],
                errors="coerce"
            )

            avg_watch_hours = round(
                safe_float(
                    watch_numeric.mean()
                ),
                1
            )

        else:

            watch_numeric = pd.Series(
                0,
                index=df.index,
                dtype=float
            )

        if login_col:

            login_numeric = pd.to_numeric(
                df[login_col],
                errors="coerce"
            )

            avg_login_frequency = round(
                safe_float(
                    login_numeric.mean()
                ),
                1
            )

        else:

            login_numeric = pd.Series(
                0,
                index=df.index,
                dtype=float
            )

        if satisfaction_col:

            satisfaction_numeric = pd.to_numeric(
                df[satisfaction_col],
                errors="coerce"
            )

            avg_satisfaction = round(
                safe_float(
                    satisfaction_numeric.mean()
                ),
                1
            )

        else:

            satisfaction_numeric = pd.Series(
                0,
                index=df.index,
                dtype=float
            )

        if inactive_col:

            inactive_numeric = pd.to_numeric(
                df[inactive_col],
                errors="coerce"
            )

            avg_inactive_days = round(
                safe_float(
                    inactive_numeric.mean()
                ),
                1
            )

        else:

            inactive_numeric = pd.Series(
                0,
                index=df.index,
                dtype=float
            )

        # =================================================
        # 1. CHURN DRIVERS
        # =================================================
        #
        # This is NOT a causal model.
        # It ranks numerical variables according to
        # their association with churn.
        # =================================================

        driver_columns = []

        if failed_payment_col:
            driver_columns.append(
                (
                    "Failed Payments",
                    failed_payment_col
                )
            )

        if buffering_col:
            driver_columns.append(
                (
                    "Buffering Issues",
                    buffering_col
                )
            )

        if satisfaction_col:
            driver_columns.append(
                (
                    "Customer Satisfaction",
                    satisfaction_col
                )
            )

        if engagement_col:
            driver_columns.append(
                (
                    "Engagement Score",
                    engagement_col
                )
            )

        if support_col:
            driver_columns.append(
                (
                    "Support Tickets",
                    support_col
                )
            )

        if inactive_col:
            driver_columns.append(
                (
                    "Days Since Last Login",
                    inactive_col
                )
            )

        driver_results = []

        for label, column in driver_columns:

            numeric_values = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            temp = pd.DataFrame(
                {
                    "value": numeric_values,
                    "churn": df["_Analytics_Churn"]
                }
            ).dropna()

            if len(temp) < 3:
                continue

            try:

                correlation = temp[
                    "value"
                ].corr(
                    temp["churn"]
                )

                if pd.isna(correlation):
                    correlation = 0

                score = abs(
                    float(correlation)
                )

                driver_results.append(
                    (
                        label,
                        round(
                            score * 100,
                            1
                        )
                    )
                )

            except Exception:
                continue

        driver_results.sort(
            key=lambda x: x[1],
            reverse=True
        )

        churn_drivers_labels = [
            item[0]
            for item in driver_results
        ]

        churn_drivers_values = [
            item[1]
            for item in driver_results
        ]

        # =================================================
        # 2. ENGAGEMENT VS CHURN
        # =================================================

        active_mask = (
            df["_Analytics_Churn"] == 0
        )

        churn_mask = (
            df["_Analytics_Churn"] == 1
        )

        if watch_col:

            active_watch = pd.to_numeric(
                df.loc[
                    active_mask,
                    watch_col
                ],
                errors="coerce"
            )

            churn_watch = pd.to_numeric(
                df.loc[
                    churn_mask,
                    watch_col
                ],
                errors="coerce"
            )

            engagement_watch_values = [
                round(
                    safe_float(
                        active_watch.mean()
                    ),
                    1
                ),
                round(
                    safe_float(
                        churn_watch.mean()
                    ),
                    1
                )
            ]

        if login_col:

            active_login = pd.to_numeric(
                df.loc[
                    active_mask,
                    login_col
                ],
                errors="coerce"
            )

            churn_login = pd.to_numeric(
                df.loc[
                    churn_mask,
                    login_col
                ],
                errors="coerce"
            )

            engagement_login_values = [
                round(
                    safe_float(
                        active_login.mean()
                    ),
                    1
                ),
                round(
                    safe_float(
                        churn_login.mean()
                    ),
                    1
                )
            ]

        # =================================================
        # 3. SATISFACTION VS CHURN
        # =================================================

        if satisfaction_col:

            satisfaction_numeric = pd.to_numeric(
                df[satisfaction_col],
                errors="coerce"
            )

            # Create 3 understandable groups
            def satisfaction_group(value):

                if pd.isna(value):
                    return "Unknown"

                if value <= 2:
                    return "Low"

                if value <= 3:
                    return "Medium"

                return "High"

            satisfaction_groups = (
                satisfaction_numeric
                .apply(satisfaction_group)
            )

            order = [
                "Low",
                "Medium",
                "High"
            ]

            for group in order:

                mask = (
                    satisfaction_groups
                    == group
                )

                satisfaction_labels.append(
                    group
                )

                satisfaction_active_values.append(
                    int(
                        (
                            mask
                            &
                            active_mask
                        ).sum()
                    )
                )

                satisfaction_churned_values.append(
                    int(
                        (
                            mask
                            &
                            churn_mask
                        ).sum()
                    )
                )

        # =================================================
        # 4. TENURE VS CHURN
        # =================================================

        if tenure_col:

            tenure_numeric = pd.to_numeric(
                df[tenure_col],
                errors="coerce"
            )

            tenure_conditions = [

                (
                    tenure_numeric >= 0
                )
                &
                (
                    tenure_numeric <= 3
                ),

                (
                    tenure_numeric >= 4
                )
                &
                (
                    tenure_numeric <= 6
                ),

                (
                    tenure_numeric >= 7
                )
                &
                (
                    tenure_numeric <= 12
                ),

                (
                    tenure_numeric >= 13
                )
                &
                (
                    tenure_numeric <= 24
                ),

                (
                    tenure_numeric >= 25
                )
            ]

            tenure_values = []

            for condition in tenure_conditions:

                total_group = int(
                    condition.sum()
                )

                churn_group = int(
                    (
                        condition
                        &
                        churn_mask
                    ).sum()
                )

                if total_group > 0:

                    rate = round(
                        (
                            churn_group
                            /
                            total_group
                        ) * 100,
                        1
                    )

                else:

                    rate = 0

                tenure_values.append(
                    rate
                )

        # =================================================
        # 5. PAYMENT HEALTH
        # =================================================

        if payment_status_col:

            payment_series = (
                df[payment_status_col]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
            )

            payment_counts = (
                payment_series
                .value_counts()
                .head(6)
            )

            payment_labels = [
                safe_string(x)
                for x in payment_counts.index
            ]

            payment_values = [
                int(x)
                for x in payment_counts.values
            ]

        # Failed payment groups
        if failed_payment_col:

            failed_numeric = pd.to_numeric(
                df[failed_payment_col],
                errors="coerce"
            ).fillna(0)

            payment_churn_labels = [
                "0 Failures",
                "1 Failure",
                "2 Failures",
                "3+ Failures"
            ]

            conditions = [

                failed_numeric == 0,

                failed_numeric == 1,

                failed_numeric == 2,

                failed_numeric >= 3

            ]

            for condition in conditions:

                total_group = int(
                    condition.sum()
                )

                churn_group = int(
                    (
                        condition
                        &
                        churn_mask
                    ).sum()
                )

                if total_group > 0:

                    rate = round(
                        (
                            churn_group
                            /
                            total_group
                        ) * 100,
                        1
                    )

                else:

                    rate = 0

                payment_churn_values.append(
                    rate
                )

        # =================================================
        # 6. RETENTION RISK MATRIX
        # =================================================
        #
        # Uses engagement + churn association.
        # This is a segmentation view, not a model output.
        # =================================================

        if watch_col:

            engagement_metric = pd.to_numeric(
                df[watch_col],
                errors="coerce"
            )

        elif login_col:

            engagement_metric = pd.to_numeric(
                df[login_col],
                errors="coerce"
            )

        else:

            engagement_metric = pd.Series(
                0,
                index=df.index,
                dtype=float
            )

        median_engagement = safe_float(
            engagement_metric.median()
        )

        # Simple risk score based on available signals

        risk_score = pd.Series(
            0.0,
            index=df.index
        )

        if failed_payment_col:

            failed_numeric = pd.to_numeric(
                df[failed_payment_col],
                errors="coerce"
            ).fillna(0)

            risk_score += np.where(
                failed_numeric >= 2,
                2,
                np.where(
                    failed_numeric == 1,
                    1,
                    0
                )
            )

        if inactive_col:

            inactive_numeric = pd.to_numeric(
                df[inactive_col],
                errors="coerce"
            ).fillna(0)

            risk_score += np.where(
                inactive_numeric >= 30,
                2,
                np.where(
                    inactive_numeric >= 14,
                    1,
                    0
                )
            )

        if satisfaction_col:

            satisfaction_numeric = pd.to_numeric(
                df[satisfaction_col],
                errors="coerce"
            ).fillna(
                satisfaction_numeric.median()
            )

            risk_score += np.where(
                satisfaction_numeric <= 2,
                2,
                np.where(
                    satisfaction_numeric <= 3,
                    1,
                    0
                )
            )

        if buffering_col:

            buffering_numeric = pd.to_numeric(
                df[buffering_col],
                errors="coerce"
            ).fillna(0)

            risk_score += np.where(
                buffering_numeric >= 3,
                2,
                np.where(
                    buffering_numeric >= 1,
                    1,
                    0
                )
            )

        high_risk = (
            risk_score >= 2
        )

        high_engagement = (
            engagement_metric
            >=
            median_engagement
        )

        risk_values = [

            int(
                (
                    high_risk
                    &
                    (~high_engagement)
                ).sum()
            ),

            int(
                (
                    high_risk
                    &
                    high_engagement
                ).sum()
            ),

            int(
                (
                    (~high_risk)
                    &
                    (~high_engagement)
                ).sum()
            ),

            int(
                (
                    (~high_risk)
                    &
                    high_engagement
                ).sum()
            )

        ]

        # =================================================
        # 7. AUTOMATIC INSIGHTS
        # =================================================

        # Engagement insight
        if watch_col:

            active_avg = (
                engagement_watch_values[0]
            )

            churn_avg = (
                engagement_watch_values[1]
            )

            if churn_avg < active_avg:

                insight_messages.append(
                    "Churned customers have lower "
                    "average weekly watch hours "
                    "than active customers."
                )

                action_messages.append(
                    "Target low-watch customers "
                    "with personalized content "
                    "recommendations and re-engagement campaigns."
                )

            elif churn_avg > active_avg:

                insight_messages.append(
                    "Churned customers show higher "
                    "average watch hours than active customers."
                )

                action_messages.append(
                    "Investigate whether highly engaged "
                    "customers are experiencing service, "
                    "payment or satisfaction issues."
                )

        # Payment insight
        if payment_churn_values:

            highest_payment_rate = max(
                payment_churn_values
            )

            highest_index = (
                payment_churn_values.index(
                    highest_payment_rate
                )
            )

            highest_payment_label = (
                payment_churn_labels[
                    highest_index
                ]
            )

            if highest_payment_rate > churn_rate:

                insight_messages.append(
                    f"{highest_payment_label} shows "
                    f"a churn rate of "
                    f"{highest_payment_rate}%, "
                    f"above the overall churn rate."
                )

                action_messages.append(
                    "Review payment failures, "
                    "send payment reminders and "
                    "provide payment-method update prompts."
                )

        # Satisfaction insight
        if satisfaction_churned_values:

            total_low = (
                satisfaction_active_values[0]
                +
                satisfaction_churned_values[0]
            )

            if total_low > 0:

                low_churn_rate = round(
                    (
                        satisfaction_churned_values[0]
                        /
                        total_low
                    ) * 100,
                    1
                )

                if low_churn_rate > churn_rate:

                    insight_messages.append(
                        f"Low-satisfaction customers "
                        f"show a churn rate of "
                        f"{low_churn_rate}%."
                    )

                    action_messages.append(
                        "Prioritize low-satisfaction "
                        "customers for support follow-up "
                        "and service-quality improvement."
                    )

        # Tenure insight
        if tenure_values:

            max_tenure_rate = max(
                tenure_values
            )

            tenure_index = (
                tenure_values.index(
                    max_tenure_rate
                )
            )

            if max_tenure_rate > churn_rate:

                insight_messages.append(
                    f"{tenure_labels[tenure_index]} "
                    f"has the highest observed "
                    f"churn rate at "
                    f"{max_tenure_rate}%."
                )

                action_messages.append(
                    "Create a targeted retention strategy "
                    "for customers in the highest-risk "
                    "tenure stage."
                )

        # Risk insight
        high_risk_total = (
            risk_values[0]
            +
            risk_values[1]
        )

        if high_risk_total > 0:

            high_risk_percentage = round(
                (
                    high_risk_total
                    /
                    total_customers
                ) * 100,
                1
            )

            insight_messages.append(
                f"{high_risk_percentage}% of customers "
                "fall into the high-risk segment "
                "based on available engagement, "
                "payment, inactivity and satisfaction signals."
            )

            action_messages.append(
                "Prioritize high-risk customers "
                "for retention campaigns and "
                "individual follow-up."
            )

        # =================================================
        # DEFAULT INSIGHTS
        # =================================================

        if not insight_messages:

            insight_messages.append(
                "The available dataset does not "
                "contain enough variation to generate "
                "additional automatic insights."
            )

        if not action_messages:

            action_messages.append(
                "Continue monitoring customer engagement "
                "and churn patterns."
            )

        # Keep UI concise
        insight_messages = insight_messages[:5]
        action_messages = action_messages[:5]

        # =================================================
        # JSON SAFE CONVERSION
        # =================================================

        churn_drivers_labels = [
            str(x)
            for x in churn_drivers_labels
        ]

        churn_drivers_values = [
            float(x)
            for x in churn_drivers_values
        ]

        engagement_labels = [
            str(x)
            for x in engagement_labels
        ]

        engagement_values = [
            int(x)
            for x in engagement_values
        ]

        engagement_watch_values = [
            float(x)
            for x in engagement_watch_values
        ]

        engagement_login_values = [
            float(x)
            for x in engagement_login_values
        ]

        satisfaction_labels = [
            str(x)
            for x in satisfaction_labels
        ]

        satisfaction_active_values = [
            int(x)
            for x in satisfaction_active_values
        ]

        satisfaction_churned_values = [
            int(x)
            for x in satisfaction_churned_values
        ]

        tenure_values = [
            float(x)
            for x in tenure_values
        ]

        payment_labels = [
            str(x)
            for x in payment_labels
        ]

        payment_values = [
            int(x)
            for x in payment_values
        ]

        payment_churn_values = [
            float(x)
            for x in payment_churn_values
        ]

        risk_labels = [
            str(x)
            for x in risk_labels
        ]

        risk_values = [
            int(x)
            for x in risk_values
        ]

        print("=" * 70)
        print("ANALYTICS RESULTS")
        print("=" * 70)
        print("Total:", total_customers)
        print("Active:", active_customers)
        print("Churned:", churned_customers)
        print("Churn Rate:", churn_rate)
        print("Drivers:", churn_drivers_labels)
        print("Driver Scores:", churn_drivers_values)
        print("Tenure:", tenure_values)
        print("Payment:", payment_values)
        print("Payment Churn:", payment_churn_values)
        print("Risk:", risk_values)
        print("=" * 70)

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        error_message = str(e)

        print()
        print("=" * 70)
        print("ANALYTICS ERROR")
        print("=" * 70)
        print(error_message)
        print("=" * 70)

    # =====================================================
    # TEMPLATE
    # =====================================================

    return render_template(

        "analytics.html",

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

        avg_watch_hours=float(
            avg_watch_hours
        ),

        avg_login_frequency=float(
            avg_login_frequency
        ),

        avg_satisfaction=float(
            avg_satisfaction
        ),

        avg_inactive_days=float(
            avg_inactive_days
        ),

        churn_drivers_labels=
            churn_drivers_labels,

        churn_drivers_values=
            churn_drivers_values,

        engagement_labels=
            engagement_labels,

        engagement_values=
            engagement_values,

        engagement_watch_values=
            engagement_watch_values,

        engagement_login_values=
            engagement_login_values,

        satisfaction_labels=
            satisfaction_labels,

        satisfaction_active_values=
            satisfaction_active_values,

        satisfaction_churned_values=
            satisfaction_churned_values,

        tenure_labels=
            tenure_labels,

        tenure_values=
            tenure_values,

        payment_labels=
            payment_labels,

        payment_values=
            payment_values,

        payment_churn_labels=
            payment_churn_labels,

        payment_churn_values=
            payment_churn_values,

        risk_labels=
            risk_labels,

        risk_values=
            risk_values,

        insight_messages=
            insight_messages,

        action_messages=
            action_messages,

        error_message=
            error_message
    )