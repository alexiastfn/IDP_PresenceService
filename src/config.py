import os
from dotenv import load_dotenv


load_dotenv()

class Configuration:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/database_name')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'notsosecret')
    JWT_ACCESS_TOKEN_EXPIRES = 604800  # 7 days
    PORT = int(os.getenv('PORT', 5001))