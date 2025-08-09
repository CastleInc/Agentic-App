"""
CRUD operations for MongoDB collections
"""

from datetime import datetime
from typing import Dict, List, Optional
from bson import ObjectId
from db.mongo import conversations, messages, knowledge_base


def save_conversation(user_id: str, title: str = "New Conversation") -> str:
    """Save a new conversation and return its ID"""
    conversation = {
        "user_id": user_id,
        "title": title,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    result = conversations.insert_one(conversation)
    return str(result.inserted_id)


def save_message(conversation_id: str, role: str, content: str, metadata: Optional[Dict] = None) -> str:
    """Save a message to a conversation"""
    message = {
        "conversation_id": conversation_id,
        "role": role,  # "user" or "assistant"
        "content": content,
        "metadata": metadata or {},
        "timestamp": datetime.utcnow()
    }
    result = messages.insert_one(message)

    # Update conversation's updated_at timestamp
    conversations.update_one(
        {"_id": ObjectId(conversation_id)},
        {"$set": {"updated_at": datetime.utcnow()}}
    )

    return str(result.inserted_id)


def get_conversation_history(conversation_id: str, limit: int = 50) -> List[Dict]:
    """Get message history for a conversation"""
    try:
        message_history = list(
            messages.find({"conversation_id": conversation_id})
            .sort("timestamp", 1)
            .limit(limit)
        )

        # Convert ObjectId to string for JSON serialization
        for msg in message_history:
            msg["_id"] = str(msg["_id"])

        return message_history
    except Exception as e:
        print(f"Error getting conversation history: {e}")
        return []


def get_user_conversations(user_id: str, limit: int = 20) -> List[Dict]:
    """Get all conversations for a user"""
    try:
        user_conversations = list(
            conversations.find({"user_id": user_id})
            .sort("updated_at", -1)
            .limit(limit)
        )

        # Convert ObjectId to string for JSON serialization
        for conv in user_conversations:
            conv["_id"] = str(conv["_id"])

        return user_conversations
    except Exception as e:
        print(f"Error getting user conversations: {e}")
        return []


def search_knowledge_base(query: str, limit: int = 10) -> List[Dict]:
    """Search knowledge base using text search"""
    try:
        # Simple text search - can be enhanced with vector search later
        results = list(
            knowledge_base.find(
                {"$text": {"$search": query}}
            ).limit(limit)
        )

        # Convert ObjectId to string for JSON serialization
        for result in results:
            result["_id"] = str(result["_id"])

        return results
    except Exception as e:
        print(f"Error searching knowledge base: {e}")
        return []