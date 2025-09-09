import pytest
from flask import url_for
from app.models import User

class TestUserModel:
    """Test User model functionality"""
    
    def test_user_creation(self, app):
        """Test user creation"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            user.set_password('testpass123')
            
            assert user.username == 'testuser'
            assert user.email == 'test@example.com'
            assert user.password_hash is not None
            assert user.password_hash != 'testpass123'  # Should be hashed
    
    def test_password_hashing(self, app):
        """Test password hashing and verification"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            user.set_password('testpass123')
            
            assert user.check_password('testpass123') is True
            assert user.check_password('wrongpassword') is False
    
    def test_user_repr(self, app):
        """Test user string representation"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            assert repr(user) == '<User testuser>'

class TestAuthRoutes:
    """Test authentication routes"""
    
    def test_login_page_loads(self, client):
        """Test login page loads correctly"""
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'Sign In' in response.data
    
    def test_register_page_loads(self, client):
        """Test registration page loads correctly"""
        response = client.get('/auth/register')
        assert response.status_code == 200
        assert b'Register' in response.data
    
    def test_user_registration(self, client, app):
        """Test user registration"""
        response = client.post('/auth/register', data={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'password2': 'newpass123'
        })
        
        assert response.status_code == 302  # Redirect after successful registration
        
        with app.app_context():
            user = User.query.filter_by(username='newuser').first()
            assert user is not None
            assert user.email == 'newuser@example.com'
    
    def test_duplicate_username_registration(self, client, user):
        """Test registration with duplicate username"""
        response = client.post('/auth/register', data={
            'username': 'testuser',  # Already exists
            'email': 'different@example.com',
            'password': 'newpass123',
            'password2': 'newpass123'
        })
        
        assert response.status_code == 200  # Form validation error
        assert b'Please use a different username' in response.data
    
    def test_duplicate_email_registration(self, client, user):
        """Test registration with duplicate email"""
        response = client.post('/auth/register', data={
            'username': 'differentuser',
            'email': 'test@example.com',  # Already exists
            'password': 'newpass123',
            'password2': 'newpass123'
        })
        
        assert response.status_code == 200  # Form validation error
        assert b'Please use a different email address' in response.data
    
    def test_user_login(self, client, user):
        """Test user login"""
        response = client.post('/auth/login', data={
            'username': 'testuser',
            'password': 'testpass123',
            'remember_me': False
        })
        
        assert response.status_code == 302  # Redirect after successful login
    
    def test_invalid_login(self, client):
        """Test login with invalid credentials"""
        response = client.post('/auth/login', data={
            'username': 'nonexistent',
            'password': 'wrongpassword',
            'remember_me': False
        })
        
        assert response.status_code == 302  # Redirect to login page
        # Follow redirect to see flash message
        response = client.get('/auth/login')
        assert b'Invalid username or password' in response.data
    
    def test_logout(self, client, auth):
        """Test user logout"""
        # First login
        auth.login()
        
        # Then logout
        response = client.get('/auth/logout')
        assert response.status_code == 302  # Redirect after logout
    
    def test_protected_route_redirect(self, client):
        """Test that protected routes redirect to login"""
        response = client.get('/notes/')
        assert response.status_code == 302
        assert '/auth/login' in response.location


