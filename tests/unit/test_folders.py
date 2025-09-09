import pytest
from flask import url_for
from app.models import Folder, User, Note

class TestFolderModel:
    """Test Folder model functionality"""
    
    def test_folder_creation(self, app, user):
        """Test folder creation"""
        with app.app_context():
            folder = Folder(
                name='Test Folder',
                description='Test Description',
                user_id=user.id
            )
            
            assert folder.name == 'Test Folder'
            assert folder.description == 'Test Description'
            assert folder.user_id == user.id
            assert folder.parent_id is None
    
    def test_folder_repr(self, app, user):
        """Test folder string representation"""
        with app.app_context():
            folder = Folder(name='Test Folder', user_id=user.id)
            assert repr(folder) == '<Folder Test Folder>'
    
    def test_folder_user_relationship(self, app, user):
        """Test folder-user relationship"""
        with app.app_context():
            folder = Folder(name='Test Folder', user_id=user.id)
            db.session.add(folder)
            db.session.commit()
            
            assert folder.owner == user
            assert folder in user.folders
    
    def test_folder_hierarchy(self, app, user):
        """Test folder parent-child relationships"""
        with app.app_context():
            parent = Folder(name='Parent Folder', user_id=user.id)
            child = Folder(name='Child Folder', user_id=user.id, parent_id=parent.id)
            
            db.session.add_all([parent, child])
            db.session.commit()
            
            assert child.parent == parent
            assert child in parent.children

class TestFolderRoutes:
    """Test folder routes"""
    
    def test_folders_index_requires_auth(self, client):
        """Test folders index requires authentication"""
        response = client.get('/folders/')
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_folders_index_authenticated(self, client, auth):
        """Test folders index for authenticated user"""
        auth.register()
        auth.login()
        
        response = client.get('/folders/')
        assert response.status_code == 200
        assert b'Folders' in response.data
    
    def test_create_folder_page(self, client, auth):
        """Test create folder page loads"""
        auth.register()
        auth.login()
        
        response = client.get('/folders/create')
        assert response.status_code == 200
        assert b'Create Folder' in response.data
    
    def test_create_folder(self, client, auth, app):
        """Test folder creation"""
        auth.register()
        auth.login()
        
        response = client.post('/folders/create', data={
            'name': 'New Folder',
            'description': 'This is a new folder',
            'parent_id': 0  # No parent
        })
        
        assert response.status_code == 302  # Redirect after creation
        
        with app.app_context():
            folder = Folder.query.filter_by(name='New Folder').first()
            assert folder is not None
            assert folder.description == 'This is a new folder'
    
    def test_view_folder(self, client, auth, folder):
        """Test viewing a folder"""
        auth.login()
        
        response = client.get(f'/folders/{folder.id}')
        assert response.status_code == 200
        assert b'Test Folder' in response.data
        assert b'Test Description' in response.data
    
    def test_view_nonexistent_folder(self, client, auth):
        """Test viewing a nonexistent folder"""
        auth.register()
        auth.login()
        
        response = client.get('/folders/999')
        assert response.status_code == 404
    
    def test_edit_folder_page(self, client, auth, folder):
        """Test edit folder page loads"""
        auth.login()
        
        response = client.get(f'/folders/{folder.id}/edit')
        assert response.status_code == 200
        assert b'Edit Folder' in response.data
    
    def test_edit_folder(self, client, auth, folder, app):
        """Test folder editing"""
        auth.login()
        
        response = client.post(f'/folders/{folder.id}/edit', data={
            'name': 'Updated Folder',
            'description': 'This is updated description',
            'parent_id': 0
        })
        
        assert response.status_code == 302  # Redirect after update
        
        with app.app_context():
            updated_folder = Folder.query.get(folder.id)
            assert updated_folder.name == 'Updated Folder'
            assert updated_folder.description == 'This is updated description'
    
    def test_delete_empty_folder(self, client, auth, app):
        """Test deleting an empty folder"""
        auth.register()
        auth.login()
        
        # Create a folder
        response = client.post('/folders/create', data={
            'name': 'Empty Folder',
            'description': 'This folder will be deleted',
            'parent_id': 0
        })
        
        with app.app_context():
            folder = Folder.query.filter_by(name='Empty Folder').first()
            
            # Delete the folder
            response = client.post(f'/folders/{folder.id}/delete')
            assert response.status_code == 302  # Redirect after deletion
            
            deleted_folder = Folder.query.get(folder.id)
            assert deleted_folder is None
    
    def test_delete_folder_with_notes(self, client, auth, note, app):
        """Test that folders with notes cannot be deleted"""
        auth.login()
        
        with app.app_context():
            folder = note.folder
            
            response = client.post(f'/folders/{folder.id}/delete')
            assert response.status_code == 302  # Redirect back to folder view
            
            # Follow redirect to see error message
            response = client.get(f'/folders/{folder.id}')
            assert b'Cannot delete folder with notes' in response.data
    
    def test_create_subfolder(self, client, auth, folder, app):
        """Test creating a subfolder"""
        auth.login()
        
        response = client.post('/folders/create', data={
            'name': 'Subfolder',
            'description': 'This is a subfolder',
            'parent_id': folder.id
        })
        
        assert response.status_code == 302  # Redirect after creation
        
        with app.app_context():
            subfolder = Folder.query.filter_by(name='Subfolder').first()
            assert subfolder is not None
            assert subfolder.parent_id == folder.id
    
    def test_user_cannot_access_other_user_folders(self, client, auth, app):
        """Test that users cannot access other users' folders"""
        # Create first user and folder
        auth.register('user1', 'user1@example.com', 'pass123')
        auth.login('user1', 'pass123')
        
        response = client.post('/folders/create', data={
            'name': 'User1 Folder',
            'description': 'User1 folder',
            'parent_id': 0
        })
        
        # Logout and create second user
        auth.logout()
        auth.register('user2', 'user2@example.com', 'pass123')
        auth.login('user2', 'pass123')
        
        with app.app_context():
            user1_folder = Folder.query.filter_by(name='User1 Folder').first()
            
            # Try to access user1's folder as user2
            response = client.get(f'/folders/{user1_folder.id}')
            assert response.status_code == 404


