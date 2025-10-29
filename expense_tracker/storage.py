"""Storage management for expenses."""

import json
import os
from pathlib import Path
from typing import List, Optional
from .models import Expense


class ExpenseStorage:
    """Manages expense data persistence."""

    def __init__(self, data_dir: str = "data"):
        """Initialize storage with data directory."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.expenses_file = self.data_dir / "expenses.json"
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create expenses file if it doesn't exist."""
        if not self.expenses_file.exists():
            with open(self.expenses_file, 'w') as f:
                json.dump([], f)

    def save_expense(self, expense: Expense) -> bool:
        """Save a new expense."""
        expenses = self.load_all_expenses()
        expense_dicts = [e.to_dict() for e in expenses]
        expense_dicts.append(expense.to_dict())
        return self._write_expenses(expense_dicts)

    def load_all_expenses(self) -> List[Expense]:
        """Load all expenses from storage."""
        with open(self.expenses_file, 'r') as f:
            data = json.load(f)
            return [Expense.from_dict(item) for item in data]

    def get_expenses_by_trip(self, trip_name: str) -> List[Expense]:
        """Get all expenses for a specific trip."""
        all_expenses = self.load_all_expenses()
        return [e for e in all_expenses if e.trip_name == trip_name]

    def get_expense_by_id(self, expense_id: str) -> Optional[Expense]:
        """Get a specific expense by ID."""
        all_expenses = self.load_all_expenses()
        for expense in all_expenses:
            if expense.id == expense_id:
                return expense
        return None

    def update_expense(self, expense_id: str, updated_expense: Expense) -> bool:
        """Update an existing expense."""
        expenses = self.load_all_expenses()
        for i, exp in enumerate(expenses):
            if exp.id == expense_id:
                expenses[i] = updated_expense
                return self._write_expenses([e.to_dict() for e in expenses])
        return False

    def delete_expense(self, expense_id: str) -> bool:
        """Delete an expense."""
        expenses = self.load_all_expenses()
        updated = [e for e in expenses if e.id != expense_id]
        if len(updated) < len(expenses):
            return self._write_expenses([e.to_dict() for e in updated])
        return False

    def get_all_trips(self) -> List[str]:
        """Get list of all unique trip names."""
        expenses = self.load_all_expenses()
        return sorted(list(set(e.trip_name for e in expenses)))

    def _write_expenses(self, expenses: list) -> bool:
        """Write expenses to file."""
        try:
            with open(self.expenses_file, 'w') as f:
                json.dump(expenses, f, indent=2)
            return True
        except Exception as e:
            print(f"Error writing expenses: {e}")
            return False
