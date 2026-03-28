"""
Command Line Interface for Habit Tracker

This is the main file to execute.

This module provides a CLI using Click for interacting with the habit tracker.
Users can create, delete, complete, and analyze their habits.
"""

import click
from datetime import datetime
from tabulate import tabulate

from habit import Habit
import database as db
import analytics
import fixtures


@click.group()
@click.version_option(version='1.0.0', prog_name='Habit Tracker')
def cli():
    """
    Habit Tracker - A command-line application to track your daily and weekly habits.
    
    Use the commands below to manage and analyze your habits.
    """
    db.init_database()


@cli.command('create')
@click.argument('name')
@click.option('--description', '-d', default='', help='Description of the habit')
@click.option('--periodicity', '-p', type=click.Choice(['daily', 'weekly']), 
              default='daily', help='How often the habit should be completed')
def create_habit(name: str, description: str, periodicity: str):
    """
    Create a new habit to track.
    
    NAME is the name of the habit (e.g., "Exercise", "Read").
    """
    if db.habit_exists(name):
        click.echo(click.style(f"Error: Habit '{name}' already exists.", fg='red'))
        return
    
    habit = Habit(name=name, description=description, periodicity=periodicity)
    
    try:
        db.save_habit(habit)
        click.echo(click.style(
            f"Habit '{name}' ({periodicity}) created successfully!", 
            fg='green'
        ))
    except Exception as e:
        click.echo(click.style(f"Error creating habit: {e}", fg='red'))


@cli.command('delete')
@click.argument('name')
@click.option('--yes', '-y', is_flag=True, help='Skip confirmation prompt')
def delete_habit(name: str, yes: bool):
    """
    Delete a habit and all its completion records.
    
    NAME is the name of the habit to delete.
    """
    if not db.habit_exists(name):
        click.echo(click.style(f"Error: Habit '{name}' not found.", fg='red'))
        return
    
    if not yes:
        if not click.confirm(f"Are you sure you want to delete '{name}'?"):
            click.echo("Cancelled.")
            return
    
    if db.delete_habit_by_name(name):
        click.echo(click.style(f"Habit '{name}' deleted successfully.", fg='green'))
    else:
        click.echo(click.style(f"Error deleting habit '{name}'.", fg='red'))


@cli.command('complete')
@click.argument('name')
def complete_habit(name: str):
    """
    Mark a habit as completed for the current period.
    
    NAME is the name of the habit to complete.
    """
    habit = db.get_habit_by_name(name)
    
    if habit is None or habit.habit_id is None:
        click.echo(click.style(f"Error: Habit '{name}' not found.", fg='red'))
        return
    
    if db.add_completion(habit.habit_id):
        click.echo(click.style(
            f"Habit '{name}' completed! Keep up the great work!",
            fg='green'
        ))
        
        updated_habit = db.get_habit_by_name(name)
        if updated_habit:
            streak = updated_habit.get_current_streak()
            if streak > 0:
                click.echo(f"Current streak: {streak} {'day' if updated_habit.periodicity == 'daily' else 'week'}(s)")
    else:
        click.echo(click.style(f"Error completing habit '{name}'.", fg='red'))


@cli.command('list')
@click.option('--periodicity', '-p', type=click.Choice(['daily', 'weekly', 'all']),
              default='all', help='Filter habits by periodicity')
def list_habits(periodicity: str):
    """
    List all tracked habits.
    """
    if periodicity == 'all':
        habits = analytics.get_all_tracked_habits()
    else:
        habits = analytics.get_habits_by_periodicity(periodicity)
    
    if not habits:
        click.echo("No habits found. Create one with 'habit-tracker create <name>'")
        return
    
    table_data = []
    for habit in habits:
        table_data.append([
            habit.name,
            habit.periodicity.capitalize(),
            habit.get_current_streak(),
            habit.get_longest_streak(),
            len(habit.completions),
            habit.created_at.strftime('%Y-%m-%d')
        ])
    
    headers = ['Name', 'Periodicity', 'Current Streak', 'Longest Streak', 
               'Total Completions', 'Created']
    
    click.echo("\nYour Habits:")
    click.echo(tabulate(table_data, headers=headers, tablefmt='simple'))
    click.echo()


