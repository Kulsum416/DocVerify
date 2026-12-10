
import os
import hashlib
import uuid
import qrcode
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from io import BytesIO

from pathlib import Path
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash,
    send_from_directory
)
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
from werkzeug.security import check_password_hash

from database import get_db_connection, init_db


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Session and security settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

# Enable CSRF protection
csrf = CSRFProtect(app)

if not app.config["SECRET_KEY"]:
    raise RuntimeError("FLASK_SECRET_KEY is missing from .env")

UPLOAD_FOLDER = BASE_DIR / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

def validate_pdf(file_data):

    try:
        reader = PdfReader(BytesIO(file_data), strict=False)

        # Reject password-protected PDFs
        if reader.is_encrypted:
            return False

        # Force the PDF page structure to be read
        page_count = len(reader.pages)

        if page_count < 1:
            return False

        return True

    except Exception:
        # Reject files that cannot be parsed as PDFs
        return False

# Login protection
def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)

    return wrapper


# Home page
@app.route("/")
def home():
    return redirect(url_for("login"))


# Admin login
@app.route("/login", methods=["GET", "POST"])
def login():

    if "admin_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()

        admin = connection.execute(
            "SELECT * FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        connection.close()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):
            session.clear()
            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]

            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")



@app.route("/dashboard")
@login_required
def dashboard():

    connection = get_db_connection()

    # Total registered documents
    total_documents = connection.execute(
        "SELECT COUNT(*) FROM documents"
    ).fetchone()[0]

    # Total verification attempts
    total_verifications = connection.execute(
        "SELECT COUNT(*) FROM verification_history"
    ).fetchone()[0]

    # Successful verifications
    successful_verifications = connection.execute(
        "SELECT COUNT(*) FROM verification_history WHERE result = ?",
        ("Verified",)
    ).fetchone()[0]

    # Integrity mismatches
    integrity_mismatches = connection.execute(
        "SELECT COUNT(*) FROM verification_history WHERE result = ?",
        ("Integrity Mismatch",)
    ).fetchone()[0]

    # Latest five verification attempts
    recent_activity = connection.execute("""
        SELECT
            verification_history.document_id,
            documents.title,
            verification_history.uploaded_filename,
            verification_history.checked_at,
            verification_history.result
        FROM verification_history
        LEFT JOIN documents
        ON verification_history.document_id = documents.document_id
        ORDER BY verification_history.checked_at DESC
        LIMIT 5
    """).fetchall()

    connection.close()

    return render_template(
        "dashboard.html",
        total_documents=total_documents,
        total_verifications=total_verifications,
        successful_verifications=successful_verifications,
        integrity_mismatches=integrity_mismatches,
        recent_activity=recent_activity
    )



# Document registration
@app.route("/register", methods=["GET", "POST"])
@login_required
def register_document():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        issuer = request.form.get("issuer", "").strip()
        uploaded_file = request.files.get("document")

        if not title or not issuer:
            flash("Please enter the document title and issuer.", "danger")
            return redirect(url_for("register_document"))

        if len(title) > 150 or len(issuer) > 150:
            flash("Title and issuer must not exceed 150 characters.", "danger")
            return redirect(url_for("register_document"))

        if not uploaded_file or not uploaded_file.filename:
            flash("Please select a PDF document.", "danger")
            return redirect(url_for("register_document"))

        # Check file extension
        if not uploaded_file.filename.lower().endswith(".pdf"):
            flash("Only PDF files are accepted.", "danger")
            return redirect(url_for("register_document"))

        # Read and validate file content
        file_data = uploaded_file.read()

        if not file_data:
            flash("The uploaded file is empty.", "danger")
            return redirect(url_for("register_document"))

        if not file_data.startswith(b"%PDF-"):
            flash("Invalid PDF file. Please upload a valid PDF.", "danger")
            return redirect(url_for("register_document"))

        # Validate the internal PDF structure
        if not validate_pdf(file_data):
            flash("The PDF is corrupted, invalid, or password-protected.", "danger")
            return redirect(url_for("register_document"))

        # Generate SHA-256 hash
        file_hash = hashlib.sha256(file_data).hexdigest()

        # Generate a unique document ID
        document_id = uuid.uuid4().hex

        # Generate a safe storage filename
        stored_filename = f"{document_id}.pdf"

        file_path = UPLOAD_FOLDER / stored_filename

        # Store uploaded document
        with open(file_path, "wb") as destination:
            destination.write(file_data)

        # Save document details in SQLite
        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO documents
                (document_id, title, issuer, filename, file_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    document_id,
                    title,
                    issuer,
                    stored_filename,
                    file_hash
                )
            )

            connection.commit()

        except Exception:
            file_path.unlink(missing_ok=True)
            raise

        finally:
            connection.close()

        # Generate QR code containing the document verification URL
        verification_url = url_for(
            "verify_document",
             document_id=document_id,
             _external=True
        )

        qr_image = qrcode.make(verification_url)

        qr_filename = f"{document_id}.png"
        qr_path = BASE_DIR / "generated_qr" / qr_filename

        qr_image.save(qr_path)

        return redirect(
            url_for("registration_success", document_id=document_id)
        )

    return render_template("register.html")


