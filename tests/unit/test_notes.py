import pytest
from flask import url_for
from app.models import Note, User, Folder

class TestNoteModel:
    """Test Note model functionality"""
    
    def test_note_creation(self, app, user, folder):
        """Test note creation"""
        with app.app_context():
            note = Note(
                title='Test Note',
                content='This is test content',
                user_id=user.id,
                folder_id=folder.id
            )
            
            assert note.title == 'Test Note'
            assert note.content == 'This is test content'
            assert note.user_id == user.id
            assert note.folder_id == folder.id
            assert note.is_favorite is False
    
    def test_note_repr(self, app, user):
        """Test note string representation"""
        with app.app_context():
            note = Note(title='Test Note', user_id=user.id)
            assert repr(note) == '<Note Test Note>'
    
    def test_note_user_relationship(self, app, user):
        """Test note-user relationship"""
        with app.app_context():
            note = Note(title='Test Note', user_id=user.id)
            db.session.add(note)
            db.session.commit()
            
            assert note.author == user
            assert note in user.notes

class TestNoteRoutes:
    """Test note routes"""
    
    def test_notes_index_requires_auth(self, client):
        """Test notes index requires authentication"""
        response = client.get('/notes/')
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_notes_index_authenticated(self, client, auth):
        """Test notes index for authenticated user"""
        auth.register()
        auth.login()
        
        response = client.get('/notes/')
        assert response.status_code == 200
        assert b'Notes' in response.data
    
    def test_create_note_page(self, client, auth):
        """Test create note page loads"""
        auth.register()
        auth.login()
        
        response = client.get('/notes/create')
        assert response.status_code == 200
        assert b'Create Note' in response.data
    
    def test_create_note(self, client, auth, app):
        """Test note creation"""
        auth.register()
        auth.login()
        
        response = client.post('/notes/create', data={
            'title': 'New Note',
            'content': 'This is new content',
            'folder_id': 0,  # No folder
            'is_favorite': False
        })
        
        assert response.status_code == 302  # Redirect after creation
        
        with app.app_context():
            note = Note.query.filter_by(title='New Note').first()
            assert note is not None
            assert note.content == 'This is new content'
    
    def test_view_note(self, client, auth, note):
        """Test viewing a note"""
        auth.login()
        
        response = client.get(f'/notes/{note.id}')
        assert response.status_code == 200
        assert b'Test Note' in response.data
        assert b'This is test content' in response.data
    
    def test_view_nonexistent_note(self, client, auth):
        """Test viewing a nonexistent note"""
        auth.register()
        auth.login()
        
        response = client.get('/notes/999')
        assert response.status_code == 404
    
    def test_edit_note_page(self, client, auth, note):
        """Test edit note page loads"""
        auth.login()
        
        response = client.get(f'/notes/{note.id}/edit')
        assert response.status_code == 200
        assert b'Edit Note' in response.data
    
    def test_edit_note(self, client, auth, note, app):
        """Test note editing"""
        auth.login()
        
        response = client.post(f'/notes/{note.id}/edit', data={
            'title': 'Updated Note',
            'content': 'This is updated content',
            'folder_id': 0,
            'is_favorite': True
        })
        
        assert response.status_code == 302  # Redirect after update
        
        with app.app_context():
            updated_note = Note.query.get(note.id)
            assert updated_note.title == 'Updated Note'
            assert updated_note.content == 'This is updated content'
            assert updated_note.is_favorite is True
    
    def test_delete_note(self, client, auth, note, app):
        """Test note deletion"""
        auth.login()
        
        response = client.post(f'/notes/{note.id}/delete')
        assert response.status_code == 302  # Redirect after deletion
        
        with app.app_context():
            deleted_note = Note.query.get(note.id)
            assert deleted_note is None
    
    def test_note_search(self, client, auth, note):
        """Test note search functionality"""
        auth.login()
        
        response = client.get('/notes/search?q=Test')
        assert response.status_code == 200
        assert b'Test Note' in response.data
    
    def test_note_search_no_results(self, client, auth):
        """Test note search with no results"""
        auth.register()
        auth.login()
        
        response = client.get('/notes/search?q=nonexistent')
        assert response.status_code == 200
        assert b'No notes found' in response.data or b'Search' in response.data
    
    def test_user_cannot_access_other_user_notes(self, client, auth, app):
        """Test that users cannot access other users' notes"""
        # Create first user and note
        auth.register('user1', 'user1@example.com', 'pass123')
        auth.login('user1', 'pass123')
        
        response = client.post('/notes/create', data={
            'title': 'User1 Note',
            'content': 'User1 content',
            'folder_id': 0,
            'is_favorite': False
        })
        
        # Logout and create second user
        auth.logout()
        auth.register('user2', 'user2@example.com', 'pass123')
        auth.login('user2', 'pass123')
        
        with app.app_context():
            user1_note = Note.query.filter_by(title='User1 Note').first()
            
            # Try to access user1's note as user2
            response = client.get(f'/notes/{user1_note.id}')
            assert response.status_code == 404


