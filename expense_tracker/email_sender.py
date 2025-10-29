"""Email functionality for sending expense reports."""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Optional


class EmailSender:
    """Handles sending expense reports via email."""

    def __init__(self, smtp_server: str = None, smtp_port: int = None,
                 sender_email: str = None, sender_password: str = None):
        """
        Initialize email sender with SMTP configuration.

        Args:
            smtp_server: SMTP server address (e.g., 'smtp.gmail.com')
            smtp_port: SMTP port (e.g., 587 for TLS)
            sender_email: Sender's email address
            sender_password: Sender's email password or app password
        """
        self.smtp_server = smtp_server or os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = smtp_port or int(os.getenv('SMTP_PORT', '587'))
        self.sender_email = sender_email or os.getenv('SENDER_EMAIL')
        self.sender_password = sender_password or os.getenv('SENDER_PASSWORD')

    def send_report(self, recipient_email: str, trip_name: str,
                   report_path: str, receipt_paths: Optional[List[str]] = None,
                   subject: Optional[str] = None, message_body: Optional[str] = None) -> bool:
        """
        Send expense report via email.

        Args:
            recipient_email: Recipient's email address
            trip_name: Name of the trip
            report_path: Path to the PDF report file
            receipt_paths: Optional list of receipt image paths to attach
            subject: Optional custom subject line
            message_body: Optional custom message body

        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.sender_email or not self.sender_password:
            print("Error: Email credentials not configured.")
            print("Please set SENDER_EMAIL and SENDER_PASSWORD environment variables")
            print("or pass them when initializing EmailSender.")
            return False

        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject or f"Expense Report: {trip_name}"

            # Create email body
            body = message_body or f"""
Hello,

Please find attached the expense report for {trip_name}.

This report includes:
- Summary of all expenses
- Breakdown by category
- Detailed expense list
- Receipt images (where available)

Best regards,
Expense Tracker System
"""
            msg.attach(MIMEText(body, 'plain'))

            # Attach PDF report
            if not self._attach_file(msg, report_path):
                print(f"Warning: Could not attach report file: {report_path}")
                return False

            # Attach receipt images if provided
            if receipt_paths:
                for receipt_path in receipt_paths:
                    if Path(receipt_path).exists():
                        self._attach_file(msg, receipt_path)

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            print(f"Email sent successfully to {recipient_email}")
            return True

        except smtplib.SMTPAuthenticationError:
            print("Error: Authentication failed. Check your email credentials.")
            print("For Gmail, you may need to use an 'App Password' instead of your regular password.")
            return False
        except Exception as e:
            print(f"Error sending email: {e}")
            return False

    def _attach_file(self, msg: MIMEMultipart, file_path: str) -> bool:
        """Attach a file to the email message."""
        try:
            filepath = Path(file_path)
            if not filepath.exists():
                return False

            with open(file_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())

            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filepath.name}",
            )
            msg.attach(part)
            return True

        except Exception as e:
            print(f"Error attaching file {file_path}: {e}")
            return False

    def test_connection(self) -> bool:
        """Test the email connection and credentials."""
        if not self.sender_email or not self.sender_password:
            print("Error: Email credentials not configured.")
            return False

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
            print("Email connection test successful!")
            return True
        except Exception as e:
            print(f"Email connection test failed: {e}")
            return False
