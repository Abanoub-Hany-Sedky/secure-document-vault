from flask import Blueprint, render_template, request, redirect, flash, send_from_directory
from extensions import mysql, cipher, private_key
from helpers import token_required, role_required, log_action, allowed_file
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
import os
import hashlib
from werkzeug.utils import secure_filename

documents_bp = Blueprint('documents', __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')

MAX_FILE_SIZE = 5 * 1024 * 1024


# =========================
# DASHBOARD
# =========================
@documents_bp.route('/dashboard')
@token_required
def dashboard():
    return render_template(
        'dashboard.html',
        user=request.user['user_name'],
        role=request.user['role'],
        token=request.args.get("token")
    )


# =========================
# UPLOAD
# =========================
@documents_bp.route('/upload', methods=['GET', 'POST'])
@token_required
@role_required(['admin', 'manager', 'user'])
def upload():
    if request.method == 'POST':
        file = request.files['document']

        if file.filename == '':
            flash("No file selected", "danger")
            return redirect(f'/upload?token={request.args.get("token")}')

        if not allowed_file(file.filename):
            flash("Invalid file type", "danger")
            return redirect(f'/upload?token={request.args.get("token")}')

        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)

        if size > MAX_FILE_SIZE:
            flash("File too large", "danger")
            return redirect(f'/upload?token={request.args.get("token")}')

        filename  = secure_filename(file.filename)
        data      = file.read()
        encrypted = cipher.encrypt(data)
        file_hash = hashlib.sha256(encrypted).hexdigest()

        signature = private_key.sign(
            encrypted,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        path = os.path.join(UPLOAD_FOLDER, filename)
        with open(path, 'wb') as f:
            f.write(encrypted)

        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO documents
                (user_id, filename, original_filename, file_size, file_hash, signature)
                VALUES(%s,%s,%s,%s,%s,%s)
            """, (
                request.user['user_id'],
                filename,
                file.filename,
                size,
                file_hash,
                signature
            ))
            mysql.connection.commit()
            cur.close()
        except Exception as e:
            print("❌ DB ERROR:", e)
            mysql.connection.rollback()
            flash("DB Error: " + str(e), "danger")
            return redirect(f'/upload?token={request.args.get("token")}')

        log_action(request.user['user_id'], "UPLOAD_DOCUMENT", filename)
        flash("Uploaded securely", "success")
        return redirect(f'/upload?token={request.args.get("token")}')  # ← برا الـ try

    return render_template('upload.html')


# =========================
# LIST DOCUMENTS
# =========================
@documents_bp.route('/documents')
@token_required
@role_required(['admin', 'manager', 'user'])
def documents():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM documents WHERE user_id=%s", (request.user['user_id'],))
    docs = cur.fetchall()
    cur.close()
    return render_template('documents.html', documents=docs, token=request.args.get("token"))


# =========================
# DOWNLOAD
# =========================
@documents_bp.route('/download/<filename>')
@token_required
@role_required(['admin', 'manager', 'user'])
def download(filename):
    path = os.path.join(os.path.abspath(UPLOAD_FOLDER), filename)

    if not os.path.exists(path):
        flash("File not found", "danger")
        return redirect(f'/documents?token={request.args.get("token")}')

    with open(path, 'rb') as f:
        encrypted_data = f.read()

    decrypted = cipher.decrypt(encrypted_data)

    from flask import make_response
    response = make_response(decrypted)
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    response.headers['Content-Type'] = 'application/octet-stream'

    log_action(request.user['user_id'], "DOWNLOAD_DOCUMENT", filename)
    return response


# =========================
# DELETE (RBAC)
# =========================
@documents_bp.route('/delete/<int:doc_id>')
@token_required
def delete_document(doc_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT user_id, filename FROM documents WHERE id=%s", (doc_id,))
    doc = cur.fetchone()

    if not doc:
        cur.close()
        flash("Document not found", "danger")
        return redirect(f'/documents?token={request.args.get("token")}')

    owner_id, filename = doc
    user_role = request.user['role']
    user_id   = request.user['user_id']

    if user_role == "user" and owner_id != user_id:
        cur.close()
        flash("Not allowed to delete this file", "danger")
        return redirect(f'/documents?token={request.args.get("token")}')

    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        os.remove(path)

    cur.execute("DELETE FROM documents WHERE id=%s", (doc_id,))
    mysql.connection.commit()
    cur.close()

    log_action(user_id, "DELETE_DOCUMENT", filename)
    flash("Document deleted successfully", "success")
    return redirect(f'/documents?token={request.args.get("token")}')


# =========================
# VERIFY BY FILENAME
# =========================
@documents_bp.route('/verify', methods=['GET', 'POST'])
@token_required
@role_required(['admin', 'manager'])
def verify_page():
    result = None

    if request.method == 'POST':
        filename = request.form['filename']
        cur = mysql.connection.cursor()
        cur.execute("SELECT filename, file_hash FROM documents WHERE filename=%s", (filename,))
        data = cur.fetchone()
        cur.close()

        if not data:
            return render_template('verify.html', result="not_found")

        filename, stored_hash = data
        path = os.path.join(UPLOAD_FOLDER, filename)

        if not os.path.exists(path):
            return render_template('verify.html', result="not_found")

        with open(path, 'rb') as f:
            encrypted = f.read()

        new_hash = hashlib.sha256(encrypted).hexdigest()
        result   = "valid" if new_hash == stored_hash else "invalid"

        log_action(request.user['user_id'], "VERIFY_DOCUMENT", filename)

    return render_template('verify.html', result=result)


# =========================
# VERIFY BY ID
# =========================
@documents_bp.route('/verify/<int:doc_id>')
@token_required
@role_required(['admin', 'manager'])
def verify(doc_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT filename, file_hash FROM documents WHERE id=%s", (doc_id,))
    data = cur.fetchone()
    cur.close()

    if not data:
        return render_template('verify.html', result="not_found")

    filename, stored_hash = data
    path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(path):
        return render_template('verify.html', result="not_found")

    with open(path, 'rb') as f:
        encrypted = f.read()

    new_hash = hashlib.sha256(encrypted).hexdigest()
    result   = "valid" if new_hash == stored_hash else "invalid"

    log_action(request.user['user_id'], "VERIFY_DOCUMENT", filename)
    return render_template('verify.html', result=result)