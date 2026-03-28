"""
Analytics Module for Habit Tracker

This module provides analytics functionality using the functional programming paradigm.
It uses higher-order functions like map, filter, and reduce to analyze habit data.
"""

from typing import List, Optional, Tuple, Callable
from functools import reduce
from datetime import datetime

from habit import Habit
import database as db


def get_all_tracked_habits(db_path: str = db.DEFAULT_DB_PATH) -> List[Habit]:
    """
    Return a list of all currently tracked habits.
    
    This is a pure function that retrieves all habits from the database.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of all Habit objects
    """
    return db.get_all_habits(db_path)


def get_habits_by_periodicity(
    periodicity: str, 
    db_path: str = db.DEFAULT_DB_PATH
) -> List[Habit]:
    """
    Return a list of all habits with the same periodicity
    
    Uses functional programming with filter to select habits.
    
    Args:
        periodicity: The periodicity to filter by ('daily' or 'weekly')
        db_path: Path to the SQLite database file
        
    Returns:
        List of Habit objects with the specified periodicity
    """
    all_habits = get_all_tracked_habits(db_path)
    
    filter_by_periodicity: Callable[[Habit], bool] = (
        lambda habit: habit.periodicity == periodicity.lower()
    )
    
    return list(filter(filter_by_periodicity, all_habits))


def get_longest_streak_all_habits(
    db_path: str = db.DEFAULT_DB_PATH
) -> Tuple[Optional[Habit], int]:
    """
    Return the longest run streak of all defined habits.
    
    Uses functional programming with map and reduce to find the maximum streak.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        Tuple of (Habit with longest streak, streak count) or (None, 0) if no habits
    """
    all_habits = get_all_tracked_habits(db_path)
    
    if not all_habits:
        return (None, 0)
    
    habits_with_streaks: List[Tuple[Habit, int]] = list(
        map(lambda h: (h, h.get_longest_streak()), all_habits)
    )
    
    def max_streak_reducer(
        acc: Tuple[Habit, int], 
        current: Tuple[Habit, int]
    ) -> Tuple[Habit, int]:
        return current if current[1] > acc[1] else acc
    
    return reduce(max_streak_reducer, habits_with_streaks)


def get_longest_streak_for_habit(
    habit_name: str, 
    db_path: str = db.DEFAULT_DB_PATH
) -> int:
    """
    Return the longest run streak for a given habit.
    
    Args:
        habit_name: The name of the habit to check
        db_path: Path to the SQLite database file
        
    Returns:
        The longest streak count for the habit, or 0 if not found
    """
    habit = db.get_habit_by_name(habit_name, db_path)
    
    if habit is None:
        return 0
    
    return habit.get_longest_streak()


def get_current_streak_for_habit(
    habit_name: str, 
    db_path: str = db.DEFAULT_DB_PATH
) -> int:
    """
    Return the current streak for a given habit.
    
    Args:
        habit_name: The name of the habit to check
        db_path: Path to the SQLite database file
        
    Returns:
        The current streak count for the habit, or 0 if not found
    """
    habit = db.get_habit_by_name(habit_name, db_path)
    
    if habit is None:
        return 0
    
    return habit.get_current_streak()


def get_habits_struggling(
    days: int = 30, 
    db_path: str = db.DEFAULT_DB_PATH
) -> List[Tuple[Habit, int]]:
    """
    Return habits that the user struggled with (broke most often).
    
    Uses functional programming to analyze habit break patterns.
    
    Args:
        days: Number of days to look back (default 30)
        db_path: Path to the SQLite database file
        
    Returns:
        List of tuples (Habit, break_count) sorted by break count descending
    """
    all_habits = get_all_tracked_habits(db_path)
    
    def count_breaks(habit: Habit) -> Tuple[Habit, int]:
        from dateutil.relativedelta import relativedelta
        
        end_date = datetime.now()
        start_date = end_date - relativedelta(days=days)
        
        breaks = 0
        current_period = habit.get_period_start(start_date)
        
        while current_period < end_date:
            period_end = habit.get_period_end(current_period)
            
            if current_period >= habit.created_at:
                if not habit.is_completed_in_period(current_period, period_end):
                    breaks += 1
            
            if habit.periodicity == 'daily':
                current_period = current_period + relativedelta(days=1)
            else:
                current_period = current_period + relativedelta(weeks=1)
        
        return (habit, breaks)
    
    habits_with_breaks = list(map(count_breaks, all_habits))
    
    sorted_habits = sorted(
        habits_with_breaks, 
        key=lambda x: x[1], 
        reverse=True
    )
    
    return list(filter(lambda x: x[1] > 0, sorted_habits))


def get_habit_completion_rate(
    habit_name: str, 
    db_path: str = db.DEFAULT_DB_PATH
) -> float:
    """
    Calculate the completion rate for a habit as a percentage.
    
    Args:
        habit_name: The name of the habit to check
        db_path: Path to the SQLite database file
        
    Returns:
        Completion rate as a percentage (0-100), or 0 if not found
    """
    habit = db.get_habit_by_name(habit_name, db_path)
    
    if habit is None:
        return 0.0
    
    from dateutil.relativedelta import relativedelta
    
    start_date = habit.get_period_start(habit.created_at)
    end_date = datetime.now()
    
    total_periods = 0
    completed_periods = 0
    current_period = start_date
    
    while current_period < end_date:
        period_end = habit.get_period_end(current_period)
        total_periods += 1
        
        if habit.is_completed_in_period(current_period, period_end):
            completed_periods += 1
        
        if habit.periodicity == 'daily':
            current_period = current_period + relativedelta(days=1)
        else:
            current_period = current_period + relativedelta(weeks=1)
    
    if total_periods == 0:
        return 0.0
    
    return (completed_periods / total_periods) * 100


def get_habits_summary(db_path: str = db.DEFAULT_DB_PATH) -> List[dict]:
    """
    Get a summary of all habits with their statistics.
    
    Uses functional programming to transform habit data.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of dictionaries containing habit summaries
    """
    all_habits = get_all_tracked_habits(db_path)
    
    def habit_to_summary(habit: Habit) -> dict:
        return {
            'name': habit.name,
            'periodicity': habit.periodicity,
            'current_streak': habit.get_current_streak(),
            'longest_streak': habit.get_longest_streak(),
            'total_completions': len(habit.completions),
            'created_at': habit.created_at.strftime('%Y-%m-%d'),
            'is_broken': habit.is_broken()
        }
    
    return list(map(habit_to_summary, all_habits))


def get_daily_habits(db_path: str = db.DEFAULT_DB_PATH) -> List[Habit]:
    """
    Return all daily habits.
    
    Convenience function using get_habits_by_periodicity.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of daily Habit objects
    """
    return get_habits_by_periodicity('daily', db_path)


def get_weekly_habits(db_path: str = db.DEFAULT_DB_PATH) -> List[Habit]:
    """
    Return all weekly habits.
    
    Convenience function using get_habits_by_periodicity.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of weekly Habit objects
    """
    return get_habits_by_periodicity('weekly', db_path)
