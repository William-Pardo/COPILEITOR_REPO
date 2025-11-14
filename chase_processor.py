import pdfplumber
import re
import pandas as pd
from datetime import datetime

def extract_statement_year(pdf_path):
    """
    Extract the statement year from the PDF header.
    Looks for date range like "August 01, 2025 through August 29, 2025"
    """
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                # Look for date range pattern
                date_match = re.search(r'(\w+)\s+\d{1,2},\s+(\d{4})\s+through\s+(\w+)\s+\d{1,2},\s+(\d{4})', text)
                if date_match:
                    # Extract year from the first date
                    year = int(date_match.group(2))
                    return year
    return 2025  # Default fallback

def extract_deposits(pdf_path):
    """
    Extract deposits from DEPOSITS AND ADDITIONS section.
    Returns list of dicts with date, description, amount
    """
    deposits = []
    in_deposits_section = False

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                if 'DEPOSITS AND ADDITIONS' in line:
                    in_deposits_section = True
                    continue
                elif in_deposits_section and ('ATM &' in line or 'ELECTRONIC' in line or 'Total Deposits' in line):
                    break

                if in_deposits_section:
                    # Skip header
                    if 'DATE' in line and 'DESCRIPTION' in line and 'AMOUNT' in line:
                        continue

                    # Match transaction line: MM/DD Description Amount
                    match = re.match(r'(\d{2}/\d{2})\s+(.+?)\s+\$?([\d,]+\.\d{2})$', line)
                    if match:
                        date_str, description, amount_str = match.groups()
                        amount = float(amount_str.replace(',', ''))
                        deposits.append({
                            'date': date_str,
                            'description': description.strip(),
                            'amount': amount,
                            'type': 'deposit'
                        })

    return deposits

def extract_atm_debit_withdrawals(pdf_path):
    """
    Extract ATM & Debit Card withdrawals.
    Returns list of dicts with date, description, amount
    """
    withdrawals = []
    in_section = False

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                if 'ATM & DEBIT CARD WITHDRAWALS' in line:
                    in_section = True
                    continue
                elif in_section and ('ATM & Debit Card Summary' in line or 'Total ATM' in line):
                    break

                if in_section:
                    # Skip header
                    if 'DATE' in line and 'DESCRIPTION' in line and 'AMOUNT' in line:
                        continue

                    # Match transaction line
                    match = re.match(r'(\d{2}/\d{2})\s+(.+?)\s+\$?([\d,]+\.\d{2})$', line)
                    if match:
                        date_str, description, amount_str = match.groups()
                        amount = float(amount_str.replace(',', ''))
                        withdrawals.append({
                            'date': date_str,
                            'description': description.strip(),
                            'amount': amount,
                            'type': 'debit'
                        })

    return withdrawals

def extract_electronic_withdrawals(pdf_path):
    """
    Extract Electronic withdrawals.
    Returns list of dicts with date, description, amount
    """
    withdrawals = []
    in_section = False

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                if 'ELECTRONIC WITHDRAWALS' in line and 'continued' not in line:
                    in_section = True
                    continue
                elif in_section and ('Total Electronic' in line or 'DAILY ENDING' in line):
                    break

                if in_section:
                    # Skip header
                    if 'DATE' in line and 'DESCRIPTION' in line and 'AMOUNT' in line:
                        continue

                    # Match transaction line - electronic withdrawals have complex format
                    # Look for date at start, then description, then amount at end
                    if re.match(r'\d{2}/\d{2}', line):
                        # Split by $ to find amount
                        if '$' in line:
                            parts = line.split('$')
                            if len(parts) >= 2:
                                desc_part = parts[0].strip()
                                amount_part = parts[-1].strip()

                                # Extract date and description
                                date_match = re.match(r'(\d{2}/\d{2})\s+(.+)', desc_part)
                                if date_match:
                                    date_str, description = date_match.groups()
                                    # Clean amount
                                    amount_match = re.match(r'([\d,]+\.\d{2})', amount_part)
                                    if amount_match:
                                        amount = float(amount_match.group(1).replace(',', ''))
                                        withdrawals.append({
                                            'date': date_str,
                                            'description': description.strip(),
                                            'amount': amount,
                                            'type': 'debit'
                                        })

    return withdrawals

def process_chase_pdf(pdf_path):
    """
    Main function to process Chase PDF and return all transactions.
    """
    year = extract_statement_year(pdf_path)

    # Extract all transactions
    deposits = extract_deposits(pdf_path)
    atm_withdrawals = extract_atm_debit_withdrawals(pdf_path)
    electronic_withdrawals = extract_electronic_withdrawals(pdf_path)

    # Combine all transactions
    all_transactions = deposits + atm_withdrawals + electronic_withdrawals

    # Convert dates to full format and sort
    for transaction in all_transactions:
        date_str = transaction['date']
        # Add year to date
        full_date = f"{date_str}/{year}"
        transaction['date'] = full_date

    # Sort by date
    all_transactions.sort(key=lambda x: datetime.strptime(x['date'], '%m/%d/%Y'))

    return all_transactions, year