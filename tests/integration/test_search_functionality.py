import pytest
from app.models import User, Note, Folder

class TestSearchIntegration:
    """Integration tests for search functionality"""
    
    def test_global_search_notes_and_folders(self, client, auth, app):
        """Test global search across notes and folders"""
        # Register and login
        auth.register('searchuser', 'search@example.com', 'pass123')
        auth.login('searchuser', 'pass123')
        
        with app.app_context():
            # Create test data
            folder1 = Folder(name='Python Projects', description='All Python related projects', user_id=1)
            folder2 = Folder(name='Web Development', description='Frontend and backend development', user_id=1)
            
            note1 = Note(title='Python Basics', content='Learn Python programming fundamentals', user_id=1, folder_id=1)
            note2 = Note(title='Django Tutorial', content='Build web apps with Django framework', user_id=1, folder_id=2)
            note3 = Note(title='JavaScript Guide', content='Master JavaScript for web development', user_id=1, folder_id=2)
            
            db.session.add_all([folder1, folder2, note1, note2, note3])
            db.session.commit()
        
        # Search for 'Python' - should find folder and note
        response = client.get('/main/search?q=Python')
        assert response.status_code == 200
        assert b'Python Projects' in response.data
        assert b'Python Basics' in response.data
        
        # Search for 'web' - should find folder and notes
        response = client.get('/main/search?q=web')
        assert response.status_code == 200
        assert b'Web Development' in response.data
        assert b'Django Tutorial' in response.data
        assert b'JavaScript Guide' in response.data
        
        # Search for 'Django' - should find only the note
        response = client.get('/main/search?q=Django')
        assert response.status_code == 200
        assert b'Django Tutorial' in response.data
        assert b'Python Projects' not in response.data
    
    def test_notes_specific_search(self, client, auth, app):
        """Test notes-specific search functionality"""
        # Register and login
        auth.register('notesearch', 'notesearch@example.com', 'pass123')
        auth.login('notesearch', 'pass123')
        
        with app.app_context():
            # Create test notes
            notes_data = [
                {'title': 'Machine Learning', 'content': 'Introduction to ML algorithms and techniques'},
                {'title': 'Deep Learning', 'content': 'Neural networks and deep learning models'},
                {'title': 'Data Analysis', 'content': 'Statistical analysis and data visualization'},
                {'title': 'Python Libraries', 'content': 'NumPy, Pandas, and Scikit-learn for ML'}
            ]
            
            for note_data in notes_data:
                note = Note(
                    title=note_data['title'],
                    content=note_data['content'],
                    user_id=1
                )
                db.session.add(note)
            db.session.commit()
        
        # Search for 'learning' in notes
        response = client.get('/notes/search?q=learning')
        assert response.status_code == 200
        assert b'Machine Learning' in response.data
        assert b'Deep Learning' in response.data
        assert b'Data Analysis' not in response.data
        
        # Search for 'Python' in notes
        response = client.get('/notes/search?q=Python')
        assert response.status_code == 200
        assert b'Python Libraries' in response.data
    
    def test_search_case_insensitive(self, client, auth, app):
        """Test that search is case insensitive"""
        # Register and login
        auth.register('casesearch', 'casesearch@example.com', 'pass123')
        auth.login('casesearch', 'pass123')
        
        with app.app_context():
            note = Note(
                title='JavaScript Programming',
                content='Learn JavaScript for web development',
                user_id=1
            )
            db.session.add(note)
            db.session.commit()
        
        # Search with different cases
        test_cases = ['javascript', 'JAVASCRIPT', 'JavaScript', 'JaVaScRiPt']
        
        for query in test_cases:
            response = client.get(f'/notes/search?q={query}')
            assert response.status_code == 200
            assert b'JavaScript Programming' in response.data
    
    def test_search_partial_matches(self, client, auth, app):
        """Test search with partial matches"""
        # Register and login
        auth.register('partialsearch', 'partialsearch@example.com', 'pass123')
        auth.login('partialsearch', 'pass123')
        
        with app.app_context():
            notes_data = [
                {'title': 'Programming Fundamentals', 'content': 'Basic programming concepts'},
                {'title': 'Advanced Programming', 'content': 'Complex programming techniques'},
                {'title': 'Web Programming', 'content': 'Programming for the web'},
                {'title': 'Data Structures', 'content': 'Arrays, lists, and trees'}
            ]
            
            for note_data in notes_data:
                note = Note(
                    title=note_data['title'],
                    content=note_data['content'],
                    user_id=1
                )
                db.session.add(note)
            db.session.commit()
        
        # Search for partial matches
        response = client.get('/notes/search?q=program')
        assert response.status_code == 200
        assert b'Programming Fundamentals' in response.data
        assert b'Advanced Programming' in response.data
        assert b'Web Programming' in response.data
        assert b'Data Structures' not in response.data
    
    def test_search_empty_query(self, client, auth):
        """Test search with empty query"""
        # Register and login
        auth.register('emptysearch', 'emptysearch@example.com', 'pass123')
        auth.login('emptysearch', 'pass123')
        
        # Search with empty query should redirect to notes index
        response = client.get('/notes/search?q=')
        assert response.status_code == 302
        
        # Global search with empty query should redirect to main index
        response = client.get('/main/search?q=')
        assert response.status_code == 302
    
    def test_search_no_results(self, client, auth):
        """Test search with no matching results"""
        # Register and login
        auth.register('noresults', 'noresults@example.com', 'pass123')
        auth.login('noresults', 'pass123')
        
        # Search for something that doesn't exist
        response = client.get('/notes/search?q=nonexistent')
        assert response.status_code == 200
        # Should show search page with no results message
    
    def test_search_user_isolation(self, client, auth, app):
        """Test that search only returns results for the current user"""
        # Create first user with data
        auth.register('searchuser1', 'search1@example.com', 'pass123')
        auth.login('searchuser1', 'pass123')
        
        with app.app_context():
            note = Note(
                title='User1 Private Note',
                content='This is private to user1',
                user_id=1
            )
            db.session.add(note)
            db.session.commit()
        
        # Logout and create second user
        auth.logout()
        auth.register('searchuser2', 'search2@example.com', 'pass123')
        auth.login('searchuser2', 'pass123')
        
        # Search for content that exists in user1's data
        response = client.get('/notes/search?q=User1')
        assert response.status_code == 200
        assert b'User1 Private Note' not in response.data


