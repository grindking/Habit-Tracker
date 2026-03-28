"""
Unit Test Suite for Habit Tracker

This module provides comprehensive tests for the habit tracking application.
It uses pytest for testing and includes tests for:
- Habit class functionality
- Database operations
- Analytics module
- Streak calculations
"""

import pytest
import os
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

from habit import Habit
import database as db
import analytics
import fixtures


TEST_DB_PATH = "test_habits.db"


@pytest.fixture
def clean_db():
    """Fixture to provide a clean test database."""
    db.init_database(TEST_DB_PATH)
    db.clear_database(TEST_DB_PATH)
    yield TEST_DB_PATH
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture
def sample_habit():
    """Fixture to provide a sample daily habit."""
    base_date = datetime.now() - relativedelta(days=14)
    habit = Habit(
        name="Test Habit",
        description="A test habit",
        periodicity="daily",
        created_at=base_date
    )
    for i in range(14):
        habit.complete(base_date + timedelta(days=i, hours=10))
    return habit


@pytest.fixture
def loaded_db(clean_db):
    """Fixture to provide a database with fixture data loaded."""
    fixtures.load_fixtures(clean_db)
    return clean_db


class TestHabitClass:
    """Tests for the Habit class"""
    
    def test_habit_creation(self):
        """Test creating a new habit."""
        habit = Habit(name="Exercise", periodicity="daily")
        assert habit.name == "Exercise"
        assert habit.periodicity == "daily"
        assert habit.completions == []
        assert habit.created_at is not None
    
    def test_habit_creation_with_description(self):
        """Test creating a habit with description."""
        habit = Habit(
            name="Read",
            description="Read for 30 minutes",
            periodicity="daily"
        )
        assert habit.description == "Read for 30 minutes"
    
    def test_invalid_periodicity(self):
        """Test that invalid periodicity raises ValueError."""
        with pytest.raises(ValueError):
            Habit(name="Test", periodicity="monthly")
    
    def test_habit_complete(self):
        """Test completing a habit."""
        habit = Habit(name="Test", periodicity="daily")
        completion_time = habit.complete()
        assert len(habit.completions) == 1
        assert habit.completions[0] == completion_time
    
    def test_habit_complete_with_custom_time(self):
        """Test completing a habit with a custom time."""
        habit = Habit(name="Test", periodicity="daily")
        custom_time = datetime(2024, 1, 15, 10, 30)
        habit.complete(custom_time)
        assert habit.completions[0] == custom_time
    
    def test_is_completed_in_period(self):
        """Test checking completion in a period."""
        habit = Habit(name="Test", periodicity="daily")
        completion_time = datetime(2024, 1, 15, 10, 0)
        habit.complete(completion_time)
        
        period_start = datetime(2024, 1, 15)
        period_end = datetime(2024, 1, 16)
        
        assert habit.is_completed_in_period(period_start, period_end)
        assert not habit.is_completed_in_period(
            datetime(2024, 1, 14), 
            datetime(2024, 1, 15)
        )
    
    def test_habit_to_dict(self):
        """Test converting habit to dictionary."""
        habit = Habit(name="Test", periodicity="daily", description="Test desc")
        habit_dict = habit.to_dict()
        
        assert habit_dict['name'] == "Test"
        assert habit_dict['periodicity'] == "daily"
        assert habit_dict['description'] == "Test desc"
    
    def test_habit_from_dict(self):
        """Test creating habit from dictionary."""
        data = {
            'name': "Test",
            'periodicity': "weekly",
            'description': "Test desc",
            'created_at': "2024-01-01T10:00:00",
            'completions': ["2024-01-07T10:00:00"]
        }
        habit = Habit.from_dict(data)
        
        assert habit.name == "Test"
        assert habit.periodicity == "weekly"
        assert len(habit.completions) == 1


