from flask import render_template, request, jsonify, redirect, url_for
from flask_login import current_user
from app.main import bp
from app.models import Note, Folder

@bp.route('/')
def index():
    """Home page"""
    if current_user.is_authenticated:
        # Show recent notes and folders for logged-in users
        recent_notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.updated_at.desc()).limit(5).all()
        folders = Folder.query.filter_by(user_id=current_user.id, parent_id=None).limit(5).all()
        return render_template('main/dashboard.html', recent_notes=recent_notes, folders=folders)
    else:
        return render_template('main/index.html')

@bp.route('/search')
def search():
    """Global search across notes and folders"""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    
    query = request.args.get('q', '')
    if not query:
        return redirect(url_for('main.index'))
    
    # Search notes
    notes = Note.query.filter(
        Note.user_id == current_user.id,
        (Note.title.contains(query) | Note.content.contains(query))
    ).order_by(Note.updated_at.desc()).all()
    
    # Search folders
    folders = Folder.query.filter(
        Folder.user_id == current_user.id,
        (Folder.name.contains(query) | Folder.description.contains(query))
    ).order_by(Folder.updated_at.desc()).all()
    
    return render_template('main/search.html', notes=notes, folders=folders, query=query)
