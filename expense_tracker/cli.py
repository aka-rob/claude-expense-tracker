"""Command-line interface for expense tracker."""

import click
from datetime import datetime
from pathlib import Path
from .models import Expense, ExpenseCategory
from .storage import ExpenseStorage
from .image_handler import ImageHandler
from .report_generator import ReportGenerator
from .email_sender import EmailSender


# Initialize components
storage = ExpenseStorage()
image_handler = ImageHandler()
report_gen = ReportGenerator()


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """Expense Tracker for Work Trips - Track expenses, store receipts, and generate reports."""
    pass


@cli.command()
@click.option('--trip', '-t', required=True, help='Trip name')
@click.option('--description', '-d', required=True, help='Expense description')
@click.option('--amount', '-a', required=True, type=float, help='Expense amount')
@click.option('--category', '-c', type=click.Choice(ExpenseCategory.all_categories()),
              required=True, help='Expense category')
@click.option('--date', type=str, default=None, help='Date (YYYY-MM-DD, defaults to today)')
@click.option('--receipt', '-r', type=click.Path(exists=True), help='Path to receipt image')
@click.option('--notes', '-n', type=str, help='Additional notes')
def add(trip, description, amount, category, date, receipt, notes):
    """Add a new expense."""
    # Use today's date if not provided
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    else:
        # Validate date format
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            click.echo("Error: Date must be in YYYY-MM-DD format")
            return

    # Create expense
    expense = Expense(
        description=description,
        amount=amount,
        category=category,
        date=date,
        trip_name=trip,
        notes=notes
    )

    # Handle receipt if provided
    if receipt:
        receipt_path = image_handler.save_receipt(receipt, expense.id)
        if receipt_path:
            expense.receipt_path = receipt_path
            click.echo(f"Receipt saved: {receipt_path}")
        else:
            click.echo("Warning: Failed to save receipt image")

    # Save expense
    if storage.save_expense(expense):
        click.echo(f"Expense added successfully! ID: {expense.id}")
        click.echo(f"  Trip: {trip}")
        click.echo(f"  Amount: ${amount:.2f}")
        click.echo(f"  Category: {category}")
        click.echo(f"  Date: {date}")
    else:
        click.echo("Error: Failed to save expense")


@cli.command()
@click.option('--trip', '-t', help='Filter by trip name')
def list(trip):
    """List all expenses or expenses for a specific trip."""
    if trip:
        expenses = storage.get_expenses_by_trip(trip)
        click.echo(f"\nExpenses for trip: {trip}")
    else:
        expenses = storage.load_all_expenses()
        click.echo("\nAll expenses:")

    if not expenses:
        click.echo("No expenses found.")
        return

    # Calculate total
    total = sum(e.amount for e in expenses)

    # Display expenses
    click.echo("-" * 100)
    click.echo(f"{'Date':<12} {'Trip':<20} {'Description':<25} {'Category':<15} {'Amount':>10} {'Receipt':>8}")
    click.echo("-" * 100)

    for expense in sorted(expenses, key=lambda x: x.date):
        receipt_mark = '✓' if expense.receipt_path else '✗'
        desc = expense.description[:22] + '...' if len(expense.description) > 25 else expense.description
        trip_name = expense.trip_name[:17] + '...' if len(expense.trip_name) > 20 else expense.trip_name
        click.echo(f"{expense.date:<12} {trip_name:<20} {desc:<25} {expense.category:<15} ${expense.amount:>9.2f} {receipt_mark:>8}")

    click.echo("-" * 100)
    click.echo(f"{'Total:':<72} ${total:>9.2f}")
    click.echo(f"Number of expenses: {len(expenses)}\n")


@cli.command()
@click.argument('expense_id')
def view(expense_id):
    """View details of a specific expense."""
    expense = storage.get_expense_by_id(expense_id)

    if not expense:
        click.echo(f"Error: Expense with ID {expense_id} not found")
        return

    click.echo("\nExpense Details:")
    click.echo("-" * 50)
    click.echo(f"ID:          {expense.id}")
    click.echo(f"Trip:        {expense.trip_name}")
    click.echo(f"Date:        {expense.date}")
    click.echo(f"Description: {expense.description}")
    click.echo(f"Category:    {expense.category}")
    click.echo(f"Amount:      ${expense.amount:.2f}")
    click.echo(f"Receipt:     {'Yes' if expense.receipt_path else 'No'}")
    if expense.receipt_path:
        click.echo(f"Receipt Path: {expense.receipt_path}")
    if expense.notes:
        click.echo(f"Notes:       {expense.notes}")
    click.echo("-" * 50 + "\n")


