"""
Database operations for user management (MongoDB version)
"""
from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from bson.objectid import ObjectId

client = MongoClient("mongodb://localhost:27017/")
db = client["floodApp"]
users_collection = db["users"]

def init_db(app):
    """Initialize MongoDB connection and create indexes"""
    try:
        users_collection.create_index("username", unique=True)
        print("MongoDB connected successfully")
        return True
    except Exception as e:
        print(f"MongoDB initialization error: {e}")
        return False

def get_user_by_username(app, username):
    """Get user by username"""
    try:
        user = users_collection.find_one({"username": username})
        if user:
            user['id'] = str(user['_id'])
        return user
    except Exception as e:
        print(f"MongoDB Error (get_user_by_username): {e}")
        return None

def get_user_by_id(app, user_id):
    """Get user by ID"""
    try:
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        user = users_collection.find_one({"_id": user_id})
        if user:
            user['id'] = str(user['_id'])
        return user
    except Exception as e:
        print(f"MongoDB Error (get_user_by_id): {e}")
        return None

def create_user(app, username, password, email=None, city=None):
    """Create a new user"""
    try:
        existing = users_collection.find_one({"username": username})
        if existing:
            return False, "Username already exists"

        password_hash = generate_password_hash(password)

        user_data = {
            "username": username,
            "password_hash": password_hash,
            "email": email,
            "city": city
        }

        result = users_collection.insert_one(user_data)
        return True, str(result.inserted_id)
    except Exception as e:
        return False, f"MongoDB Error: {str(e)}"

def get_user_email(app, user_id):
    """Get user email by user ID"""
    try:
        user = get_user_by_id(app, user_id)
        return user.get('email') if user else None
    except Exception as e:
        print(f"MongoDB Error (get_user_email): {e}")
        return None