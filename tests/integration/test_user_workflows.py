import pytest
from app.models import User, Note, Folder

class TestUserWorkflows:
    """Integration tests for complete user workflows"""
    
    def test_complete_user_registration_and_login_workflow(self, client, app):
        """Test complete user registration and login workflow"""
        # Register a new user
        response = client.post('/auth/register', data={
            'username': 'workflowuser',
            'email': 'workflow@example.com',
            'password': 'workflowpass123',
            'password2': 'workflowpass123'
        })
        assert response.status_code == 302
        
        # Verify user was created
        with app.app_context():
            user = User.query.filter_by(username='workflowuser').first()
            assert user is not None
            assert user.email == 'workflow@example.com'
        
        # Login with the new user
        response = client.post('/auth/login', data={
            'username': 'workflowuser',
            'password': 'workflowpass123',
            'remember_me': False
        })
        assert response.status_code == 302
        
        # Verify we can access protected routes
        response = client.get('/notes/')
        assert response.status_code == 200
    
    def test_complete_note_creation_workflow(self, client, auth, app):
        """Test complete note creation and management workflow"""
        # Register and login
        auth.register('noteworkflow', 'note@example.com', 'pass123')
        auth.login('noteworkflow', 'pass123')
        
        # Create a note
        response = client.post('/notes/create', data={
            'title': 'Workflow Note',
            'content': 'This is a workflow test note',
            'folder_id': 0,
            'is_favorite': True
        })
        assert response.status_code == 302
        
        # Verify note was created
        with app.app_context():
            note = Note.query.filter_by(title='Workflow Note').first()
            assert note is not None
            assert note.content == 'This is a workflow test note'
            assert note.is_favorite is True
        
        # View the note
        response = client.get(f'/notes/{note.id}')
        assert response.status_code == 200
        assert b'Workflow Note' in response.data
        
        # Edit the note
        response = client.post(f'/notes/{note.id}/edit', data={
            'title': 'Updated Workflow Note',
            'content': 'This is updated workflow content',
            'folder_id': 0,
            'is_favorite': False
        })
        assert response.status_code == 302
        
        # Verify note was updated
        with app.app_context():
            updated_note = Note.query.get(note.id)
            assert updated_note.title == 'Updated Workflow Note'
            assert updated_note.is_favorite is False
    
    def test_complete_folder_creation_workflow(self, client, auth, app):
        """Test complete folder creation and management workflow"""
        # Register and login
        auth.register('folderworkflow', 'folder@example.com', 'pass123')
        auth.login('folderworkflow', 'pass123')
        
        # Create a folder
        response = client.post('/folders/create', data={
            'name': 'Workflow Folder',
            'description': 'This is a workflow test folder',
            'parent_id': 0
        })
        assert response.status_code == 302
        
        # Verify folder was created
        with app.app_context():
            folder = Folder.query.filter_by(name='Workflow Folder').first()
            assert folder is not None
            assert folder.description == 'This is a workflow test folder'
        
        # View the folder
        response = client.get(f'/folders/{folder.id}')
        assert response.status_code == 200
        assert b'Workflow Folder' in response.data
        
        # Create a note in the folder
        response = client.post('/notes/create', data={
            'title': 'Note in Folder',
            'content': 'This note is in the workflow folder',
            'folder_id': folder.id,
            'is_favorite': False
        })
        assert response.status_code == 302
        
        # Verify note was created in folder
        with app.app_context():
            note = Note.query.filter_by(title='Note in Folder').first()
            assert note is not None
            assert note.folder_id == folder.id
    
    def test_search_workflow(self, client, auth, app):
        """Test complete search workflow"""
        # Register and login
        auth.register('searchworkflow', 'search@example.com', 'pass123')
        auth.login('searchworkflow', 'pass123')
        
        # Create multiple notes with different content
        notes_data = [
            {'title': 'Python Programming', 'content': 'Learn Python basics'},
            {'title': 'Web Development', 'content': 'Build web applications'},
            {'title': 'Data Science', 'content': 'Analyze data with Python'}
        ]
        
        with app.app_context():
            for note_data in notes_data:
                note = Note(
                    title=note_data['title'],
                    content=note_data['content'],
                    user_id=1  # The user we just created
                )
                db.session.add(note)
            db.session.commit()
        
        # Search for Python-related content
        response = client.get('/main/search?q=Python')
        assert response.status_code == 200
        assert b'Python Programming' in response.data
        assert b'Data Science' in response.data
        
        # Search for web-related content
        response = client.get('/main/search?q=web')
        assert response.status_code == 200
        assert b'Web Development' in response.data
    
    def test_user_isolation_workflow(self, client, auth, app):
        """Test that users cannot access each other's data"""
        # Create first user and some data
        auth.register('user1', 'user1@example.com', 'pass123')
        auth.login('user1', 'pass123')
        
        # Create a note and folder for user1
        response = client.post('/notes/create', data={
            'title': 'User1 Private Note',
            'content': 'This is private to user1',
            'folder_id': 0,
            'is_favorite': False
        })
        assert response.status_code == 302
        
        response = client.post('/folders/create', data={
            'name': 'User1 Private Folder',
            'description': 'Private folder for user1',
            'parent_id': 0
        })
        assert response.status_code == 302
        
        # Logout and create second user
        auth.logout()
        auth.register('user2', 'user2@example.com', 'pass123')
        auth.login('user2', 'pass123')
        
        with app.app_context():
            # Get user1's data
            user1_note = Note.query.filter_by(title='User1 Private Note').first()
            user1_folder = Folder.query.filter_by(name='User1 Private Folder').first()
            
            # Try to access user1's note as user2
            response = client.get(f'/notes/{user1_note.id}')
            assert response.status_code == 404
            
            # Try to access user1's folder as user2
            response = client.get(f'/folders/{user1_folder.id}')
            assert response.status_code == 404
            
            # Try to edit user1's note as user2
            response = client.post(f'/notes/{user1_note.id}/edit', data={
                'title': 'Hacked Note',
                'content': 'This should not work',
                'folder_id': 0,
                'is_favorite': False
            })
            assert response.status_code == 404
    
    def test_logout_and_session_cleanup_workflow(self, client, auth):
        """Test logout and session cleanup"""
        # Register and login
        auth.register('sessionuser', 'session@example.com', 'pass123')
        auth.login('sessionuser', 'pass123')
        
        # Verify we can access protected routes
        response = client.get('/notes/')
        assert response.status_code == 200
        
        # Logout
        response = client.get('/auth/logout')
        assert response.status_code == 302
        
        # Verify we can no longer access protected routes
        response = client.get('/notes/')
        assert response.status_code == 302
        assert '/auth/login' in response.location


