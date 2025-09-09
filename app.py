from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
import os
import markdown
from dotenv import load_dotenv
from app.database import db

# Load environment variables
load_dotenv()

# Initialize extensions
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    """Application factory pattern"""
    app = Flask(__name__, template_folder='app/templates')
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///noteit.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = True
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Configure markdown
    @app.template_filter('markdown')
    def markdown_filter(text):
        if not text:
            return ''
        return markdown.markdown(text, extensions=['codehilite', 'fenced_code'])
    
    # Import models
    from app.models import User, Note, Folder
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.notes import bp as notes_bp
    app.register_blueprint(notes_bp, url_prefix='/notes')
    
    from app.folders import bp as folders_bp
    app.register_blueprint(folders_bp, url_prefix='/folders')
    
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
