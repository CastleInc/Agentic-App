"""
MongoDB connection and collections setup for GenAI Knowledge Base
"""

import os
from pymongo import MongoClient

# MongoDB configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE_NAME = "genai_kb"

# Initialize MongoDB client and database
client = MongoClient(MONGO_URI)
db = client[DATABASE_NAME]

# Collections
conversations = db["conversations"]
messages = db["messages"]
knowledge_base = db["knowledge_base"]

def test_connection():
    """Test MongoDB connection"""
    try:
        client.admin.command('ping')
        print("✅ MongoDB connection successful")
        return True
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()