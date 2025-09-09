import pytest
import tempfile
import os
from application import create_app
from app.database import db
from app.models import User, Note, Folder

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    # Create a temporary file to serve as the database
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False,  # Disable CSRF for testing
    })
    
    with app.app_context():
        db.create_all()
        yield app
    
    # Clean up
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()

@pytest.fixture
def auth(client):
    """Authentication helper for tests."""
    class AuthActions:
        def __init__(self, client):
            self._client = client
        
        def register(self, username='testuser', email='test@example.com', password='testpass123'):
            return self._client.post('/auth/register', data={
                'username': username,
                'email': email,
                'password': password,
                'password2': password
            })
        
        def login(self, username='testuser', password='testpass123'):
            return self._client.post('/auth/login', data={
                'username': username,
                'password': password,
                'remember_me': False
            })
        
        def logout(self):
            return self._client.get('/auth/logout')
    
    return AuthActions(client)

@pytest.fixture
def user(app):
    """Create a test user."""
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('testpass123')
        db.session.add(user)
        db.session.commit()
        return user

@pytest.fixture
def folder(app, user):
    """Create a test folder."""
    with app.app_context():
        folder = Folder(name='Test Folder', description='Test Description', user_id=user.id)
        db.session.add(folder)
        db.session.commit()
        return folder

@pytest.fixture
def note(app, user, folder):
    """Create a test note."""
    with app.app_context():
        note = Note(
            title='Test Note',
            content='This is test content',
            user_id=user.id,
            folder_id=folder.id
        )
        db.session.add(note)
        db.session.commit()
        return note
