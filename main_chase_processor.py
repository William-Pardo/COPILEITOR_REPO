#!/usr/bin/env python3
"""
Main script to process Chase PDF statements and generate Excel reports.
"""

import os
import sys
from chase_processor import process_chase_pdf
from chase_excel_exporter import create_chase_excel_report

def main():
    # PDF file path
    pdf_path = "1-8 Chase YDL.pdf"

    # Check if PDF exists
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file '{pdf_path}' not found.")
        sys.exit(1)

    print(f"Processing PDF: {pdf_path}")

    try:
        # Process PDF
        transactions, year = process_chase_pdf(pdf_path)
        print(f"Found {len(transactions)} transactions for year {year}")

        # Generate Excel
        output_path = "chase_statement.xlsx"
        success, message, errors = create_chase_excel_report(transactions, output_path)

        if success:
            print(f"Success: {message}")
            print(f"Excel file saved as: {output_path}")
        else:
            print(f"Error: {message}")
            if errors:
                print("Errors:", errors)

    except Exception as e:
        print(f"Error processing PDF: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()