class TestStreakCalculations:
    """Tests for streak calculation functionality."""
    
    def test_daily_streak_consecutive(self):
        """Test streak with consecutive daily completions."""
        base_date = datetime.now() - relativedelta(days=7)
        habit = Habit(name="Test", periodicity="daily", created_at=base_date)
        
        for i in range(7):
            habit.complete(base_date + timedelta(days=i, hours=10))
        
        habit.complete(datetime.now())
        
        assert habit.get_current_streak() >= 7
    
    def test_weekly_streak_consecutive(self):
        """Test streak with consecutive weekly completions."""
        base_date = datetime.now() - relativedelta(weeks=4)
        habit = Habit(name="Test", periodicity="weekly", created_at=base_date)
        
        for i in range(4):
            habit.complete(base_date + timedelta(weeks=i, days=2))
        
        assert habit.get_longest_streak() == 4
    
    def test_broken_streak(self):
        """Test that missing a period breaks the streak."""
        base_date = datetime.now() - relativedelta(days=10)
        habit = Habit(name="Test", periodicity="daily", created_at=base_date)
        
        habit.complete(base_date + timedelta(days=0, hours=10))
        habit.complete(base_date + timedelta(days=1, hours=10))
        habit.complete(base_date + timedelta(days=4, hours=10))
        habit.complete(base_date + timedelta(days=5, hours=10))
        
        assert habit.get_longest_streak() == 2
    
    def test_empty_habit_streak(self):
        """Test streak for habit with no completions."""
        habit = Habit(name="Test", periodicity="daily")
        assert habit.get_current_streak() == 0
        assert habit.get_longest_streak() == 0


class TestDatabaseOperations:
    """Tests for database operations."""
    
    def test_save_and_retrieve_habit(self, clean_db):
        """Test saving and retrieving a habit."""
        habit = Habit(name="Test Habit", periodicity="daily")
        habit_id = db.save_habit(habit, clean_db)
        
        retrieved = db.get_habit(habit_id, clean_db)
        
        assert retrieved is not None
        assert retrieved.name == "Test Habit"
        assert retrieved.periodicity == "daily"
    
    def test_get_habit_by_name(self, clean_db):
        """Test retrieving habit by name."""
        habit = Habit(name="Unique Name", periodicity="weekly")
        db.save_habit(habit, clean_db)
        
        retrieved = db.get_habit_by_name("Unique Name", clean_db)
        
        assert retrieved is not None
        assert retrieved.name == "Unique Name"
    
    def test_get_all_habits(self, clean_db):
        """Test retrieving all habits."""
        db.save_habit(Habit(name="Habit 1", periodicity="daily"), clean_db)
        db.save_habit(Habit(name="Habit 2", periodicity="weekly"), clean_db)
        
        habits = db.get_all_habits(clean_db)
        
        assert len(habits) == 2
    
    def test_delete_habit(self, clean_db):
        """Test deleting a habit."""
        habit = Habit(name="To Delete", periodicity="daily")
        habit_id = db.save_habit(habit, clean_db)
        
        assert db.delete_habit(habit_id, clean_db)
        assert db.get_habit(habit_id, clean_db) is None
    
    def test_add_completion(self, clean_db):
        """Test adding a completion to a habit."""
        habit = Habit(name="Test", periodicity="daily")
        habit_id = db.save_habit(habit, clean_db)
        
        assert db.add_completion(habit_id, db_path=clean_db)
        
        retrieved = db.get_habit(habit_id, clean_db)
        assert retrieved is not None
        assert len(retrieved.completions) == 1
    
    def test_habit_exists(self, clean_db):
        """Test checking if habit exists."""
        habit = Habit(name="Exists", periodicity="daily")
        db.save_habit(habit, clean_db)
        
        assert db.habit_exists("Exists", clean_db)
        assert not db.habit_exists("Does Not Exist", clean_db)
    
    def test_duplicate_habit_name(self, clean_db):
        """Test that duplicate habit names raise an error."""
        db.save_habit(Habit(name="Duplicate", periodicity="daily"), clean_db)
        
        with pytest.raises(Exception):
            db.save_habit(Habit(name="Duplicate", periodicity="weekly"), clean_db)


