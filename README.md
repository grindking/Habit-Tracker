# Habit Tracker

A command-line habit tracking application built with Python. Track your daily and weekly habits, maintain streaks, and analyze your progress.

## Requirements

- Python 3.7 or later
- pip (Python package installer)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd habit-tracker
   ```

2. **Install dependencies:**
   ```bash
   pip install click tabulate python-dateutil pytest
   ```

   Or using the requirements file:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation:**
   ```bash
   python cli.py --help
   ```

## Quick Start

### Load Sample Data

To get started quickly with predefined habits and sample data:

```bash
python cli.py load-fixtures
```

This creates 5 habits with 4 weeks of tracking data:
- **Brush Teeth** (daily) - Perfect completion record
- **Exercise** (daily) - Moderate completion with some breaks
- **Read for 30 minutes** (daily) - Variable completion rate
- **Weekly Review** (weekly) - Consistent weekly habit
- **Clean Room** (weekly) - Weekly habit with some missed weeks

### Create a new Habit

```bash
# Create a daily habit
python cli.py create "Meditate" --periodicity daily --description "10 minutes morning meditation"

# Create a weekly habit
python cli.py create "Grocery Shopping" -p weekly -d "Buy groceries for the week"
```

### Complete a Habit

When you complete a habit, mark it as done:

```bash
python cli.py complete "Meditate"
```

### List All Habits

```bash
# List all habits
python cli.py list

# List only daily habits
python cli.py list --periodicity daily

# List only weekly habits
python cli.py list -p weekly
```

### View Habit Details

```bash
python cli.py show "Exercise"
```

### View Streak Information

```bash
python cli.py streak "Brush Teeth"
```

### Analyze Habits

```bash
# View overall analysis
python cli.py analyze

# Find the habit with the longest streak
python cli.py analyze --longest-streak

# Find habits you struggled with
python cli.py analyze --struggling
```

### Delete a Habit

```bash
python cli.py delete "Old Habit"

# Skip confirmation prompt
python cli.py delete "Old Habit" --yes
```

## CLI Commands Reference

| Command | Description |
|---------|-------------|
| `create <name>` | Create a new habit |
| `delete <name>` | Delete a habit |
| `complete <name>` | Mark a habit as completed |
| `list` | List all habits |
| `show <name>` | Show details for a habit |
| `streak <name>` | Show streak info for a habit |
| `analyze` | Analyze all habits |
| `load-fixtures` | Load sample data |

### Options

- `create`: `-d/--description`, `-p/--periodicity [daily|weekly]`
- `delete`: `-y/--yes` (skip confirmation)
- `list`: `-p/--periodicity [daily|weekly|all]`
- `analyze`: `-l/--longest-streak`, `-s/--struggling`
- `load-fixtures`: `-r/--reset` (reset database)


## Running Tests

Run the complete test suite:

```bash
pytest test_habits.py -v
```

Run specific test categories:

```bash
# Test Habit class
pytest test_habits.py::TestHabitClass -v

# Test streak calculations
pytest test_habits.py::TestStreakCalculations -v

# Test database operations
pytest test_habits.py::TestDatabaseOperations -v

# Test analytics module
pytest test_habits.py::TestAnalyticsModule -v

# Test fixtures
pytest test_habits.py::TestFixtures -v
```

## Examples

```bash
# 1. Initialize with sample data
python cli.py load-fixtures

# 2. View all habits
python cli.py list

# 3. Complete a habit today
python cli.py complete "Exercise"

# 4. Check your streak
python cli.py streak "Exercise"

# 5. Create a new habit
python cli.py create "Learn Python" -p daily -d "Study Python for 1 hour"

# 6. View detailed analysis
python cli.py analyze

# 7. Find your best performing habit
python cli.py analyze --longest-streak
```

## Understanding Streaks

A **streak** is the number of consecutive periods where you completed a habit without missing any:

- **Daily habits**: Complete at least once per day
- **Weekly habits**: Complete at least once per week (Monday to Sunday)

If you miss a period your current streak resets to zero, but your longest streak is preserved.

## Technical Details

### Dependencies

- **click**: CLI framework for Python
- **tabulate**: Pretty-print tabular data
- **python-dateutil**: Powerful date handling
- **pytest**: Testing framework

### Database

The application uses SQLite for persistent storage. The database file (`habits.db`) is created automatically in the project directory on first run.
