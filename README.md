# NoteIt - Multi-User Markdown Note-Taking Application

A modern, desktop-style markdown note-taking application built with Python Flask, featuring user authentication, folder organization, and powerful search capabilities.

## 🚀 Features

- **User Authentication**: Secure registration and login system
- **Note Management**: Create, read, update, and delete markdown notes
- **Folder Organization**: Organize notes in hierarchical folders
- **Advanced Search**: Search across notes and folders with full-text search
- **User Isolation**: Complete data separation between users
- **Responsive Design**: Modern Bootstrap 5 interface
- **Security**: CSRF protection and secure password hashing

## 🏗️ Architecture

### Tech Stack
- **Backend**: Python Flask with Blueprint architecture
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML/CSS/JavaScript with Bootstrap 5
- **Authentication**: Flask-Login with secure password hashing
- **Forms**: Flask-WTF with CSRF protection

### Project Structure
```
NoteIt-Project/
├── app/                    # Main application package
│   ├── auth/              # Authentication blueprint
│   ├── notes/             # Notes management blueprint
│   ├── folders/           # Folder management blueprint
│   ├── main/              # Main routes blueprint
│   ├── models.py          # Database models
│   └── templates/         # HTML templates
├── tests/                 # Comprehensive test suite
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── fixtures/          # Test data fixtures
├── app.py                 # Application factory
├── requirements.txt       # Python dependencies
└── run_tests.py          # Test runner script
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip (Python package installer)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd NoteIt-Project
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

5. **Initialize the database**
   ```bash
   python app.py
   # The database will be created automatically on first run
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

The application will be available at `http://localhost:5000`

## 🧪 Testing

This project includes a comprehensive test suite with unit tests, integration tests, and test fixtures.

### Test Structure
- **Unit Tests**: Test individual components (models, forms, routes)
- **Integration Tests**: Test complete workflows and user interactions
- **Test Fixtures**: Reusable test data and factory patterns

### Running Tests

#### Option 1: Using the test runner script
```bash
python run_tests.py
```

#### Option 2: Using pytest directly
```bash
# Run all tests
pytest

# Run only unit tests
pytest tests/unit/

# Run only integration tests
pytest tests/integration/

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_auth.py
```

#### Option 3: Run specific test categories
```bash
# Run tests with markers
pytest -m unit
pytest -m integration
```

### Test Coverage
The test suite provides comprehensive coverage including:
- ✅ User authentication (registration, login, logout)
- ✅ Note CRUD operations
- ✅ Folder CRUD operations
- ✅ Search functionality
- ✅ User data isolation
- ✅ Form validation
- ✅ Error handling
- ✅ Security measures

### Test Data
Test fixtures are available in `tests/fixtures/test_data.py` with:
- User factory for creating test users
- Folder factory for creating test folders
- Note factory for creating test notes
- Sample data for various test scenarios

## 📚 API Documentation

### Authentication Endpoints
- `GET /auth/login` - Login page
- `POST /auth/login` - User login
- `GET /auth/register` - Registration page
- `POST /auth/register` - User registration
- `GET /auth/logout` - User logout

### Notes Endpoints
- `GET /notes/` - List all notes
- `GET /notes/create` - Create note page
- `POST /notes/create` - Create new note
- `GET /notes/<id>` - View specific note
- `GET /notes/<id>/edit` - Edit note page
- `POST /notes/<id>/edit` - Update note
- `POST /notes/<id>/delete` - Delete note
- `GET /notes/search?q=<query>` - Search notes

### Folders Endpoints
- `GET /folders/` - List all folders
- `GET /folders/create` - Create folder page
- `POST /folders/create` - Create new folder
- `GET /folders/<id>` - View specific folder
- `GET /folders/<id>/edit` - Edit folder page
- `POST /folders/<id>/edit` - Update folder
- `POST /folders/<id>/delete` - Delete folder

### Main Endpoints
- `GET /` - Home page (dashboard for authenticated users)
- `GET /search?q=<query>` - Global search

## 🔒 Security Features

- **Password Hashing**: Uses Werkzeug's secure password hashing
- **CSRF Protection**: All forms protected against CSRF attacks
- **User Isolation**: Users can only access their own data
- **Session Management**: Secure session handling with Flask-Login
- **Input Validation**: All user inputs validated and sanitized

## 🚀 Deployment

### Production Configuration
1. Set `FLASK_ENV=production` in your environment
2. Use a production WSGI server (e.g., Gunicorn)
3. Configure a production database (PostgreSQL recommended)
4. Set up proper logging and monitoring
5. Use environment variables for sensitive configuration

### Example Production Setup
```bash
# Install production dependencies
pip install gunicorn psycopg2-binary

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for your changes
4. Ensure all tests pass (`python run_tests.py`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the test suite for usage examples
- Review the API documentation above

## 🔄 Version History

- **v1.0.0** - Initial release with core functionality
  - User authentication
  - Note and folder management
  - Search functionality
  - Comprehensive test suite


