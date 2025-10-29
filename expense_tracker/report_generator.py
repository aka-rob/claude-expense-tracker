"""Report generation for expense tracking."""

from datetime import datetime
from pathlib import Path
from typing import List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from .models import Expense


class ReportGenerator:
    """Generates PDF reports for expenses."""

    def __init__(self, output_dir: str = "reports"):
        """Initialize report generator."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.styles = getSampleStyleSheet()

    def generate_trip_report(self, trip_name: str, expenses: List[Expense]) -> str:
        """
        Generate a PDF report for a trip.

        Args:
            trip_name: Name of the trip
            expenses: List of expenses for the trip

        Returns:
            Path to generated PDF file
        """
        # Create filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{trip_name.replace(' ', '_')}_{timestamp}.pdf"
        filepath = self.output_dir / filename

        # Create PDF document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )

        # Container for the 'Flowable' objects
        elements = []

        # Add title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        title = Paragraph(f"Expense Report: {trip_name}", title_style)
        elements.append(title)

        # Add generation date
        date_style = ParagraphStyle(
            'DateStyle',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.grey,
            alignment=TA_CENTER
        )
        date_text = Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", date_style)
        elements.append(date_text)
        elements.append(Spacer(1, 0.3 * inch))

        # Calculate totals
        total_amount = sum(e.amount for e in expenses)
        category_totals = {}
        for expense in expenses:
            category_totals[expense.category] = category_totals.get(expense.category, 0) + expense.amount

        # Add summary section
        summary_style = self.styles['Heading2']
        summary_style.textColor = colors.HexColor('#34495E')
        elements.append(Paragraph("Summary", summary_style))
        elements.append(Spacer(1, 0.1 * inch))

        summary_data = [
            ['Total Expenses:', f'${total_amount:.2f}'],
            ['Number of Expenses:', str(len(expenses))],
        ]

        summary_table = Table(summary_data, colWidths=[3 * inch, 2 * inch])
        summary_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ECF0F1')),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3 * inch))

        # Add category breakdown
        elements.append(Paragraph("Expenses by Category", summary_style))
        elements.append(Spacer(1, 0.1 * inch))

        category_data = [['Category', 'Amount', 'Percentage']]
        for category, amount in sorted(category_totals.items()):
            percentage = (amount / total_amount * 100) if total_amount > 0 else 0
            category_data.append([category, f'${amount:.2f}', f'{percentage:.1f}%'])

        category_table = Table(category_data, colWidths=[2.5 * inch, 1.5 * inch, 1.5 * inch])
        category_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ECF0F1')]),
        ]))
        elements.append(category_table)
        elements.append(Spacer(1, 0.4 * inch))

        # Add detailed expense list
        elements.append(Paragraph("Detailed Expenses", summary_style))
        elements.append(Spacer(1, 0.1 * inch))

        # Sort expenses by date
        sorted_expenses = sorted(expenses, key=lambda x: x.date)

        expense_data = [['Date', 'Description', 'Category', 'Amount', 'Receipt']]
        for expense in sorted_expenses:
            receipt_status = 'Yes' if expense.receipt_path else 'No'
            expense_data.append([
                expense.date,
                expense.description[:30] + '...' if len(expense.description) > 30 else expense.description,
                expense.category,
                f'${expense.amount:.2f}',
                receipt_status
            ])

        expense_table = Table(expense_data, colWidths=[1 * inch, 2.2 * inch, 1.2 * inch, 0.9 * inch, 0.7 * inch])
        expense_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 8),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
            ('ALIGN', (4, 0), (4, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ECF0F1')]),
        ]))
        elements.append(expense_table)

        # Add receipt images
        expenses_with_receipts = [e for e in sorted_expenses if e.receipt_path]
        if expenses_with_receipts:
            elements.append(PageBreak())
            elements.append(Paragraph("Receipt Images", summary_style))
            elements.append(Spacer(1, 0.2 * inch))

            for expense in expenses_with_receipts:
                if expense.receipt_path and Path(expense.receipt_path).exists():
                    # Add expense details
                    receipt_title = f"{expense.date} - {expense.description} - ${expense.amount:.2f}"
                    elements.append(Paragraph(receipt_title, self.styles['Heading3']))
                    elements.append(Spacer(1, 0.1 * inch))

                    # Add receipt image
                    try:
                        img = Image(expense.receipt_path, width=5 * inch, height=5 * inch, kind='proportional')
                        elements.append(img)
                        elements.append(Spacer(1, 0.3 * inch))
                    except Exception as e:
                        elements.append(Paragraph(f"Error loading receipt: {e}", self.styles['Normal']))
                        elements.append(Spacer(1, 0.2 * inch))

        # Build PDF
        doc.build(elements)

        return str(filepath)
