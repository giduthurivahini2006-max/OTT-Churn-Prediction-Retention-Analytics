import os
import pandas as pd


# =========================================================
# PROJECT PATH
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

os.makedirs(DATA_DIR, exist_ok=True)


# =========================================================
# PREDICTION STORAGE FILE
# =========================================================

PREDICTED_CUSTOMERS_FILE = os.path.join(
    DATA_DIR,
    "predicted_customers.csv"
)


# =========================================================
# SAVE PREDICTED CUSTOMER
# =========================================================

def save_predicted_customer(customer_data):

    try:

        # Convert dictionary to DataFrame
        new_customer = pd.DataFrame(
            [customer_data]
        )

        # -------------------------------------------------
        # If file already exists
        # -------------------------------------------------

        if os.path.exists(
            PREDICTED_CUSTOMERS_FILE
        ):

            try:

                existing = pd.read_csv(
                    PREDICTED_CUSTOMERS_FILE
                )

            except Exception:

                existing = pd.DataFrame()

        else:

            existing = pd.DataFrame()

        # -------------------------------------------------
        # Combine records
        # -------------------------------------------------

        combined = pd.concat(
            [
                existing,
                new_customer
            ],
            ignore_index=True,
            sort=False
        )

        # -------------------------------------------------
        # Remove completely empty rows
        # -------------------------------------------------

        combined = combined.dropna(
            how="all"
        )

        # -------------------------------------------------
        # Save
        # -------------------------------------------------

        combined.to_csv(
            PREDICTED_CUSTOMERS_FILE,
            index=False
        )

        print(
            "Prediction saved:",
            PREDICTED_CUSTOMERS_FILE
        )

        return True

    except Exception as e:

        print(
            "Prediction storage error:",
            str(e)
        )

        return False


# =========================================================
# GET PREDICTED CUSTOMERS
# =========================================================

def get_predicted_customers():

    if not os.path.exists(
        PREDICTED_CUSTOMERS_FILE
    ):

        return pd.DataFrame()

    try:

        df = pd.read_csv(
            PREDICTED_CUSTOMERS_FILE
        )

        # Empty file protection
        if df.empty:

            return pd.DataFrame()

        return df

    except Exception as e:

        print(
            "Prediction read error:",
            str(e)
        )

        return pd.DataFrame()


# =========================================================
# CLEAR PREDICTION DATA
# =========================================================

def clear_predicted_customers():

    try:

        if os.path.exists(
            PREDICTED_CUSTOMERS_FILE
        ):

            os.remove(
                PREDICTED_CUSTOMERS_FILE
            )

        return True

    except Exception as e:

        print(
            "Prediction clear error:",
            str(e)
        )

        return False