# Expense Tracker for Work Trips

A comprehensive command-line application to track work trip expenses, store receipt images, categorize spending, and generate professional PDF reports that can be emailed with all receipts attached.

## Features

- **Track Expenses**: Add, view, list, and delete expenses with detailed information
- **Receipt Storage**: Automatically store and optimize receipt images
- **Categorization**: Organize expenses by category (Travel, Meals, Lodging, Transportation, Supplies, Other)
- **Trip Management**: Group expenses by work trip
- **PDF Reports**: Generate professional PDF reports with:
  - Summary statistics
  - Category breakdowns with percentages
  - Detailed expense listings
  - Embedded receipt images
- **Email Integration**: Send reports directly to your work email with all receipts attached

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd claude-trial
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Install as a command-line tool:
```bash
pip install -e .
```

After installation, you can use `expense-tracker` command directly, or run `python expense_tracker.py`.

## Quick Start

### Adding an Expense

Add an expense with a receipt:
```bash
python expense_tracker.py add \
  --trip "Seattle Conference 2024" \
  --description "Taxi to airport" \
  --amount 45.50 \
  --category Transportation \
  --receipt /path/to/receipt.jpg
```

Add an expense without a receipt:
```bash
python expense_tracker.py add \
  -t "Seattle Conference 2024" \
  -d "Coffee meeting" \
  -a 8.75 \
  -c Meals
```

### Viewing Expenses

List all expenses:
```bash
python expense_tracker.py list
```

List expenses for a specific trip:
```bash
python expense_tracker.py list --trip "Seattle Conference 2024"
```

View details of a specific expense:
```bash
python expense_tracker.py view <expense-id>
```

### Managing Trips

View all trips with totals:
```bash
python expense_tracker.py trips
```

### Generating Reports

Generate a PDF report for a trip:
```bash
python expense_tracker.py report --trip "Seattle Conference 2024"
```

The report will be saved in the `reports/` directory and includes:
- Summary of total expenses
- Breakdown by category with percentages
- Detailed expense table
- All receipt images

### Emailing Reports

Configure email settings first (see Email Configuration section below), then:

```bash
python expense_tracker.py email \
  --trip "Seattle Conference 2024" \
  --email your-work-email@company.com
```

You can customize the email:
```bash
python expense_tracker.py email \
  -t "Seattle Conference 2024" \
  -e manager@company.com \
  -s "Expense Report - Q4 Conference" \
  -m "Please review the attached expense report for the Seattle conference."
```

## Email Configuration

To send emails, you need to configure SMTP settings. Create a `.env` file or set environment variables:

```bash
export SENDER_EMAIL=your-email@example.com
export SENDER_PASSWORD=your-app-password
export SMTP_SERVER=smtp.gmail.com  # Optional, defaults to Gmail
export SMTP_PORT=587               # Optional, defaults to 587
```

### Gmail Setup

For Gmail, you need to use an **App Password**:

1. Go to your Google Account settings
2. Enable 2-Factor Authentication
3. Go to Security > App Passwords
4. Generate a new app password for "Mail"
5. Use this app password as your `SENDER_PASSWORD`

### Test Configuration

Test your email configuration:
```bash
python expense_tracker.py config
```

This will show your current settings and test the email connection.

## Available Commands

| Command | Description |
|---------|-------------|
| `add` | Add a new expense |
| `list` | List all expenses or filter by trip |
| `view` | View details of a specific expense |
| `delete` | Delete an expense |
| `trips` | List all trips with summaries |
| `report` | Generate PDF report for a trip |
| `email` | Generate and email a report |
| `config` | Show configuration and test email |

## Expense Categories

- **Travel**: Flights, trains, rental cars
- **Meals**: Restaurants, catering, groceries
- **Lodging**: Hotels, accommodations
- **Transportation**: Taxis, rideshare, parking, tolls
- **Supplies**: Office supplies, materials
- **Other**: Miscellaneous expenses

## Data Storage

The application stores data in the following structure:

```
claude-trial/
├── data/              # JSON storage for expenses
│   └── expenses.json
├── receipts/          # Receipt images (optimized)
│   └── <expense-id>.jpg
└── reports/           # Generated PDF reports
    └── <trip-name>_<timestamp>.pdf
```

## Command Reference

### Add Expense
```bash
python expense_tracker.py add [OPTIONS]

Options:
  -t, --trip TEXT         Trip name [required]
  -d, --description TEXT  Expense description [required]
  -a, --amount FLOAT      Expense amount [required]
  -c, --category CHOICE   Category [required]
  --date TEXT            Date (YYYY-MM-DD, defaults to today)
  -r, --receipt PATH     Path to receipt image
  -n, --notes TEXT       Additional notes
```

### List Expenses
```bash
python expense_tracker.py list [OPTIONS]

Options:
  -t, --trip TEXT  Filter by trip name
```

### View Expense
```bash
python expense_tracker.py view EXPENSE_ID
```

### Delete Expense
```bash
python expense_tracker.py delete EXPENSE_ID
```

### Generate Report
```bash
python expense_tracker.py report [OPTIONS]

Options:
  -t, --trip TEXT    Trip name [required]
  -o, --output TEXT  Custom output filename
```

### Email Report
```bash
python expense_tracker.py email [OPTIONS]

Options:
  -t, --trip TEXT     Trip name [required]
  -e, --email TEXT    Recipient email [required]
  -s, --subject TEXT  Custom email subject
  -m, --message TEXT  Custom email message
```

## Example Workflow

1. **Start a new trip**:
```bash
python expense_tracker.py add -t "Boston Q1 Meeting" -d "Flight to Boston" -a 320.00 -c Travel -r flight_receipt.pdf
```

2. **Add expenses throughout the trip**:
```bash
python expense_tracker.py add -t "Boston Q1 Meeting" -d "Hotel - 3 nights" -a 450.00 -c Lodging -r hotel_receipt.jpg
python expense_tracker.py add -t "Boston Q1 Meeting" -d "Client dinner" -a 85.50 -c Meals -r dinner_receipt.jpg
python expense_tracker.py add -t "Boston Q1 Meeting" -d "Taxi to hotel" -a 25.00 -c Transportation
```

3. **Review expenses**:
```bash
python expense_tracker.py list -t "Boston Q1 Meeting"
```

4. **Generate and send report**:
```bash
python expense_tracker.py email -t "Boston Q1 Meeting" -e accounting@company.com
```

## Tips

- **Receipt Images**: Supports JPG, PNG, GIF, and BMP formats. Images are automatically optimized to save space.
- **Date Format**: Always use YYYY-MM-DD format for dates (e.g., 2024-03-15)
- **Expense IDs**: Use the `list` command to find expense IDs for viewing or deleting
- **Backup**: The `data/expenses.json` file contains all your expense data - back it up regularly
- **Email Testing**: Use the `config` command to verify your email setup before sending reports

## Troubleshooting

**Email not sending?**
- Verify your email credentials with `python expense_tracker.py config`
- For Gmail, make sure you're using an App Password, not your regular password
- Check that 2-Factor Authentication is enabled on your Google account

**Receipt image not saving?**
- Ensure the image file exists and path is correct
- Check that the image format is supported (JPG, PNG, GIF, BMP)
- Verify you have write permissions in the receipts directory

**Report generation fails?**
- Ensure the trip has at least one expense
- Check that you have write permissions in the reports directory

## Requirements

- Python 3.7 or higher
- Dependencies listed in `requirements.txt`

## License

This project is open source and available for personal and commercial use.