"""
Fixtures Module for Habit Tracker

This module provides predefined habits and 4 weeks of test fixture data
for testing and demonstration purposes
"""

from datetime import datetime, timedelta
from typing import List
from dateutil.relativedelta import relativedelta

from habit import Habit
import database as db


def get_predefined_habits() -> List[Habit]:
    """
    Create 5 predefined habits with 4 weeks of sample tracking data.
    
    The predefined habits include:
    1. Brush Teeth (daily) - Good completion rate
    2. Exercise (daily) - Moderate completion with some breaks
    3. Read for 30 minutes (daily) - Variable completion
    4. Weekly Review (weekly) - Consistent weekly habit
    5. Clean Room (weekly) - Weekly habit with some misses
    
    Returns:
        List of Habit objects with pre-populated completion data
    """
    base_date = datetime.now() - relativedelta(weeks=4)
    habits = []
    
    brush_teeth = Habit(
        name="Brush Teeth",
        description="Brush teeth twice a day for good oral hygiene",
        periodicity="daily",
        created_at=base_date
    )
    for i in range(28):
        completion_date = base_date + timedelta(days=i, hours=8, minutes=30)
        brush_teeth.complete(completion_date)
    habits.append(brush_teeth)
    
    exercise = Habit(
        name="Exercise",
        description="Do at least 30 minutes of physical activity",
        periodicity="daily",
        created_at=base_date
    )
    exercise_days = [0, 1, 2, 4, 5, 7, 8, 9, 11, 12, 14, 15, 16, 18, 19, 
                    21, 22, 23, 25, 26, 27]
    for day in exercise_days:
        completion_date = base_date + timedelta(days=day, hours=18, minutes=0)
        exercise.complete(completion_date)
    habits.append(exercise)
    
    reading = Habit(
        name="Read for 30 minutes",
        description="Read a book or educational material for at least 30 minutes",
        periodicity="daily",
        created_at=base_date
    )
    reading_days = [0, 1, 3, 4, 5, 6, 8, 9, 10, 12, 13, 14, 15, 17, 18, 
                   20, 21, 22, 24, 25, 26, 27]
    for day in reading_days:
        completion_date = base_date + timedelta(days=day, hours=21, minutes=0)
        reading.complete(completion_date)
    habits.append(reading)
    
    weekly_review = Habit(
        name="Weekly Review",
        description="Review goals and plan for the upcoming week",
        periodicity="weekly",
        created_at=base_date
    )
    for week in range(4):
        completion_date = base_date + timedelta(weeks=week, days=6, hours=10, minutes=0)
        weekly_review.complete(completion_date)
    habits.append(weekly_review)
    
    clean_room = Habit(
        name="Clean Room",
        description="Deep clean and organize the room",
        periodicity="weekly",
        created_at=base_date
    )
    for week in [0, 1, 3]:
        completion_date = base_date + timedelta(weeks=week, days=5, hours=14, minutes=0)
        clean_room.complete(completion_date)
    habits.append(clean_room)
    
    return habits


def load_fixtures(db_path: str = db.DEFAULT_DB_PATH) -> List[Habit]:
    """
    Load predefined habits with sample data into the database.
    
    This function first checks if the habits already exist to avoid duplicates.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of saved Habit objects
    """
    db.init_database(db_path)
    
    habits = get_predefined_habits()
    saved_habits = []
    
    for habit in habits:
        if not db.habit_exists(habit.name, db_path):
            db.save_habit(habit, db_path)
            saved_habits.append(habit)
    
    return saved_habits


def reset_fixtures(db_path: str = db.DEFAULT_DB_PATH) -> List[Habit]:
    """
    Reset the database and load fresh fixture data.
    
    Warning: This will delete all existing habits!
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of saved Habit objects
    """
    db.clear_database(db_path)
    return load_fixtures(db_path)


def get_test_fixture_habits() -> List[Habit]:
    """
    Get fixture habits for use in unit tests.
    
    This returns new Habit instances not connected to any database,
    suitable for isolated unit testing.
    
    Returns:
        List of Habit objects with sample data
    """
    return get_predefined_habits()
