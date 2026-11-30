import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'office-supplies-secret-key-2024')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///office_supplies.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
