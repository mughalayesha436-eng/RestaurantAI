
import sqlite3
import json
from datetime import datetime

DATABASE_PATH = "restaurant_history.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    """Create conversation history table."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def save_message(conversation_id, role, content):
    """Save a message to conversation history."""

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO conversations (
                conversation_id,
                role,
                content,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            conversation_id,
            role,
            content,
            datetime.now().isoformat()
        ))


def get_conversation_history(conversation_id):
    """Retrieve messages from a conversation."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT role, content
            FROM conversations
            WHERE conversation_id = ?
            ORDER BY id ASC
        """, (conversation_id,))

        rows = cursor.fetchall()

    return [
        {"role": role, "content": content}
        for role, content in rows
    ]


def get_all_conversations():
    """Retrieve all conversation IDs and their latest activity."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT conversation_id, MAX(created_at)
            FROM conversations
            GROUP BY conversation_id
            ORDER BY MAX(created_at) DESC
        """)

        return cursor.fetchall()


def delete_conversation(conversation_id):
    """Delete a conversation and its messages."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM conversations
            WHERE conversation_id = ?
        """, (conversation_id,))


initialize_database()
