import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "supersecretkey123-change-in-production"
    
    # Формат URI для PostgreSQL з UTF-8 кодуванням
    DATABASE_URL = os.environ.get("DATABASE_URL") or "postgresql://postgres:postgres@localhost/restaurant_db"
    
    # Додаємо параметри кодування до URI
    if '?' not in DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL + "?client_encoding=utf8"
    else:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL + "&client_encoding=utf8"
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'connect_args': {
            'client_encoding': 'utf8',
        }
    }
    
    # WTForms CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None
    
    # Session security
    SESSION_COOKIE_SECURE = False 
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  