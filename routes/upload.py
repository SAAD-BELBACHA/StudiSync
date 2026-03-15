import os
import uuid
from datetime import datetime, timezone
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from database import insert_document
from config import UPLOAD_DIR, MAX_PDF_MB, DOC_TYPES, SEMESTERS, ALLOWED_EXT

upload_bp = Blueprint("upload", __name__)


def _allowed(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@upload_bp.route("/upload", methods=["GET"])
def upload_form():
    return render_template("upload.html", doc_types=DOC_TYPES, semesters=SEMESTERS)


@upload_bp.route("/upload", methods=["POST"])
def upload_file():
    file = request.files.get("file")
    errors = []

    if not file or file.filename == "":
        errors.append("Please select a PDF file.")
    elif not _allowed(file.filename):
        errors.append("Only PDF files are accepted.")

    title = request.form.get("title", "").strip()[:200]
    doc_type = request.form.get("doc_type", "")
    university = request.form.get("university", "").strip()[:200]
    program = request.form.get("program", "").strip()[:200]
    professor = request.form.get("professor", "").strip()[:200] or None
    semester = request.form.get("semester", "")
    year_raw = request.form.get("year", "").strip()
    year = int(year_raw) if year_raw.isdigit() else None

    if not title:
        errors.append("Title is required.")
    if not university:
        errors.append("University is required.")
    if not program:
        errors.append("Degree program is required.")
    if doc_type not in DOC_TYPES:
        errors.append("Invalid document type.")

    if errors:
        return render_template("upload.html", doc_types=DOC_TYPES, semesters=SEMESTERS,
                               errors=errors, form=request.form), 422

    # Check size before saving
    file.seek(0, 2)
    size_bytes = file.tell()
    file.seek(0)
    if size_bytes > MAX_PDF_MB * 1024 * 1024:
        errors.append(f"File exceeds {MAX_PDF_MB} MB limit.")
        return render_template("upload.html", doc_types=DOC_TYPES, semesters=SEMESTERS,
                               errors=errors, form=request.form), 422

    doc_id = str(uuid.uuid4())
    original_name = secure_filename(file.filename)
    stored_path = os.path.join(UPLOAD_DIR, f"{doc_id}.pdf")

    try:
        file.save(stored_path)
        insert_document({
            "id": doc_id,
            "title": title,
            "doc_type": doc_type,
            "university": university,
            "program": program,
            "professor": professor,
            "semester": semester,
            "year": year,
            "original_name": original_name,
            "file_size_kb": max(1, size_bytes // 1024),
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        })
    except Exception:
        if os.path.exists(stored_path):
            os.remove(stored_path)
        return render_template("upload.html", doc_types=DOC_TYPES, semesters=SEMESTERS,
                               errors=["Upload failed. Please try again."], form=request.form), 500

    return redirect(url_for("document.detail", doc_id=doc_id))
