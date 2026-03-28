"""
Database Module for Habit Tracker

This module handles all database operations using SQLite for persistent storage.
It provides functions to create, read, update, and delete habits and their completions
"""

import sqlite3
from datetime import datetime
from typing import List, Optional
from contextlib import contextmanager

from habit import Habit


DEFAULT_DB_PATH = "habits.db"


@contextmanager
def get_db_connection(db_path: str = DEFAULT_DB_PATH):
    """
    Context manager for database connections.
    
    Args:
        db_path: Path to the SQLite database file
        
    Yields:
        SQLite connection object
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_database(db_path: str = DEFAULT_DB_PATH) -> None:
    """
    Initialize the database with required tables.
    
    Creates the habits and completions tables if they don't exist.
    
    Args:
        db_path: Path to the SQLite database file
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT DEFAULT '',
                periodicity TEXT NOT NULL CHECK(periodicity IN ('daily', 'weekly')),
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                completed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_completions_habit_id 
            ON completions(habit_id)
        ''')
        
        conn.commit()


def save_habit(habit: Habit, db_path: str = DEFAULT_DB_PATH) -> int:
    """
    Save a new habit to the database.
    
    Args:
        habit: The Habit object to save
        db_path: Path to the SQLite database file
        
    Returns:
        The ID of the newly created habit
        
    Raises:
        sqlite3.IntegrityError: If a habit with the same name already exists
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO habits (name, description, periodicity, created_at)
            VALUES (?, ?, ?, ?)
        ''', (habit.name, habit.description, habit.periodicity, habit.created_at))
        
        habit_id = cursor.lastrowid
        if habit_id is None:
            raise RuntimeError("Failed to get habit ID after insert")
        habit.habit_id = habit_id
        
        for completion in habit.completions:
            cursor.execute('''
                INSERT INTO completions (habit_id, completed_at)
                VALUES (?, ?)
            ''', (habit_id, completion))
        
        conn.commit()
        
        return habit_id


def get_habit(habit_id: int, db_path: str = DEFAULT_DB_PATH) -> Optional[Habit]:
    """
    Retrieve a habit by its ID.
    
    Args:
        habit_id: The ID of the habit to retrieve
        db_path: Path to the SQLite database file
        
    Returns:
        The Habit object if found, None otherwise
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, periodicity, created_at
            FROM habits WHERE id = ?
        ''', (habit_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        cursor.execute('''
            SELECT completed_at FROM completions 
            WHERE habit_id = ? ORDER BY completed_at
        ''', (habit_id,))
        
        completions = [
            datetime.fromisoformat(r['completed_at']) 
            for r in cursor.fetchall()
        ]
        
        return Habit(
            habit_id=row['id'],
            name=row['name'],
            description=row['description'],
            periodicity=row['periodicity'],
            created_at=datetime.fromisoformat(row['created_at']),
            completions=completions
        )


def get_habit_by_name(name: str, db_path: str = DEFAULT_DB_PATH) -> Optional[Habit]:
    """
    Retrieve a habit by its name.
    
    Args:
        name: The name of the habit to retrieve
        db_path: Path to the SQLite database file
        
    Returns:
        The Habit object if found, None otherwise
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, periodicity, created_at
            FROM habits WHERE name = ?
        ''', (name,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        cursor.execute('''
            SELECT completed_at FROM completions 
            WHERE habit_id = ? ORDER BY completed_at
        ''', (row['id'],))
        
        completions = [
            datetime.fromisoformat(r['completed_at']) 
            for r in cursor.fetchall()
        ]
        
        return Habit(
            habit_id=row['id'],
            name=row['name'],
            description=row['description'],
            periodicity=row['periodicity'],
            created_at=datetime.fromisoformat(row['created_at']),
            completions=completions
        )


def get_all_habits(db_path: str = DEFAULT_DB_PATH) -> List[Habit]:
    """
    Retrieve all habits from the database.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of all Habit objects
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, periodicity, created_at
            FROM habits ORDER BY created_at
        ''')
        
        habits = []
        for row in cursor.fetchall():
            cursor.execute('''
                SELECT completed_at FROM completions 
                WHERE habit_id = ? ORDER BY completed_at
            ''', (row['id'],))
            
            completions = [
                datetime.fromisoformat(r['completed_at']) 
                for r in cursor.fetchall()
            ]
            
            habit = Habit(
                habit_id=row['id'],
                name=row['name'],
                description=row['description'],
                periodicity=row['periodicity'],
                created_at=datetime.fromisoformat(row['created_at']),
                completions=completions
            )
            habits.append(habit)
        
        return habits


def delete_habit(habit_id: int, db_path: str = DEFAULT_DB_PATH) -> bool:
    """
    Delete a habit and all its completions.
    
    Args:
        habit_id: The ID of the habit to delete
        db_path: Path to the SQLite database file
        
    Returns:
        True if the habit was deleted, False if not found
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM completions WHERE habit_id = ?', (habit_id,))
        cursor.execute('DELETE FROM habits WHERE id = ?', (habit_id,))
        
        conn.commit()
        
        return cursor.rowcount > 0


def delete_habit_by_name(name: str, db_path: str = DEFAULT_DB_PATH) -> bool:
    """
    Delete a habit by its name.
    
    Args:
        name: The name of the habit to delete
        db_path: Path to the SQLite database file
        
    Returns:
        True if the habit was deleted, False if not found
    """
    habit = get_habit_by_name(name, db_path)
    if habit and habit.habit_id is not None:
        return delete_habit(habit.habit_id, db_path)
    return False


def add_completion(habit_id: int, completed_at: Optional[datetime] = None, 
                   db_path: str = DEFAULT_DB_PATH) -> bool:
    """
    Add a completion record for a habit.
    
    Args:
        habit_id: The ID of the habit
        completed_at: When the habit was completed (defaults to now)
        db_path: Path to the SQLite database file
        
    Returns:
        True if successful, False otherwise
    """
    completed_at = completed_at or datetime.now()
    
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM habits WHERE id = ?', (habit_id,))
        if not cursor.fetchone():
            return False
        
        cursor.execute('''
            INSERT INTO completions (habit_id, completed_at)
            VALUES (?, ?)
        ''', (habit_id, completed_at))
        
        conn.commit()
        
        return True


def clear_database(db_path: str = DEFAULT_DB_PATH) -> None:
    """
    Clear all data from the database.
    
    Args:
        db_path: Path to the SQLite database file
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM completions')
        cursor.execute('DELETE FROM habits')
        conn.commit()


def habit_exists(name: str, db_path: str = DEFAULT_DB_PATH) -> bool:
    """
    Check if a habit with the given name exists.
    
    Args:
        name: The name of the habit to check
        db_path: Path to the SQLite database file
        
    Returns:
        True if the habit exists, False otherwise
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM habits WHERE name = ?', (name,))
        return cursor.fetchone() is not None
