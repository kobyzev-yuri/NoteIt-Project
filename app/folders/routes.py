from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.database import db
from app.folders import bp
from app.folders.forms import FolderForm
from app.models import Folder, Note

@bp.route('/')
@login_required
def index():
    """List all folders for current user"""
    folders = Folder.query.filter_by(user_id=current_user.id, parent_id=None).all()
    return render_template('folders/index.html', folders=folders)

@bp.route('/create', methods=['GET', 'POST'])
@bp.route('/create/<int:parent_id>', methods=['GET', 'POST'])
@login_required
def create(parent_id=None):
    """Create a new folder"""
    form = FolderForm(user_id=current_user.id)
    
    # Pre-select parent folder if provided in URL
    if parent_id:
        form.parent_id.data = parent_id
    
    if form.validate_on_submit():
        folder = Folder(
            name=form.name.data,
            description=form.description.data,
            user_id=current_user.id,
            parent_id=form.parent_id.data if form.parent_id.data != 0 else None
        )
        db.session.add(folder)
        db.session.commit()
        flash('Folder created successfully!', 'success')
        return redirect(url_for('folders.view', id=folder.id))
    
    return render_template('folders/create.html', form=form)

@bp.route('/<int:id>')
@login_required
def view(id):
    """View a specific folder and its contents"""
    folder = Folder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    notes = Note.query.filter_by(folder_id=id, user_id=current_user.id).order_by(Note.updated_at.desc()).all()
    subfolders = Folder.query.filter_by(parent_id=id, user_id=current_user.id).all()
    return render_template('folders/view.html', folder=folder, notes=notes, subfolders=subfolders)

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit a folder"""
    folder = Folder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = FolderForm(user_id=current_user.id, obj=folder)
    
    # Exclude current folder from parent choices to prevent circular references
    form.parent_id.choices = [(0, 'No Parent')] + [
        (f.id, f.name) for f in Folder.query.filter_by(user_id=current_user.id).all() 
        if f.id != id
    ]
    
    if form.validate_on_submit():
        folder.name = form.name.data
        folder.description = form.description.data
        folder.parent_id = form.parent_id.data if form.parent_id.data != 0 else None
        db.session.commit()
        flash('Folder updated successfully!', 'success')
        return redirect(url_for('folders.view', id=folder.id))
    
    return render_template('folders/edit.html', form=form, folder=folder)

@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    """Delete a folder"""
    folder = Folder.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    # Check if folder has notes or subfolders
    if folder.notes.count() > 0 or folder.children.count() > 0:
        flash('Cannot delete folder with notes or subfolders. Please move or delete them first.', 'error')
        return redirect(url_for('folders.view', id=id))
    
    db.session.delete(folder)
    db.session.commit()
    flash('Folder deleted successfully!', 'success')
    return redirect(url_for('folders.index'))
