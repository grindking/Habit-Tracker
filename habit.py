"""
Habit Tracking Module

This module contains the Habit class which represents a habit to be tracked.
It uses object-oriented programming principles to encapsulate habit data and behavior
"""

from datetime import datetime, date
from typing import Optional, List
from dateutil.relativedelta import relativedelta


class Habit:
    """
    Represents a habit to be tracked.
    
    A habit has a task specification, periodicity (daily or weekly),
    creation date, and a list of completion timestamps.
    
    Attributes:
        habit_id (Optional[int]): Unique identifier from database
        name (str): Name/task specification of the habit
        description (str): Detailed description of the habit
        periodicity (str): How often the habit should be completed ('daily' or 'weekly')
        created_at (datetime): When the habit was created
        completions (List[datetime]): List of completion timestamps
    """
    
    VALID_PERIODICITIES = ('daily', 'weekly')
    
    def __init__(
        self,
        name: str,
        periodicity: str,
        description: str = "",
        habit_id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        completions: Optional[List[datetime]] = None
    ):
        """
        Initialize a new Habit instance.
        
        Args:
            name: The name or task specification of the habit
            periodicity: How often the habit should be completed ('daily' or 'weekly')
            description: Detailed description of the habit (optional)
            habit_id: Database ID (optional, assigned when saved)
            created_at: Creation timestamp (optional, defaults to now)
            completions: List of completion timestamps (optional)
            
        Raises:
            ValueError: If periodicity is not 'daily' or 'weekly'
        """
        if periodicity.lower() not in self.VALID_PERIODICITIES:
            raise ValueError(f"Periodicity must be one of {self.VALID_PERIODICITIES}")
        
        self.habit_id = habit_id
        self.name = name
        self.description = description
        self.periodicity = periodicity.lower()
        self.created_at = created_at or datetime.now()
        self.completions = completions or []
    
    def complete(self, completion_time: Optional[datetime] = None) -> datetime:
        """
        Mark the habit as completed.
        
        Args:
            completion_time: When the habit was completed (defaults to now)
            
        Returns:
            The datetime when the habit was marked as completed
        """
        completion_time = completion_time or datetime.now()
        self.completions.append(completion_time)
        return completion_time
    
    def is_completed_in_period(self, period_start: datetime, period_end: datetime) -> bool:
        """
        Check if the habit was completed at least once during a given period.
        
        Args:
            period_start: Start of the period
            period_end: End of the period
            
        Returns:
            True if the habit was completed at least once in the period
        """
        for completion in self.completions:
            if period_start <= completion < period_end:
                return True
        return False
    
    def get_period_start(self, reference_date: datetime) -> datetime:
        """
        Get the start of the period for a given reference date.
        
        Args:
            reference_date: The date to find the period start for
            
        Returns:
            The start datetime of the period containing reference_date
        """
        if self.periodicity == 'daily':
            return datetime(reference_date.year, reference_date.month, reference_date.day)
        else:  # weekly
            days_since_monday = reference_date.weekday()
            monday = reference_date - relativedelta(days=days_since_monday)
            return datetime(monday.year, monday.month, monday.day)
    
    def get_period_end(self, period_start: datetime) -> datetime:
        """
        Get the end of a period given its start.
        
        Args:
            period_start: The start of the period
            
        Returns:
            The end datetime of the period
        """
        if self.periodicity == 'daily':
            return period_start + relativedelta(days=1)
        else:  # weekly
            return period_start + relativedelta(weeks=1)
    
    def get_current_streak(self, reference_date: Optional[datetime] = None) -> int:
        """
        Calculate the current streak of consecutive completed periods.
        
        A streak is the number of consecutive periods where the habit was completed
        without breaking (missing a period).
        
        Args:
            reference_date: The date to calculate streak from (defaults to now)
            
        Returns:
            The current streak count
        """
        if not self.completions:
            return 0
        
        reference_date = reference_date or datetime.now()
        sorted_completions = sorted(self.completions)
        
        streak = 0
        current_period_start = self.get_period_start(reference_date)
        current_period_end = self.get_period_end(current_period_start)
        
        if not self.is_completed_in_period(current_period_start, current_period_end):
            current_period_start = current_period_start - (
                relativedelta(days=1) if self.periodicity == 'daily' 
                else relativedelta(weeks=1)
            )
            current_period_end = self.get_period_end(current_period_start)
        
        while current_period_start >= self.created_at:
            if self.is_completed_in_period(current_period_start, current_period_end):
                streak += 1
                if self.periodicity == 'daily':
                    current_period_start = current_period_start - relativedelta(days=1)
                else:
                    current_period_start = current_period_start - relativedelta(weeks=1)
                current_period_end = self.get_period_end(current_period_start)
            else:
                break
        
        return streak
    
    def get_longest_streak(self) -> int:
        """
        Calculate the longest streak ever achieved for this habit.
        
        Returns:
            The longest streak count
        """
        if not self.completions:
            return 0
        
        sorted_completions = sorted(self.completions)
        
        periods_completed = set()
        for completion in sorted_completions:
            period_start = self.get_period_start(completion)
            periods_completed.add(period_start)
        
        if not periods_completed:
            return 0
        
        sorted_periods = sorted(periods_completed)
        
        longest_streak = 1
        current_streak = 1
        
        for i in range(1, len(sorted_periods)):
            prev_period = sorted_periods[i - 1]
            curr_period = sorted_periods[i]
            
            if self.periodicity == 'daily':
                expected_next = prev_period + relativedelta(days=1)
            else:
                expected_next = prev_period + relativedelta(weeks=1)
            
            if curr_period == expected_next:
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            else:
                current_streak = 1
        
        return longest_streak
    
    def is_broken(self, reference_date: Optional[datetime] = None) -> bool:
        """
        Check if the habit has been broken (missed a period).
        
        Args:
            reference_date: The date to check from (defaults to now)
            
        Returns:
            True if the habit has been broken in the previous period
        """
        reference_date = reference_date or datetime.now()
        
        current_period_start = self.get_period_start(reference_date)
        
        if self.periodicity == 'daily':
            prev_period_start = current_period_start - relativedelta(days=1)
        else:
            prev_period_start = current_period_start - relativedelta(weeks=1)
        
        if prev_period_start < self.created_at:
            return False
        
        prev_period_end = self.get_period_end(prev_period_start)
        
        return not self.is_completed_in_period(prev_period_start, prev_period_end)
    
    def __repr__(self) -> str:
        """Return string representation of the Habit."""
        return (
            f"Habit(id={self.habit_id}, name='{self.name}', "
            f"periodicity='{self.periodicity}', completions={len(self.completions)})"
        )
    
    def __str__(self) -> str:
        """Return human-readable string representation."""
        return f"{self.name} ({self.periodicity})"
    
    def to_dict(self) -> dict:
        """
        Convert the habit to a dictionary representation.
        
        Returns:
            Dictionary containing habit data
        """
        return {
            'habit_id': self.habit_id,
            'name': self.name,
            'description': self.description,
            'periodicity': self.periodicity,
            'created_at': self.created_at.isoformat(),
            'completions': [c.isoformat() for c in self.completions]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Habit':
        """
        Create a Habit instance from a dictionary.
        
        Args:
            data: Dictionary containing habit data
            
        Returns:
            A new Habit instance
        """
        completions = [
            datetime.fromisoformat(c) for c in data.get('completions', [])
        ]
        created_at = datetime.fromisoformat(data['created_at']) if data.get('created_at') else None
        
        return cls(
            habit_id=data.get('habit_id'),
            name=data['name'],
            description=data.get('description', ''),
            periodicity=data['periodicity'],
            created_at=created_at,
            completions=completions
        )