@cli.command('show')
@click.argument('name')
def show_habit(name: str):
    """
    Show details for a specific habit.
    
    NAME is the name of the habit to show
    """
    habit = db.get_habit_by_name(name)
    
    if habit is None:
        click.echo(click.style(f"Error: Habit '{name}' not found.", fg='red'))
        return
    
    click.echo(f"\n{'='*50}")
    click.echo(f"Habit: {habit.name}")
    click.echo(f"{'='*50}")
    click.echo(f"Description: {habit.description or 'No description'}")
    click.echo(f"Periodicity: {habit.periodicity.capitalize()}")
    click.echo(f"Created: {habit.created_at.strftime('%Y-%m-%d %H:%M')}")
    click.echo(f"Total Completions: {len(habit.completions)}")
    click.echo(f"Current Streak: {habit.get_current_streak()}")
    click.echo(f"Longest Streak: {habit.get_longest_streak()}")
    
    status = "Broken" if habit.is_broken() else "On Track"
    color = 'red' if habit.is_broken() else 'green'
    click.echo(f"Status: " + click.style(status, fg=color))
    
    if habit.completions:
        last_completion = max(habit.completions)
        click.echo(f"Last Completed: {last_completion.strftime('%Y-%m-%d %H:%M')}")
    
    click.echo()


@cli.command('analyze')
@click.option('--longest-streak', '-l', is_flag=True, 
              help='Show the habit with the longest streak')
@click.option('--struggling', '-s', is_flag=True,
              help='Show habits you struggled with in the last 30 days')
def analyze_habits(longest_streak: bool, struggling: bool):
    """
    Analyze your habits and view statistics.
    """
    if longest_streak:
        habit, streak = analytics.get_longest_streak_all_habits()
        if habit:
            click.echo(f"\nLongest Streak: {habit.name} with {streak} "
                      f"{'day' if habit.periodicity == 'daily' else 'week'}(s)!")
        else:
            click.echo("No habits found.")
        return
    
    if struggling:
        struggling_habits = analytics.get_habits_struggling(days=30)
        if struggling_habits:
            click.echo("\nHabits you struggled with (last 30 days):")
            table_data = [
                [h.name, h.periodicity.capitalize(), breaks]
                for h, breaks in struggling_habits
            ]
            headers = ['Habit', 'Periodicity', 'Times Broken']
            click.echo(tabulate(table_data, headers=headers, tablefmt='simple'))
        else:
            click.echo(click.style("Great job! No broken habits in the last 30 days!", 
                                   fg='green'))
        return
    
    summary = analytics.get_habits_summary()
    
    if not summary:
        click.echo("No habits to analyze. Create some habits first!")
        return
    
    click.echo("\nHabit Analysis Summary:")
    click.echo("="*60)
    
    table_data = []
    for s in summary:
        status = "Broken" if s['is_broken'] else "On Track"
        table_data.append([
            s['name'],
            s['periodicity'].capitalize(),
            s['current_streak'],
            s['longest_streak'],
            s['total_completions'],
            status
        ])
    
    headers = ['Habit', 'Period', 'Current', 'Longest', 'Total', 'Status']
    click.echo(tabulate(table_data, headers=headers, tablefmt='simple'))
    click.echo()


@cli.command('streak')
@click.argument('name')
def show_streak(name: str):
    """
    Show the streak information for a specific habit.
    
    NAME is the name of the habit.
    """
    current = analytics.get_current_streak_for_habit(name)
    longest = analytics.get_longest_streak_for_habit(name)
    
    habit = db.get_habit_by_name(name)
    
    if habit is None:
        click.echo(click.style(f"Error: Habit '{name}' not found.", fg='red'))
        return
    
    period_name = 'day' if habit.periodicity == 'daily' else 'week'
    
    click.echo(f"\nStreak Information for '{name}':")
    click.echo(f"  Current Streak: {current} {period_name}(s)")
    click.echo(f"  Longest Streak: {longest} {period_name}(s)")
    click.echo()


@cli.command('load-fixtures')
@click.option('--reset', '-r', is_flag=True, 
              help='Reset database and reload all fixture data')
def load_fixture_data(reset: bool):
    """
    Load predefined habits with sample data for testing.
    """
    if reset:
        if not click.confirm("This will delete ALL existing habits. Continue?"):
            click.echo("Cancelled.")
            return
        habits = fixtures.reset_fixtures()
        click.echo(click.style("Database reset and fixtures loaded!", fg='green'))
    else:
        habits = fixtures.load_fixtures()
        if habits:
            click.echo(click.style(
                f"Loaded {len(habits)} predefined habit(s).", 
                fg='green'
            ))
        else:
            click.echo("Fixtures already loaded or no new habits to add.")
    
    habits = analytics.get_all_tracked_habits()
    if habits:
        table_data = []
        for habit in habits:
            table_data.append([
                habit.name,
                habit.periodicity.capitalize(),
                habit.get_current_streak(),
                habit.get_longest_streak(),
                len(habit.completions),
                habit.created_at.strftime('%Y-%m-%d')
            ])
        
        headers = ['Name', 'Periodicity', 'Current Streak', 'Longest Streak', 
                   'Total Completions', 'Created']
        
        click.echo("\nYour Habits:")
        click.echo(tabulate(table_data, headers=headers, tablefmt='simple'))
        click.echo()


def main():
    """Main entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()
