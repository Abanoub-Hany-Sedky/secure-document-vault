import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # =========================
    # GENERAL
    # =========================
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-123")

    # =========================
    # MYSQL
    # =========================
    MYSQL_HOST     = os.getenv("MYSQL_HOST")
    MYSQL_USER     = os.getenv("MYSQL_USER")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
    MYSQL_DB       = os.getenv("MYSQL_DB")

    # =========================
    # MAIL
    # =========================
    MAIL_SERVER         = 'smtp.gmail.com'
    MAIL_PORT           = 587
    MAIL_USE_TLS        = True
    MAIL_USERNAME       = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD       = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_USERNAME")

    # =========================
    # GOOGLE OAUTH
    # =========================
    GOOGLE_CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

    # =========================
    # GITHUB OAUTH
    # =========================
    GITHUB_CLIENT_ID     = os.getenv("GITHUB_CLIENT_ID")
    GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")

    # =========================
    # UPLOAD
    # =========================
    UPLOAD_FOLDER     = 'uploads'
    MAX_FILE_SIZE     = 5 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg'}

    # =========================
    # JWT
    # =========================
    JWT_ALGORITHM = "HS256"