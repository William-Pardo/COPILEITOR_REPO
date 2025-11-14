import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, NamedStyle
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import datetime

def prepare_transaction_data(transactions):
    """
    Prepare transactions into DataFrame format for Excel export.
    Categorizes deposits and debits into proper columns.
    """
    data = []

    for transaction in transactions:
        row = {
            'Date': transaction['date'],
            'Check': '',  # No check numbers in this PDF
            'Description': transaction['description'],
            'Account': '',
            'Deposits': transaction['amount'] if transaction['type'] == 'deposit' else 0,
            'Debits': transaction['amount'] if transaction['type'] == 'debit' else 0,
            'Balance': None  # Will be calculated by formula
        }
        data.append(row)

    df = pd.DataFrame(data)
    return df

def add_monthly_totals(df):
    """
    Add monthly total rows to the DataFrame.
    """
    if df.empty:
        return df

    # Group by month
    df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%Y')
    df['Month'] = df['Date'].dt.to_period('M')

    result_rows = []
    monthly_groups = df.groupby('Month')

    for month, group in monthly_groups:
        # Add regular transactions
        for _, row in group.iterrows():
            result_rows.append({
                'Date': row['Date'].strftime('%m/%d/%Y'),
                'Check': row['Check'],
                'Description': row['Description'],
                'Account': row['Account'],
                'Deposits': row['Deposits'],
                'Debits': row['Debits'],
                'Balance': None,
                'Is_Monthly_Total': False
            })

        # Add monthly total row
        month_name = month.strftime('%B %Y')
        total_deposits = group['Deposits'].sum()
        total_debits = group['Debits'].sum()

        result_rows.append({
            'Date': '',
            'Check': '',
            'Description': f'Total {month_name}',
            'Account': '',
            'Deposits': total_deposits,
            'Debits': total_debits,
            'Balance': None,
            'Is_Monthly_Total': True
        })

    result_df = pd.DataFrame(result_rows)
    return result_df

def export_chase_to_excel(transactions, filename, initial_balance=0.0):
    """
    Export transactions to Excel with specific Chase formatting.
    """
    # Prepare data
    df = prepare_transaction_data(transactions)
    df_with_totals = add_monthly_totals(df)

    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    # Write headers
    headers = ['Date', 'Check', 'Description', 'Account', 'Deposits', 'Debits', 'Balance']
    for col_num, header in enumerate(headers, 1):
        ws.cell(row=1, column=col_num, value=header)
        ws.cell(row=1, column=col_num).font = Font(bold=True)

    # Set initial balance in G2 (empty as requested, but we'll add comment and validation)
    ws.cell(row=2, column=7, value=None)  # Empty

    # Add comment to G2
    comment = Comment("Verifica el balance real con el statement", "Sistema")
    ws.cell(row=2, column=7).comment = comment

    # Add data validation to G2 (allow any value)
    dv = DataValidation(type="custom", formula1="TRUE", showInputMessage=True)
    dv.promptTitle = "Verificar el balance"
    dv.prompt = "Por favor verifica el balance real con el statement"
    ws.add_data_validation(dv)
    dv.add(ws.cell(row=2, column=7))

    # Write data starting from row 3
    current_row = 3
    monthly_ranges = {}

    for idx, row in df_with_totals.iterrows():
        is_monthly_total = row.get('Is_Monthly_Total', False)

        # Write data
        ws.cell(row=current_row, column=1, value=row.get('Date', ''))
        ws.cell(row=current_row, column=2, value=row.get('Check', ''))
        ws.cell(row=current_row, column=3, value=row.get('Description', ''))

        if is_monthly_total:
            # Monthly total row - add SUM formulas
            month_name = str(row.get('Description', '')).replace('Total ', '')
            if month_name in monthly_ranges:
                start_row, end_row = monthly_ranges[month_name]
                # SUM formulas for Deposits (E) and Debits (F)
                ws.cell(row=current_row, column=5, value=f"=SUM(E{start_row}:E{end_row})")
                ws.cell(row=current_row, column=6, value=f"=SUM(F{start_row}:F{end_row})")
                # Balance formula (same as previous row)
                ws.cell(row=current_row, column=7, value=f"=G{current_row-1}")

                # Apply gray fill
                gray_fill = PatternFill(start_color="FFD3D3D3", end_color="FFD3D3D3", fill_type="solid")
                ws.cell(row=current_row, column=5).fill = gray_fill
                ws.cell(row=current_row, column=6).fill = gray_fill
        else:
            # Regular transaction row
            ws.cell(row=current_row, column=4, value=row.get('Account', ''))
            deposits = row.get('Deposits', 0)
            debits = row.get('Debits', 0)

            if deposits != 0:
                ws.cell(row=current_row, column=5, value=deposits)
            if debits != 0:
                ws.cell(row=current_row, column=6, value=debits)

            # Balance formula: =G{current_row-1} + E{current_row} - F{current_row}
            ws.cell(row=current_row, column=7, value=f"=G{current_row-1}+E{current_row}-F{current_row}")

            # Track monthly ranges for totals
            if pd.notna(row.get('Date')) and row.get('Date'):
                try:
                    date_obj = pd.to_datetime(row.get('Date'), errors='coerce')
                    if pd.notna(date_obj):
                        month_key = date_obj.strftime('%B %Y')
                        if month_key not in monthly_ranges:
                            monthly_ranges[month_key] = [current_row, current_row]
                        else:
                            monthly_ranges[month_key][1] = current_row
                except:
                    pass

        current_row += 1

    # Format columns
    # Date format
    date_style = NamedStyle(name='date_style', number_format='mm/dd/yyyy')
    for row_num in range(3, current_row):
        if ws.cell(row=row_num, column=1).value:
            ws.cell(row=row_num, column=1).style = date_style

    # Number format for balance
    number_style = NamedStyle(name='number_style', number_format='0.00')
    for row_num in range(2, current_row):
        if ws.cell(row=row_num, column=7).value is not None:
            ws.cell(row=row_num, column=7).style = number_style

    # Auto-adjust column widths
    for col_num in range(1, 8):
        column_letter = get_column_letter(col_num)
        max_length = 0
        for row_num in range(1, current_row):
            cell_value = str(ws.cell(row=row_num, column=col_num).value or "")
            max_length = max(max_length, len(cell_value))
        ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

    # Freeze header
    ws.freeze_panes = 'A2'

    # Add filters
    ws.auto_filter.ref = f"A1:G{current_row-1}"

    # Save
    wb.save(filename)
    return True, "Archivo Excel generado exitosamente", []

def create_chase_excel_report(transactions, output_path, initial_balance=0.0):
    """
    Main function to create complete Excel report from transactions.
    """
    success, message, errors = export_chase_to_excel(transactions, output_path, initial_balance)
    return success, message, errors