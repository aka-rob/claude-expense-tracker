#!/usr/bin/env python3
"""
Demo script to test the expense tracker functionality.
This creates sample data to demonstrate the application.
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from expense_tracker.models import Expense, ExpenseCategory
from expense_tracker.storage import ExpenseStorage
from expense_tracker.report_generator import ReportGenerator


def create_sample_data():
    """Create sample expense data for testing."""
    storage = ExpenseStorage()

    # Sample trip 1: Seattle Conference
    trip1_expenses = [
        Expense(
            description="Flight to Seattle",
            amount=325.50,
            category=ExpenseCategory.TRAVEL,
            date=(datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
        Expense(
            description="Hotel - 3 nights",
            amount=540.00,
            category=ExpenseCategory.LODGING,
            date=(datetime.now() - timedelta(days=9)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
        Expense(
            description="Airport taxi",
            amount=45.00,
            category=ExpenseCategory.TRANSPORTATION,
            date=(datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
        Expense(
            description="Conference registration",
            amount=299.00,
            category=ExpenseCategory.OTHER,
            date=(datetime.now() - timedelta(days=9)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
        Expense(
            description="Client dinner",
            amount=125.75,
            category=ExpenseCategory.MEALS,
            date=(datetime.now() - timedelta(days=8)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
        Expense(
            description="Breakfast meeting",
            amount=32.50,
            category=ExpenseCategory.MEALS,
            date=(datetime.now() - timedelta(days=9)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
        Expense(
            description="Return taxi",
            amount=48.00,
            category=ExpenseCategory.TRANSPORTATION,
            date=(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
            trip_name="Seattle Conference 2024"
        ),
    ]

    # Sample trip 2: Boston Meeting
    trip2_expenses = [
        Expense(
            description="Round-trip train ticket",
            amount=180.00,
            category=ExpenseCategory.TRAVEL,
            date=(datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'),
            trip_name="Boston Client Meeting"
        ),
        Expense(
            description="Hotel - 1 night",
            amount=195.00,
            category=ExpenseCategory.LODGING,
            date=(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'),
            trip_name="Boston Client Meeting"
        ),
        Expense(
            description="Lunch with client",
            amount=78.50,
            category=ExpenseCategory.MEALS,
            date=(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'),
            trip_name="Boston Client Meeting"
        ),
        Expense(
            description="Office supplies",
            amount=45.25,
            category=ExpenseCategory.SUPPLIES,
            date=(datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'),
            trip_name="Boston Client Meeting"
        ),
    ]

    # Save all expenses
    print("Creating sample expense data...")
    for expense in trip1_expenses + trip2_expenses:
        if storage.save_expense(expense):
            print(f"  Added: {expense.description} - ${expense.amount:.2f}")

    print(f"\nCreated {len(trip1_expenses) + len(trip2_expenses)} sample expenses")
    print(f"Trip 1: Seattle Conference 2024 - {len(trip1_expenses)} expenses, Total: ${sum(e.amount for e in trip1_expenses):.2f}")
    print(f"Trip 2: Boston Client Meeting - {len(trip2_expenses)} expenses, Total: ${sum(e.amount for e in trip2_expenses):.2f}")


def generate_sample_report():
    """Generate a sample report."""
    storage = ExpenseStorage()
    report_gen = ReportGenerator()

    trip_name = "Seattle Conference 2024"
    expenses = storage.get_expenses_by_trip(trip_name)

    if expenses:
        print(f"\nGenerating sample report for '{trip_name}'...")
        report_path = report_gen.generate_trip_report(trip_name, expenses)
        print(f"Report saved to: {report_path}")
    else:
        print(f"No expenses found for trip '{trip_name}'")


if __name__ == '__main__':
    print("=" * 60)
    print("Expense Tracker - Demo Script")
    print("=" * 60)

    # Check if data already exists
    storage = ExpenseStorage()
    existing_expenses = storage.load_all_expenses()

    if existing_expenses:
        print(f"\nFound {len(existing_expenses)} existing expenses.")
        response = input("Do you want to clear existing data and create new sample data? (y/n): ")
        if response.lower() != 'y':
            print("Demo cancelled.")
            sys.exit(0)

        # Clear existing data
        storage._write_expenses([])
        print("Existing data cleared.")

    # Create sample data
    create_sample_data()

    # Generate sample report
    generate_sample_report()

    print("\n" + "=" * 60)
    print("Demo complete! Try these commands:")
    print("=" * 60)
    print("  python expense_tracker.py list")
    print("  python expense_tracker.py trips")
    print("  python expense_tracker.py list --trip 'Seattle Conference 2024'")
    print("  python expense_tracker.py report --trip 'Seattle Conference 2024'")
    print("=" * 60)
