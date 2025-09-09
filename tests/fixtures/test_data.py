"""
Test data fixtures for NoteIt application
"""
import factory
from app.models import User, Note, Folder

class UserFactory(factory.alchemy.SQLAlchemyModelFactory):
    """Factory for creating test users"""
    class Meta:
        model = User
        sqlalchemy_session_persistence = "commit"
    
    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    password_hash = factory.LazyFunction(lambda: User().set_password("testpass123") or "hashed_password")
    is_active = True

class FolderFactory(factory.alchemy.SQLAlchemyModelFactory):
    """Factory for creating test folders"""
    class Meta:
        model = Folder
        sqlalchemy_session_persistence = "commit"
    
    name = factory.Sequence(lambda n: f"Folder {n}")
    description = factory.Faker('text', max_nb_chars=200)
    user = factory.SubFactory(UserFactory)

class NoteFactory(factory.alchemy.SQLAlchemyModelFactory):
    """Factory for creating test notes"""
    class Meta:
        model = Note
        sqlalchemy_session_persistence = "commit"
    
    title = factory.Sequence(lambda n: f"Note {n}")
    content = factory.Faker('text', max_nb_chars=1000)
    user = factory.SubFactory(UserFactory)
    folder = factory.SubFactory(FolderFactory)
    is_favorite = False

# Sample test data
SAMPLE_USERS = [
    {
        'username': 'alice',
        'email': 'alice@example.com',
        'password': 'alicepass123'
    },
    {
        'username': 'bob',
        'email': 'bob@example.com',
        'password': 'bobpass123'
    }
]

SAMPLE_FOLDERS = [
    {
        'name': 'Work',
        'description': 'Work-related notes and documents'
    },
    {
        'name': 'Personal',
        'description': 'Personal notes and thoughts'
    },
    {
        'name': 'Learning',
        'description': 'Educational content and tutorials'
    }
]

SAMPLE_NOTES = [
    {
        'title': 'Meeting Notes',
        'content': 'Notes from the weekly team meeting'
    },
    {
        'title': 'Project Ideas',
        'content': 'List of potential projects to work on'
    },
    {
        'title': 'Python Tutorial',
        'content': 'Learning Python programming basics'
    },
    {
        'title': 'Shopping List',
        'content': 'Items to buy from the grocery store'
    }
]


