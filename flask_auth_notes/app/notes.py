from flask import Blueprint, request, session, jsonify
from app import db
from app.models import Note
from app.utils import login_required

notes_bp = Blueprint('notes', __name__)

def current_user_id():
    return session.get('user_id')

@notes_bp.route('/', methods=['GET'])
@login_required
def get_notes():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    if per_page > 50:
        per_page = 50

    pagination = Note.query.filter_by(user_id=current_user_id()) \
                           .order_by(Note.created_at.desc()) \
                           .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'notes': [n.to_dict() for n in pagination.items],
        'total': pagination.total,
        'page': pagination.page,
        'pages': pagination.pages,
        'per_page': pagination.per_page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    }), 200

@notes_bp.route('/<int:note_id>', methods=['GET'])
@login_required
def get_note(note_id):
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    if note.user_id != current_user_id():
        return jsonify({'error': 'Forbidden'}), 403
    return jsonify(note.to_dict()), 200

@notes_bp.route('/', methods=['POST'])
@login_required
def create_note():
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')
    if not title or not content:
        return jsonify({'error': 'Title and content required'}), 400

    note = Note(title=title, content=content, user_id=current_user_id())
    db.session.add(note)
    db.session.commit()
    return jsonify(note.to_dict()), 201

@notes_bp.route('/<int:note_id>', methods=['PUT'])
@login_required
def update_note(note_id):
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    if note.user_id != current_user_id():
        return jsonify({'error': 'Forbidden'}), 403

    data = request.get_json()
    if 'title' in data:
        note.title = data['title']
    if 'content' in data:
        note.content = data['content']
    db.session.commit()
    return jsonify(note.to_dict()), 200

@notes_bp.route('/<int:note_id>', methods=['DELETE'])
@login_required
def delete_note(note_id):
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    if note.user_id != current_user_id():
        return jsonify({'error': 'Forbidden'}), 403

    db.session.delete(note)
    db.session.commit()
    return jsonify({'message': 'Note deleted'}), 200