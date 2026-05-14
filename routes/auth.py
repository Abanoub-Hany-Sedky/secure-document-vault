from flask import Blueprint, render_template, request, redirect, flash, url_for
from extensions import mysql, bcrypt, mail, oauth
from helpers import log_action
from datetime import datetime, timedelta
import jwt
import random
import os
import re
from flask_mail import Message

auth_bp = Blueprint('auth', __name__)

JWT_SECRET    = os.getenv("SECRET_KEY", "dev-secret-key-123")
JWT_ALGORITHM = "HS256"

otp_store = {}

# =========================
# HOME
# =========================
@auth_bp.route('/')
def home():
    return redirect('/login')


# =========================
# REGISTER
# =========================
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname         = request.form['fullname']
        email            = request.form['email']
        password         = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match", "danger")
            return redirect('/register')

        if len(password) < 8:
            flash("Password too short", "danger")
            return redirect('/register')

        if not re.search(r"[A-Z]", password):
            flash("Need uppercase letter", "danger")
            return redirect('/register')

        if not re.search(r"[0-9]", password):
            flash("Need number", "danger")
            return redirect('/register')

        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            flash("Need special character", "danger")
            return redirect('/register')

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            flash("Email already exists", "danger")
            return redirect('/register')

        hashed = bcrypt.generate_password_hash(password).decode('utf-8')
        cur.execute(
            "INSERT INTO users(fullname, email, password) VALUES(%s,%s,%s)",
            (fullname, email, hashed)
        )
        mysql.connection.commit()
        cur.close()

        flash("Account created successfully", "success")
        return redirect('/login')

    return render_template('register.html')


# =========================
# LOGIN
# =========================
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()

        if not user:
            flash("Invalid credentials", "danger")
            return redirect('/login')

        if bcrypt.check_password_hash(user[3], password):
            payload = {
                "user_id":   user[0],
                "user_name": user[1],
                "role":      user[4],
                "exp":       datetime.utcnow() + timedelta(hours=2)
            }
            token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

            otp = random.randint(100000, 999999)
            otp_store[email] = {
                "otp":   otp,
                "token": token,
                "time":  datetime.utcnow()
            }

            log_action(user[0], "LOGIN_SUCCESS")

            msg = Message(
                subject="Your OTP Code",
                sender=os.getenv("MAIL_USERNAME"),
                recipients=[email]
            )
            msg.body = f"Your OTP code is: {otp}"
            mail.send(msg)

            return redirect(f'/verify-otp?email={email}')

        flash("Invalid credentials", "danger")
        return redirect('/login')

    return render_template('login.html')


# =========================
# VERIFY OTP
# =========================
@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    email = request.args.get('email')
    error = None

    if request.method == 'POST':
        user_otp = request.form['otp']

        if email in otp_store:
            stored_otp = str(otp_store[email]['otp'])
            if user_otp == stored_otp:
                token = otp_store[email]['token']
                del otp_store[email]
                return redirect(f'/dashboard?token={token}')

        error = "Invalid OTP"

    return render_template('otp.html', email=email, error=error)


# =========================
# GOOGLE LOGIN
# =========================
@auth_bp.route('/login/google')
def login_google():
    redirect_uri = url_for('auth.google_callback', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route('/auth/google/callback')
def google_callback():
    oauth.google.authorize_access_token()
    user_info = oauth.google.get('userinfo').json()

    email    = user_info['email']
    fullname = user_info['name']

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cur.fetchone()

    if not user:
        cur.execute(
            "INSERT INTO users(fullname, email, password) VALUES(%s,%s,%s)",
            (fullname, email, 'GOOGLE_AUTH')
        )
        mysql.connection.commit()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()

    cur.close()

    payload = {
        "user_id":   user[0],
        "user_name": user[1],
        "role":      user[4],
        "exp":       datetime.utcnow() + timedelta(hours=2)
    }
    jwt_token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    log_action(user[0], "LOGIN_GOOGLE")

    return redirect(f'/dashboard?token={jwt_token}')


# =========================
# GITHUB LOGIN
# =========================
@auth_bp.route('/login/github')
def login_github():
    redirect_uri = url_for('auth.github_callback', _external=True)
    return oauth.github.authorize_redirect(redirect_uri)


@auth_bp.route('/auth/github/callback')
def github_callback():
    oauth.github.authorize_access_token()
    profile   = oauth.github.get('user').json()
    github_id = profile['id']
    name      = profile.get('name') or profile.get('login')

    emails = oauth.github.get('user/emails').json()
    email  = next((e['email'] for e in emails if e.get('primary')), None)
    if not email:
        email = f"{github_id}@github.local"

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cur.fetchone()

    if not user:
        cur.execute(
            "INSERT INTO users(fullname, email, password) VALUES(%s,%s,%s)",
            (name, email, 'GITHUB_AUTH')
        )
        mysql.connection.commit()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()

    cur.close()

    payload = {
        "user_id":   user[0],
        "user_name": user[1],
        "role":      user[4],
        "exp":       datetime.utcnow() + timedelta(hours=2)
    }
    jwt_token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    log_action(user[0], "LOGIN_GITHUB")

    return redirect(f'/dashboard?token={jwt_token}')


# =========================
# LOGOUT
# =========================
@auth_bp.route('/logout')
def logout():
    flash("Logged out", "success")
    return redirect('/login')