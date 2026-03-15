import re
from flask import Blueprint, request, jsonify, abort
from database import get_document, record_vote

vote_bp = Blueprint("vote", __name__)

HEX64 = re.compile(r"^[0-9a-f]{64}$")


@vote_bp.route("/doc/<doc_id>/upvote", methods=["POST"])
def upvote(doc_id):
    doc = get_document(doc_id)
    if doc is None:
        abort(404)

    data = request.get_json(silent=True) or {}
    token_hash = data.get("token_hash", "")

    if not HEX64.match(token_hash):
        return jsonify({"error": "Invalid token_hash"}), 400

    result = record_vote(token_hash, doc_id)
    return jsonify(result)
