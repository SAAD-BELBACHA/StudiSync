from flask import Blueprint, render_template, abort, send_from_directory
from database import get_document
from config import UPLOAD_DIR

document_bp = Blueprint("document", __name__)


@document_bp.route("/doc/<doc_id>")
def detail(doc_id):
    doc = get_document(doc_id)
    if doc is None:
        abort(404)
    return render_template("document.html", doc=doc)


@document_bp.route("/doc/<doc_id>/download")
def download(doc_id):
    doc = get_document(doc_id)
    if doc is None:
        abort(404)
    response = send_from_directory(
        UPLOAD_DIR,
        f"{doc_id}.pdf",
        as_attachment=True,
        download_name=doc["original_name"],
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
