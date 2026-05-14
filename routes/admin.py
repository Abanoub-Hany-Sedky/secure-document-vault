from flask import Blueprint, render_template, request, redirect, flash
from extensions import mysql
from helpers import token_required, role_required, admin_required, log_action
import os

admin_bp = Blueprint('admin', __name__)

UPLOAD_FOLDER = 'uploads'


# =========================
# ADMIN PANEL
# =========================
@admin_bp.route('/admin')
@admin_required
def admin_panel():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, fullname, email, role FROM users")
    users = cur.fetchall()

    cur.execute("SELECT id, user_id, filename, file_size FROM documents")
    documents = cur.fetchall()

    cur.execute("""
        SELECT user_id, action, document_name, ip_address, timestamp
        FROM audit_logs ORDER BY timestamp DESC
    """)
    logs = cur.fetchall()
    cur.close()

    return render_template(
        "admin.html",
        users=users,
        documents=documents,
        logs=logs,
        user=request.user,
        token=request.args.get("token")
    )


# =========================
# ADMIN DELETE DOCUMENT
# =========================
@admin_bp.route('/admin/delete_doc/<int:doc_id>')
@admin_required
def admin_delete_doc(doc_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT filename FROM documents WHERE id=%s", (doc_id,))
    doc = cur.fetchone()

    if not doc:
        cur.close()
        return redirect(f"/admin?token={request.args.get('token')}")

    filename = doc[0]
    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        os.remove(path)

    cur.execute("DELETE FROM documents WHERE id=%s", (doc_id,))
    mysql.connection.commit()
    cur.close()

    log_action(request.user['user_id'], "ADMIN_DELETE_DOCUMENT", filename)
    flash("Document deleted by admin", "success")
    return redirect(f"/admin?token={request.args.get('token')}")


# =========================
# ADMIN CHANGE ROLE
# =========================
@admin_bp.route('/admin/change_role/<int:user_id>/<role>')
@admin_required
def change_role(user_id, role):
    if role not in ['user', 'manager', 'admin']:
        return redirect(f"/admin?token={request.args.get('token')}")

    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET role=%s WHERE id=%s", (role, user_id))
    mysql.connection.commit()
    cur.close()

    log_action(request.user['user_id'], "CHANGE_USER_ROLE", f"user_id={user_id} -> {role}")
    flash("Role updated", "success")
    return redirect(f"/admin?token={request.args.get('token')}")


# =========================
# AUDIT LOGS
# =========================
@admin_bp.route('/audit')
@token_required
@role_required(['admin'])
def audit_logs():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC")
    logs = cur.fetchall()
    cur.close()
    return render_template("audit.html", logs=logs, token=request.args.get("token"))


# =========================
# MANAGER PANEL
# =========================
@admin_bp.route('/manager')
@token_required
@role_required(['admin', 'manager'])
def manager_panel():
    return render_template("manager.html", token=request.args.get("token"))