from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Note

notes_bp = Blueprint("notes", __name__, url_prefix="/notes")

PAGE_SIZE = 10


@notes_bp.route("", methods=["GET"])
@jwt_required()
def get_notes():
    user_id = int(get_jwt_identity())

    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", PAGE_SIZE, type=int), 50)

    pagination = (
        Note.query.filter_by(user_id=user_id)
        .order_by(Note.updated_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    return jsonify(
        {
            "notes": [note.to_dict() for note in pagination.items],
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }
    ), 200


@notes_bp.route("", methods=["POST"])
@jwt_required()
def create_note():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()
    category = data.get("category", "general").strip()

    if not title or not content:
        return jsonify({"error": "title and content are required."}), 400

    note = Note(title=title, content=content, category=category, user_id=user_id)
    db.session.add(note)
    db.session.commit()

    return jsonify({"note": note.to_dict()}), 201


@notes_bp.route("/<int:note_id>", methods=["PATCH"])
@jwt_required()
def update_note(note_id):
    user_id = int(get_jwt_identity())
    note = db.session.get(Note, note_id)

    if not note:
        return jsonify({"error": "Note not found."}), 404

    if note.user_id != user_id:
        return jsonify({"error": "You are not authorised to edit this note."}), 403

    data = request.get_json(silent=True) or {}
    updated = False

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "title cannot be blank."}), 400
        note.title = title
        updated = True

    if "content" in data:
        content = data["content"].strip()
        if not content:
            return jsonify({"error": "content cannot be blank."}), 400
        note.content = content
        updated = True

    if "category" in data:
        note.category = data["category"].strip()
        updated = True

    if not updated:
        return jsonify({"error": "No valid fields provided to update."}), 400

    db.session.commit()
    return jsonify({"note": note.to_dict()}), 200


@notes_bp.route("/<int:note_id>", methods=["DELETE"])
@jwt_required()
def delete_note(note_id):
    user_id = int(get_jwt_identity())
    note = db.session.get(Note, note_id)

    if not note:
        return jsonify({"error": "Note not found."}), 404

    if note.user_id != user_id:
        return jsonify({"error": "You are not authorised to delete this note."}), 403

    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": f"Note '{note.title}' deleted successfully."}), 200
