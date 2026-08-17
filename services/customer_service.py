import pandas as pd

DATASET_PATH = "dataset/OTT_Customer_Churn_Dataset_500_Cleaned.xlsx"


def get_customers(search="", churn=""):

    df = pd.read_excel(
        DATASET_PATH,
        engine="openpyxl"
    )

    if search:

        search = search.lower()

        df = df[
            df.astype(str)
            .apply(lambda x: x.str.lower())
            .apply(lambda x: x.str.contains(search))
            .any(axis=1)
        ]

    if churn:

        df = df[
            df["Churn"].astype(str).str.lower()
            == churn.lower()
        ]

    return df.to_dict(orient="records")