import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-prod")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "instance", "app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DUCKDB_PATH = os.path.join(BASE_DIR, "instance", "sandbox.duckdb")
    CURRICULUM_DIR = os.path.join(BASE_DIR, "curriculum")
    DATASETS_DIR = os.path.join(BASE_DIR, "curriculum", "datasets")
    CODE_TIMEOUT = 10  # seconds
