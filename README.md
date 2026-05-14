# Secure Document Vault System

## Overview

Secure Document Vault is a secure web-based application developed using Flask. The system allows users to upload, encrypt, manage, verify, and securely store documents while applying modern cybersecurity concepts.

The project demonstrates:

* Secure Authentication
* JWT Authorization
* Role-Based Access Control (RBAC)
* Two-Factor Authentication (2FA)
* OAuth Login (Google & GitHub)
* File Encryption
* Integrity Verification
* HTTPS Secure Communication
* Audit Logging
* Wireshark HTTPS Demonstration

---

# Features

## Authentication & Security

* User Registration & Login
* Secure Password Hashing using bcrypt
* Password Policy Enforcement
* JWT-Based Authentication
* Google OAuth Login
* GitHub OAuth Login
* Email OTP Two-Factor Authentication (2FA)
* Logout Functionality

---

## RBAC (Role-Based Access Control)

### Admin

* Manage Users
* Change User Roles
* Access Admin Panel
* Delete Any Document
* View Audit Logs

### Manager

* Verify Documents
* Access Manager Panel

### User

* Upload Documents
* Download Documents
* Delete Own Documents

---

## Secure Document Management

* Upload Secure Documents
* Download Documents
* Delete Documents
* View Stored Documents
* File Type Validation
* File Size Validation

---

## Encryption & Integrity

* AES-based Encryption using Fernet
* SHA-256 Hashing
* Document Integrity Verification
* Tampering Detection

---

## Audit Logging

The system tracks:

* Login Events
* Upload Events
* Download Events
* Delete Events
* Verification Events
* Role Changes
* Admin Actions

---

## HTTPS Security

* HTTPS enabled using SSL Certificates
* TLS encrypted communication
* Wireshark traffic analysis demonstration

---

# Technologies Used

## Backend

* Python
* Flask

## Database

* MySQL

## Security Libraries

* Flask-Bcrypt
* PyJWT
* Cryptography (Fernet)
* Flask-Mail
* Authlib OAuth

## Frontend

* HTML
* Bootstrap 5



# Installation & Setup


## 1. Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Required Python Packages

```bash
pip install flask
pip install flask-mysqldb
pip install flask-bcrypt
pip install python-dotenv
pip install cryptography
pip install pyjwt
pip install authlib
pip install flask-mail
```

---

# Database Setup

## Create Database

```sql
CREATE DATABASE secure_vault;
```

---

## Users Table

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(255),
    email VARCHAR(255) UNIQUE,
    password VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user'
);
```

---

## Documents Table

```sql
CREATE TABLE documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    filename VARCHAR(255),
    original_filename VARCHAR(255),
    file_size BIGINT,
    file_hash TEXT,
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Audit Logs Table

```sql
CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(255),
    document_name VARCHAR(255),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(50)
);
```

---

# Environment Variables (.env)

Create a `.env` file in the root directory.

```env
SECRET_KEY=your_secret_key

MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DB=secure_vault

ENCRYPTION_KEY=your_fernet_key

MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password

GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret

GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
```

---

# Generate Encryption Key

Run the following command:

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

Copy the generated key into:

```env
ENCRYPTION_KEY=
```

---

# Generate HTTPS SSL Certificates

Run:

```bash
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes
```

This will generate:

* cert.pem
* key.pem

---

# Run the Application

```bash
python app.py
```

The application will run at:

```text
https://127.0.0.1:5000
```

---

# Wireshark HTTPS Demonstration

## Before HTTPS

* Run application using HTTP
* Capture packets using Wireshark
* Observe plain text credentials

Wireshark Filter:

```text
http
```

---

## After HTTPS

* Enable HTTPS using SSL certificates
* Capture traffic again
* Observe encrypted TLS packets

Wireshark Filter:

```text
tls
```

---

# Security Concepts Implemented

| Feature            | Status      |
| ------------------ | ----------- |
| Password Hashing   | Implemented |
| JWT Authentication | Implemented |
| RBAC               | Implemented |
| OAuth Login        | Implemented |
| 2FA OTP            | Implemented |
| File Encryption    | Implemented |
| SHA-256 Integrity  | Implemented |
| Audit Logs         | Implemented |
| HTTPS              | Implemented |
| Wireshark Demo     | Implemented |

---

# Example User Roles

| Role    | Permissions                      |
| ------- | -------------------------------- |
| Admin   | Full Access                      |
| Manager | Verify Documents                 |
| User    | Upload/Download/Delete Own Files |

---

# Important Notes

* Passwords are never stored in plain text.
* Uploaded files are encrypted before storage.
* JWT tokens secure protected routes.
* HTTPS protects transmitted data.
* Audit logs improve accountability and tracking.

---

# License

This project is developed for educational and academic purposes.
