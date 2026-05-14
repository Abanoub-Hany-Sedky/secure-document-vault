from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
from flask_mail import Mail
from authlib.integrations.flask_client import OAuth
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from dotenv import load_dotenv
import os

load_dotenv()  # ✅ هنا الأول

mysql = MySQL()
bcrypt = Bcrypt()
mail = Mail()
oauth = OAuth()

# ENCRYPTION
encryption_key = os.getenv("ENCRYPTION_KEY")
if not encryption_key:
    raise Exception("ENCRYPTION_KEY is missing in .env")

cipher = Fernet(encryption_key.encode())

# RSA KEYS
with open("private_key.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), password=None)

with open("public_key.pem", "rb") as f:
    public_key = serialization.load_pem_public_key(f.read())