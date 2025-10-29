"""Setup script for Expense Tracker."""

from setuptools import setup, find_packages

setup(
    name='expense-tracker',
    version='1.0.0',
    description='Track expenses for work trips with receipt storage and email reporting',
    packages=find_packages(),
    install_requires=[
        'click>=8.1.0',
        'Pillow>=10.0.0',
        'reportlab>=4.0.0',
        'python-dateutil>=2.8.0',
    ],
    entry_points={
        'console_scripts': [
            'expense-tracker=expense_tracker.cli:cli',
        ],
    },
    python_requires='>=3.7',
)
