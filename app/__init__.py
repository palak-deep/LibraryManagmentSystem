from flask import Flask
import os

def create_app():
    basedir = os.path.abspath(os.path.dirname(__file__))
    app = Flask(__name__, 
                template_folder=os.path.join(basedir, 'templates'),
                static_folder=os.path.join(basedir, 'static'))
    app.secret_key = 'library_management_secret_key_2026'
    
    from .models import init_db
    init_db()
    
    from .routes import main_bp
    app.register_blueprint(main_bp)
    
    return app
