"""
Basic tests to verify application structure and imports
"""
import pytest
from application import create_app
from app.database import db
from app.models import User, Note, Folder

def test_app_creation():
    """Test that the app can be created"""
    app = create_app()
    assert app is not None
    assert app.config['TESTING'] is False  # Default config

def test_app_factory():
    """Test app factory pattern"""
    app = create_app()
    assert app.config['SECRET_KEY'] is not None
    assert 'SQLALCHEMY_DATABASE_URI' in app.config

def test_models_import():
    """Test that all models can be imported"""
    assert User is not None
    assert Note is not None
    assert Folder is not None

def test_database_creation(app):
    """Test that database tables can be created"""
    with app.app_context():
        # This should not raise an exception
        db.create_all()
        
        # Verify tables exist
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        assert 'user' in tables
        assert 'note' in tables
        assert 'folder' in tables

def test_blueprint_registration(app):
    """Test that all blueprints are registered"""
    blueprint_names = [bp.name for bp in app.blueprints.values()]
    
    assert 'auth' in blueprint_names
    assert 'notes' in blueprint_names
    assert 'folders' in blueprint_names
    assert 'main' in blueprint_names