class TestAnalyticsModule:
    """Tests for the analytics module."""
    
    def test_get_all_tracked_habits(self, loaded_db):
        """Test getting all tracked habits."""
        habits = analytics.get_all_tracked_habits(loaded_db)
        assert len(habits) == 5
    
    def test_get_habits_by_periodicity_daily(self, loaded_db):
        """Test filtering habits by daily periodicity."""
        daily_habits = analytics.get_habits_by_periodicity('daily', loaded_db)
        assert all(h.periodicity == 'daily' for h in daily_habits)
        assert len(daily_habits) == 3
    
    def test_get_habits_by_periodicity_weekly(self, loaded_db):
        """Test filtering habits by weekly periodicity."""
        weekly_habits = analytics.get_habits_by_periodicity('weekly', loaded_db)
        assert all(h.periodicity == 'weekly' for h in weekly_habits)
        assert len(weekly_habits) == 2
    
    def test_get_longest_streak_all_habits(self, loaded_db):
        """Test getting the longest streak across all habits."""
        habit, streak = analytics.get_longest_streak_all_habits(loaded_db)
        
        assert habit is not None
        assert streak > 0
        assert habit.name == "Brush Teeth"
        assert streak == 28
    
    def test_get_longest_streak_for_habit(self, loaded_db):
        """Test getting longest streak for a specific habit."""
        streak = analytics.get_longest_streak_for_habit("Brush Teeth", loaded_db)
        assert streak == 28
    
    def test_get_longest_streak_nonexistent_habit(self, loaded_db):
        """Test getting streak for nonexistent habit returns 0."""
        streak = analytics.get_longest_streak_for_habit("Nonexistent", loaded_db)
        assert streak == 0
    
    def test_get_current_streak_for_habit(self, loaded_db):
        """Test getting current streak for a habit."""
        streak = analytics.get_current_streak_for_habit("Weekly Review", loaded_db)
        assert streak >= 0
    
    def test_get_daily_habits(self, loaded_db):
        """Test getting daily habits convenience function."""
        daily = analytics.get_daily_habits(loaded_db)
        assert len(daily) == 3
        assert all(h.periodicity == 'daily' for h in daily)
    
    def test_get_weekly_habits(self, loaded_db):
        """Test getting weekly habits convenience function."""
        weekly = analytics.get_weekly_habits(loaded_db)
        assert len(weekly) == 2
        assert all(h.periodicity == 'weekly' for h in weekly)
    
    def test_get_habits_summary(self, loaded_db):
        """Test getting habits summary."""
        summary = analytics.get_habits_summary(loaded_db)
        
        assert len(summary) == 5
        assert all('name' in s for s in summary)
        assert all('current_streak' in s for s in summary)
        assert all('longest_streak' in s for s in summary)


class TestFixtures:
    """Tests for the fixtures module."""
    
    def test_predefined_habits_count(self):
        """Test that there are 5 predefined habits."""
        habits = fixtures.get_predefined_habits()
        assert len(habits) == 5
    
    def test_predefined_habits_periodicities(self):
        """Test that predefined habits include both daily and weekly."""
        habits = fixtures.get_predefined_habits()
        periodicities = {h.periodicity for h in habits}
        
        assert 'daily' in periodicities
        assert 'weekly' in periodicities
    
    def test_predefined_habits_have_completions(self):
        """Test that predefined habits have completion data."""
        habits = fixtures.get_predefined_habits()
        
        for habit in habits:
            assert len(habit.completions) > 0, f"{habit.name} has no completions"
    
    def test_predefined_habits_4_weeks_data(self):
        """Test that habits have approximately 4 weeks of data."""
        habits = fixtures.get_predefined_habits()
        
        for habit in habits:
            if habit.completions:
                first = min(habit.completions)
                last = max(habit.completions)
                duration = last - first
                assert duration.days <= 28, f"{habit.name} exceeds 4 weeks"
    
    def test_load_fixtures(self, clean_db):
        """Test loading fixtures into database."""
        habits = fixtures.load_fixtures(clean_db)
        
        assert len(habits) == 5
        assert len(db.get_all_habits(clean_db)) == 5
    
    def test_load_fixtures_no_duplicates(self, clean_db):
        """Test that loading fixtures twice doesn't create duplicates."""
        fixtures.load_fixtures(clean_db)
        fixtures.load_fixtures(clean_db)
        
        assert len(db.get_all_habits(clean_db)) == 5


class TestIntegration:
    """Integration tests for the habit tracker."""
    
    def test_full_workflow(self, clean_db):
        """Test a complete workflow of creating, completing, and analyzing habits."""
        habit = Habit(
            name="Integration Test",
            description="Testing full workflow",
            periodicity="daily"
        )
        
        habit_id = db.save_habit(habit, clean_db)
        assert habit_id is not None
        
        for i in range(5):
            db.add_completion(
                habit_id,
                datetime.now() - timedelta(days=4-i),
                clean_db
            )
        
        retrieved = db.get_habit(habit_id, clean_db)
        assert retrieved is not None
        assert len(retrieved.completions) == 5
        
        all_habits = analytics.get_all_tracked_habits(clean_db)
        assert len(all_habits) == 1
        
        daily_habits = analytics.get_habits_by_periodicity('daily', clean_db)
        assert len(daily_habits) == 1
        
        longest_habit, streak = analytics.get_longest_streak_all_habits(clean_db)
        assert longest_habit is not None
        assert longest_habit.name == "Integration Test"
        assert streak == 5
        
        assert db.delete_habit(habit_id, clean_db)
        assert db.get_habit(habit_id, clean_db) is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
