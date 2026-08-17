import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


# =====================================================
# DATASET PATH
# =====================================================

DATASET_PATH = "dataset/OTT_Customer_Churn_Dataset_500_Cleaned.xlsx"

print("=" * 60)
print("LOADING DATASET...")
print("=" * 60)

df = pd.read_excel(DATASET_PATH)

print("Dataset Loaded Successfully")
print("Dataset Shape :", df.shape)
print()


# =====================================================
# TARGET COLUMN
# =====================================================

TARGET_COLUMN = "Churn"

df[TARGET_COLUMN] = (
    df[TARGET_COLUMN]
    .astype(str)
    .str.strip()
    .str.title()
)


# =====================================================
# REMOVE UNNECESSARY COLUMNS
# =====================================================

REMOVE_COLUMNS = [

    "Customer_ID",
    "Customer_Name",
    "Customer_Name_Cleaned",
    "Subscription_Start_Date",
    "Subscription_End_Date",
    "Last_Payment_Date",
    "Churn_Probability",
    "Key_Reason_for_Churn",
    "Suggested_Retention_Action"

]

df.drop(
    columns=[c for c in REMOVE_COLUMNS if c in df.columns],
    inplace=True
)


# =====================================================
# SELECT TOP 10 FEATURES
# =====================================================

selected_features = [

    "Age",
    "Gender",
    "OTT_Platform",
    "Subscription_Plan",
    "Monthly_Fee",
    "Subscription_Tenure_Months",
    "Avg_Watch_Hours_Per_Week",
    "Login_Frequency_Per_Week",
    "Customer_Satisfaction",
    "Engagement_Score"

]


X = df[selected_features]

y = df[TARGET_COLUMN]


print("Selected Features")
print(selected_features)

print()

print("Feature Shape :", X.shape)
print("Target Shape :", y.shape)


# =====================================================
# COLUMN TYPES
# =====================================================

categorical_columns = X.select_dtypes(
    include=["object", "string"]
).columns.tolist()

numerical_columns = X.select_dtypes(
    include=["number"]
).columns.tolist()


print()

print("Categorical Columns :", categorical_columns)

print()

print("Numerical Columns :", numerical_columns)

print()
# =====================================================
# NUMERICAL PREPROCESSING
# =====================================================

numeric_transformer = Pipeline(

    steps=[

        (
            "imputer",
            SimpleImputer(strategy="median")
        ),

        (
            "scaler",
            StandardScaler()
        )

    ]

)


# =====================================================
# CATEGORICAL PREPROCESSING
# =====================================================

categorical_transformer = Pipeline(

    steps=[

        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),

        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        )

    ]

)


# =====================================================
# COLUMN TRANSFORMER
# =====================================================

preprocessor = ColumnTransformer(

    transformers=[

        (
            "num",
            numeric_transformer,
            numerical_columns
        ),

        (
            "cat",
            categorical_transformer,
            categorical_columns
        )

    ]

)


# =====================================================
# RANDOM FOREST MODEL
# =====================================================

model = RandomForestClassifier(

    n_estimators=200,
    random_state=42,
    n_jobs=-1

)


# =====================================================
# COMPLETE PIPELINE
# =====================================================

pipeline = Pipeline(

    steps=[

        (
            "preprocessor",
            preprocessor
        ),

        (
            "classifier",
            model
        )

    ]

)


# =====================================================
# TRAIN TEST SPLIT
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42,

    stratify=y

)


print("=" * 60)
print("TRAIN TEST SPLIT COMPLETED")
print("=" * 60)

print("Training Shape :", X_train.shape)
print("Testing Shape  :", X_test.shape)

print()


# =====================================================
# TRAIN MODEL
# =====================================================

print("=" * 60)
print("TRAINING MODEL...")
print("=" * 60)

pipeline.fit(

    X_train,
    y_train

)

print()

print("MODEL TRAINED SUCCESSFULLY")

print()
# =====================================================
# MODEL EVALUATION
# =====================================================

print("=" * 60)
print("MODEL EVALUATION")
print("=" * 60)

# Predictions
y_pred = pipeline.predict(X_test)

# Accuracy
accuracy = accuracy_score(
    y_test,
    y_pred
)

print(f"Accuracy : {accuracy * 100:.2f}%")
print()


# =====================================================
# CONFUSION MATRIX
# =====================================================

cm = confusion_matrix(
    y_test,
    y_pred
)

print("Confusion Matrix")
print(cm)
print()


# =====================================================
# CLASSIFICATION REPORT
# =====================================================

print("=" * 60)
print("CLASSIFICATION REPORT")
print("=" * 60)

print(
    classification_report(
        y_test,
        y_pred
    )
)

print()


# =====================================================
# SAMPLE PREDICTIONS
# =====================================================

print("=" * 60)
print("SAMPLE PREDICTIONS")
print("=" * 60)

sample_data = X_test.head(10)

sample_predictions = pipeline.predict(sample_data)

sample_probabilities = pipeline.predict_proba(sample_data)

for i in range(len(sample_data)):

    probability = max(sample_probabilities[i]) * 100

    print(
        f"Customer {i+1} --> "
        f"{sample_predictions[i]} "
        f"({probability:.2f}%)"
    )

print()
# =====================================================
# SAVE TRAINED PIPELINE
# =====================================================

print("=" * 60)
print("SAVING MODEL")
print("=" * 60)

SAVE_FOLDER = "saved_models"

if not os.path.exists(SAVE_FOLDER):
    os.makedirs(SAVE_FOLDER)

PIPELINE_PATH = os.path.join(
    SAVE_FOLDER,
    "churn_pipeline.pkl"
)

joblib.dump(
    pipeline,
    PIPELINE_PATH
)

print()
print("Pipeline Saved Successfully")
print(f"Saved At : {PIPELINE_PATH}")
print()


# =====================================================
# FINAL SUMMARY
# =====================================================

print("=" * 60)
print("TRAINING SUMMARY")
print("=" * 60)

print(f"Dataset Shape           : {df.shape}")
print(f"Selected Features       : {len(selected_features)}")
print(f"Training Samples        : {len(X_train)}")
print(f"Testing Samples         : {len(X_test)}")
print(f"Categorical Features    : {len(categorical_columns)}")
print(f"Numerical Features      : {len(numerical_columns)}")
print(f"Final Accuracy          : {accuracy * 100:.2f}%")

print()

print("Generated File")
print("----------------------------")
print("saved_models/churn_pipeline.pkl")

print()

print("Project Ready For Flask Prediction")

print("=" * 60)