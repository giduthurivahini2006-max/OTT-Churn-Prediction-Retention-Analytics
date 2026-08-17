```python
import os
import pandas as pd


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


DATASET_PATH = os.path.join(
    BASE_DIR,
    "dataset",
    "Final_Preprocessed_OTT_Dataset.xlsx"
)


PREDICTED_PATH = os.path.join(
    BASE_DIR,
    "data",
    "predicted_customers.csv"
)


def get_customers():

    frames = []

    # Original dataset
    if os.path.exists(DATASET_PATH):

        original = pd.read_excel(
            DATASET_PATH,
            engine="openpyxl"
        )

        frames.append(original)

    # Newly predicted customers
    if os.path.exists(PREDICTED_PATH):

        try:

            predicted = pd.read_csv(
                PREDICTED_PATH
            )

            if not predicted.empty:

                frames.append(predicted)

        except Exception as error:

            print(
                "Predicted customer file error:",
                error
            )

    if not frames:

        return pd.DataFrame()

    final_data = pd.concat(
        frames,
        ignore_index=True,
        sort=False
    )

    return final_data
```