@cli.command()
@click.argument('expense_id')
def delete(expense_id):
    """Delete an expense."""
    expense = storage.get_expense_by_id(expense_id)

    if not expense:
        click.echo(f"Error: Expense with ID {expense_id} not found")
        return

    # Confirm deletion
    if click.confirm(f"Delete expense '{expense.description}' (${expense.amount:.2f})?"):
        # Delete receipt if exists
        if expense.receipt_path:
            image_handler.delete_receipt(expense.id)

        if storage.delete_expense(expense_id):
            click.echo("Expense deleted successfully")
        else:
            click.echo("Error: Failed to delete expense")


@cli.command()
def trips():
    """List all trips."""
    all_trips = storage.get_all_trips()

    if not all_trips:
        click.echo("No trips found.")
        return

    click.echo("\nAll trips:")
    click.echo("-" * 60)

    for trip_name in all_trips:
        expenses = storage.get_expenses_by_trip(trip_name)
        total = sum(e.amount for e in expenses)
        click.echo(f"{trip_name:<40} {len(expenses):>5} expenses  ${total:>10.2f}")

    click.echo("-" * 60 + "\n")


@cli.command()
@click.option('--trip', '-t', required=True, help='Trip name to generate report for')
@click.option('--output', '-o', help='Custom output filename')
def report(trip, output):
    """Generate a PDF report for a trip."""
    expenses = storage.get_expenses_by_trip(trip)

    if not expenses:
        click.echo(f"Error: No expenses found for trip '{trip}'")
        return

    click.echo(f"Generating report for trip: {trip}")
    click.echo(f"Found {len(expenses)} expenses totaling ${sum(e.amount for e in expenses):.2f}")

    try:
        report_path = report_gen.generate_trip_report(trip, expenses)
        click.echo(f"\nReport generated successfully!")
        click.echo(f"Location: {report_path}")
    except Exception as e:
        click.echo(f"Error generating report: {e}")


@cli.command()
@click.option('--trip', '-t', required=True, help='Trip name')
@click.option('--email', '-e', required=True, help='Recipient email address')
@click.option('--subject', '-s', help='Custom email subject')
@click.option('--message', '-m', help='Custom email message')
def email(trip, email, subject, message):
    """Generate report and email it."""
    expenses = storage.get_expenses_by_trip(trip)

    if not expenses:
        click.echo(f"Error: No expenses found for trip '{trip}'")
        return

    click.echo(f"Generating report for trip: {trip}")

    try:
        # Generate report
        report_path = report_gen.generate_trip_report(trip, expenses)
        click.echo(f"Report generated: {report_path}")

        # Collect receipt paths
        receipt_paths = [e.receipt_path for e in expenses if e.receipt_path and Path(e.receipt_path).exists()]

        # Send email
        email_sender = EmailSender()
        click.echo(f"\nSending email to: {email}")

        if email_sender.send_report(email, trip, report_path, receipt_paths, subject, message):
            click.echo("Email sent successfully!")
        else:
            click.echo("Failed to send email. Please check your email configuration.")
            click.echo("\nTo configure email, set these environment variables:")
            click.echo("  SENDER_EMAIL=your-email@example.com")
            click.echo("  SENDER_PASSWORD=your-password")
            click.echo("  SMTP_SERVER=smtp.gmail.com (optional, defaults to Gmail)")
            click.echo("  SMTP_PORT=587 (optional, defaults to 587)")

    except Exception as e:
        click.echo(f"Error: {e}")


@cli.command()
def config():
    """Show current configuration and test email connection."""
    click.echo("\nExpense Tracker Configuration")
    click.echo("=" * 50)

    # Storage info
    click.echo(f"\nData directory: {storage.data_dir}")
    click.echo(f"Receipts directory: {image_handler.receipts_dir}")
    click.echo(f"Reports directory: {report_gen.output_dir}")

    # Count expenses
    expenses = storage.load_all_expenses()
    click.echo(f"\nTotal expenses: {len(expenses)}")
    click.echo(f"Total trips: {len(storage.get_all_trips())}")

    # Email config
    email_sender = EmailSender()
    click.echo(f"\nEmail Configuration:")
    click.echo(f"  SMTP Server: {email_sender.smtp_server}")
    click.echo(f"  SMTP Port: {email_sender.smtp_port}")
    click.echo(f"  Sender Email: {email_sender.sender_email or 'Not configured'}")
    click.echo(f"  Password: {'Set' if email_sender.sender_password else 'Not configured'}")

    if email_sender.sender_email and email_sender.sender_password:
        click.echo("\nTesting email connection...")
        email_sender.test_connection()

    click.echo("=" * 50 + "\n")


if __name__ == '__main__':
    cli()
