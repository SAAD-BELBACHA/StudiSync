from flask import Blueprint, render_template, request
from database import search_documents, get_filter_options
from config import DOC_TYPES, SEMESTERS

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    university = request.args.get("university", "")
    program = request.args.get("program", "")
    professor = request.args.get("professor", "").strip()
    semester = request.args.get("semester", "")
    doc_type = request.args.get("doc_type", "")
    sort = request.args.get("sort", "newest")

    docs = search_documents(
        q=q or None,
        university=university or None,
        program=program or None,
        professor=professor or None,
        semester=semester or None,
        doc_type=doc_type or None,
        sort=sort,
    )

    universities, programs, semesters = get_filter_options()

    return render_template(
        "index.html",
        docs=docs,
        doc_types=DOC_TYPES,
        universities=universities,
        programs=programs,
        semesters=semesters,
        filters={"q": q, "university": university, "program": program,
                 "professor": professor, "semester": semester,
                 "doc_type": doc_type, "sort": sort},
    )