@app.route("/select-document-to-verify")
@login_required
def select_document_to_verify():
    connection = get_db_connection()

    documents = connection.execute("""
        SELECT document_id, title, issuer, registered_at
        FROM documents
        ORDER BY registered_at DESC
    """).fetchall()

    connection.close()

    return render_template(
        "select_document.html",
        documents=documents
    )


@app.route("/document-details/<document_id>")
@login_required
def document_details(document_id):

    connection = get_db_connection()

    document = connection.execute(
        "SELECT * FROM documents WHERE document_id = ?",
        (document_id,)
    ).fetchone()

    connection.close()

    if not document:
        return "Document not found", 404

    qr_path = BASE_DIR / "generated_qr" / f"{document_id}.png"

    qr_exists = qr_path.is_file()

    return render_template(
        "document_details.html",
        document=document,
        qr_exists=qr_exists
    )

@app.route("/history")
@login_required
def verification_history():
    connection = get_db_connection()

    history = connection.execute("""
        SELECT
            verification_history.document_id,
            documents.title,
            verification_history.uploaded_filename,
            verification_history.checked_at,
            verification_history.result
        FROM verification_history
        LEFT JOIN documents
        ON verification_history.document_id = documents.document_id
        ORDER BY verification_history.checked_at DESC
        LIMIT 100
    """).fetchall()

    connection.close()

    return render_template("history.html", history=history)


@app.route("/registration-success/<document_id>")
@login_required
def registration_success(document_id):
    connection = get_db_connection()

    document = connection.execute(
        "SELECT * FROM documents WHERE document_id = ?",
        (document_id,)
    ).fetchone()

    connection.close()

    if not document:
        return "Document not found", 404

    return render_template(
        "registration_success.html",
        document=document
    )


@app.route("/qr/<document_id>")
@login_required
def display_qr(document_id):
    connection = get_db_connection()

    document = connection.execute(
        "SELECT document_id FROM documents WHERE document_id = ?",
        (document_id,)
    ).fetchone()

    connection.close()

    qr_path = BASE_DIR / "generated_qr" / f"{document_id}.png"

    if not document or not qr_path.is_file():
        return "QR code not found", 404

    download = request.args.get("download") == "1"

    return send_from_directory(
        BASE_DIR / "generated_qr",
        f"{document_id}.png",
        mimetype="image/png",
        as_attachment=download,
        download_name=f"DocVerify_QR_{document_id}.png" if download else None
    )



# Logout
@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# File size error
@app.errorhandler(413)
def file_too_large(error):
    flash("File size exceeds the 5 MB limit.", "danger")
    return redirect(url_for("register_document"))


# Public document verification
@app.route("/verify/<document_id>", methods=["GET", "POST"])
def verify_document(document_id):

    connection = get_db_connection()

    document = connection.execute(
        "SELECT * FROM documents WHERE document_id = ?",
        (document_id,)
    ).fetchone()

    if not document:
        connection.close()
        return render_template("verify.html", document=None), 404

    if request.method == "POST":

        uploaded_file = request.files.get("document")

        if not uploaded_file or not uploaded_file.filename:
            connection.close()
            flash("Please select a PDF document.", "danger")
            return render_template("verify.html", document=document)

        if not uploaded_file.filename.lower().endswith(".pdf"):
            connection.close()
            flash("Only PDF files are accepted.", "danger")
            return render_template("verify.html", document=document)

        file_data = uploaded_file.read()

        if not file_data or not file_data.startswith(b"%PDF-"):
            connection.close()
            flash("Invalid PDF document.", "danger")
            return render_template("verify.html", document=document)

        # Validate the internal PDF structure
        if not validate_pdf(file_data):
            connection.close()
            flash(
                "The PDF is corrupted, invalid, or password-protected.",
                "danger"
            )
            return render_template("verify.html", document=document)

        # Calculate uploaded document hash
        uploaded_hash = hashlib.sha256(file_data).hexdigest()

        # Compare uploaded hash with registered hash
        if uploaded_hash == document["file_hash"]:
            result = "Verified"
        else:
            result = "Integrity Mismatch"

        connection.execute(
            """
            INSERT INTO verification_history
            (document_id, result, uploaded_filename)
            VALUES (?, ?, ?)
            """,
            (
                document_id,
                result,
                uploaded_file.filename
            )
        )

        connection.commit()
        connection.close()

        return render_template(
            "verify.html",
            document=document,
            result=result
        )

    connection.close()
    return render_template("verify.html", document=document)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
