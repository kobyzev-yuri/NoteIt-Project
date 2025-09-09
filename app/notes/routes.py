from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.database import db
from app.notes import bp
from app.notes.forms import NoteForm
from app.models import Note, Folder

@bp.route('/')
@login_required
def index():
    """List all notes for current user"""
    page = request.args.get('page', 1, type=int)
    folder_id = request.args.get('folder_id', type=int)
    
    query = Note.query.filter_by(user_id=current_user.id)
    if folder_id:
        query = query.filter_by(folder_id=folder_id)
    
    notes = query.order_by(Note.updated_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    folders = Folder.query.filter_by(user_id=current_user.id).all()
    return render_template('notes/index.html', notes=notes, folders=folders, current_folder=folder_id)

@bp.route('/create', methods=['GET', 'POST'])
@bp.route('/create/<int:folder_id>', methods=['GET', 'POST'])
@login_required
def create(folder_id=None):
    """Create a new note"""
    form = NoteForm(user_id=current_user.id)
    
    # Pre-select folder if provided in URL
    if folder_id:
        form.folder_id.data = folder_id
    
    if form.validate_on_submit():
        note = Note(
            title=form.title.data,
            content=form.content.data,
            user_id=current_user.id,
            folder_id=form.folder_id.data if form.folder_id.data != 0 else None,
            is_favorite=form.is_favorite.data
        )
        db.session.add(note)
        db.session.commit()
        flash('Note created successfully!', 'success')
        return redirect(url_for('notes.view', id=note.id))
    
    return render_template('notes/create.html', form=form)

@bp.route('/<int:id>')
@login_required
def view(id):
    """View a specific note"""
    note = Note.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    return render_template('notes/view.html', note=note)

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit a note"""
    note = Note.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = NoteForm(user_id=current_user.id, obj=note)
    
    if form.validate_on_submit():
        note.title = form.title.data
        note.content = form.content.data
        note.folder_id = form.folder_id.data if form.folder_id.data != 0 else None
        note.is_favorite = form.is_favorite.data
        db.session.commit()
        flash('Note updated successfully!', 'success')
        return redirect(url_for('notes.view', id=note.id))
    
    return render_template('notes/edit.html', form=form, note=note)

@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """Delete a note"""
    note = Note.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(note)
    db.session.commit()
    flash('Note deleted successfully!', 'success')
    return redirect(url_for('notes.index'))

@bp.route('/search')
@login_required
def search():
    """Search notes"""
    query = request.args.get('q', '')
    if not query:
        return redirect(url_for('notes.index'))
    
    notes = Note.query.filter(
        Note.user_id == current_user.id,
        (Note.title.contains(query) | Note.content.contains(query))
    ).order_by(Note.updated_at.desc()).all()
    
    return render_template('notes/search.html', notes=notes, query=query)
