import jwt
from functools import wraps
from flask import request, redirect, flash
from extensions import mysql
from datetime import datetime
import os


JWT_SECRET    = os.getenv("SECRET_KEY", "dev-secret-key-123")
JWT_ALGORITHM = "HS256"

# =========================
# ALLOWED FILE CHECK
# =========================
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# =========================
# AUDIT LOG
# =========================
def log_action(user_id, action, document_name=None, ip=None):
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO audit_logs (user_id, action, document_name, ip_address)
        VALUES (%s, %s, %s, %s)
    """, (user_id, action, document_name, ip or request.remote_addr))
    mysql.connection.commit()
    cur.close()


# =========================
# JWT DECORATOR
# =========================
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.args.get('token')
        if not token:
            return redirect('/login')
        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            request.user = data
        except jwt.ExpiredSignatureError:
            flash("Session expired, please login again", "danger")
            return redirect('/login')
        except jwt.InvalidTokenError:
            flash("Invalid token, please login again", "danger")
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated


# =========================
# ROLE REQUIRED DECORATOR
# =========================
def role_required(roles):
    def wrapper(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user_role = request.user.get("role")
            if user_role not in roles:
                flash("Access Denied", "danger")
                return redirect(f'/dashboard?token={request.args.get("token")}')
            return f(*args, **kwargs)
        return decorated
    return wrapper


# =========================
# ADMIN REQUIRED DECORATOR
# =========================
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'token' not in request.args:
            return redirect('/login')
        try:
            data = jwt.decode(request.args.get('token'), JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            flash("Session expired, please login again", "danger")
            return redirect('/login')
        except jwt.InvalidTokenError:
            flash("Invalid token, please login again", "danger")
            return redirect('/login')
        if data.get('role') != 'admin':
            flash("Admins only", "danger")
            return redirect(f"/dashboard?token={request.args.get('token')}")
        request.user = data
        return f(*args, **kwargs)
    return decorated