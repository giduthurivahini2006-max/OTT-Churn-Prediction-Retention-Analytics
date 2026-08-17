import os

class Config:
    SECRET_KEY = "churninsight_secret_key"

    SQLALCHEMY_DATABASE_URI = "sqlite:///database/churn.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False