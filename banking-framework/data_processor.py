import pandas as pd
import re
import logging

def clean_amount(value):
    """
    Limpiar y convertir valores de monto a float.
    """
    if pd.isna(value) or value == '' or str(value).lower() in ['nan', 'none']:
        return 0
    try:
        # Remover comas y signos de dólar
        cleaned = str(value).replace(',', '').replace('$', '').strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return 0

def validate_and_parse_date(date_str):
    """
    Validar y convertir fecha en formato MM/DD/YY o MM/DD/YYYY.
    Maneja fechas inválidas asignando una fecha por defecto.
    Para Citibank, maneja formato MM/DD sin año.
    """
    if pd.isna(date_str) or date_str == '' or str(date_str).lower() in ['nan', 'none']:
        logging.warning("Fecha vacía o inválida encontrada, asignando fecha por defecto")
        return pd.Timestamp('1900-01-01').strftime('%m/%d/%y')

    try:
        date_str = str(date_str).strip()

        # Manejar formato MM/DD (sin año) - típico de Citibank
        if re.match(r'^\d{1,2}/\d{1,2}$', date_str):
            # Para fechas sin año, asumir año actual o usar un año por defecto
            # En producción, se podría inferir del contexto del statement
            month, day = date_str.split('/')
            # Usar año 2025 como default para este proyecto
            date_str = f"{month}/{day}/25"

        # Validar formato MM/DD/YY o MM/DD/YYYY
        if not re.match(r'^\d{1,2}/\d{1,2}/\d{2,4}$', date_str):
            logging.warning(f"Formato de fecha inválido: {date_str}, asignando fecha por defecto")
            return pd.Timestamp('1900-01-01').strftime('%m/%d/%y')

        # Intentar convertir primero con formato YYYY (4 dígitos)
        parsed_date = pd.to_datetime(date_str, format='%m/%d/%Y', errors='coerce')
        if pd.isna(parsed_date):
            # Si falla, intentar con formato YY (2 dígitos)
            parsed_date = pd.to_datetime(date_str, format='%m/%d/%y', errors='coerce')
            if pd.isna(parsed_date):
                logging.warning(f"Fecha inválida después de conversión: {date_str}, asignando fecha por defecto")
                return pd.Timestamp('1900-01-01').strftime('%m/%d/%y')

        # Asegurar formato consistente MM/DD/YY
        return parsed_date.strftime('%m/%d/%y')
    except Exception as e:
        logging.error(f"Error procesando fecha {date_str}: {e}, asignando fecha por defecto")
        return pd.Timestamp('1900-01-01').strftime('%m/%d/%y')

def process_extracted_data(extracted_data):
    """
    Procesar datos de transacciones extraídas en crudo en un DataFrame limpio.
    Nuevo formato con columnas: Date, Check, Description, Account, Deposits, Debits, Balance

    Args:
        extracted_data (list): Lista de diccionarios con datos de transacciones

    Returns:
        pd.DataFrame: DataFrame limpio con nuevo formato de columnas
    """
    if not extracted_data:
        return pd.DataFrame(columns=['Date', 'Check', 'Description', 'Account', 'Deposits', 'Debits', 'Balance'])

    processed_data = []
    seen_transactions = set()  # Para evitar duplicados

    for transaction in extracted_data:
        # Skip unwanted data
        description = transaction.get('Description', '')
        if description.startswith('# Check #of') or description.startswith('Check #cycle:'):
            continue

        # Crear una clave única para identificar duplicados
        transaction_key = (
            transaction.get('Date', ''),
            description.strip(),
            transaction.get('Amount', '')
        )

        if transaction_key in seen_transactions:
            continue  # Saltar duplicado

        seen_transactions.add(transaction_key)

        row = {}

        # Date - usar función de validación mejorada
        row['Date'] = validate_and_parse_date(transaction.get('Date', ''))

        # Check column logic
        row['Check'] = ''

        # Description - limpiar mejor las descripciones multilínea
        cleaned_description = description.strip()
        # Remover espacios múltiples y líneas nuevas
        cleaned_description = re.sub(r'\s+', ' ', cleaned_description)
        # Remover caracteres de control y espacios al inicio/final
        cleaned_description = cleaned_description.strip()
        row['Description'] = cleaned_description

        # Account - leave blank as requested
        row['Account'] = ''

        # Amount processing
        amount = clean_amount(transaction.get('Amount', ''))

        # Deposits (E) - positive amounts
        row['Deposits'] = amount if amount > 0 else 0

        # Debits (F) - negative amounts (checks, fees, withdrawals)
        row['Debits'] = abs(amount) if amount < 0 else 0

        # Balance (will be calculated later)
        row['Balance'] = 0

        # Special logic for Check column
        if transaction.get('Type') == 'CHECK':
            # For checks from Checks area, put check number in Check column
            check_num = transaction.get('Check_Num', '')
            row['Check'] = check_num
        elif 'zelle' in description.lower():
            # If "zelle" appears in description, put "Zelle" in Check column
            row['Check'] = 'Zelle'
        elif transaction.get('Check'):
            # For business checking accounts, use the Check field from transaction
            row['Check'] = transaction.get('Check')

        processed_data.append(row)

    df = pd.DataFrame(processed_data)
    return df

def consolidate_data(data_frames):
    """
    Consolidar múltiples DataFrames en uno con nuevo formato de columnas.
    Calcula balance acumulado, agrega totales mensuales y marca filas para formato.

    Args:
        data_frames (list): Lista de DataFrames a consolidar

    Returns:
        tuple: (DataFrame consolidado, balance inicial)
    """
    if not data_frames:
        return pd.DataFrame(columns=['Date', 'Check', 'Description', 'Account', 'Deposits', 'Debits', 'Balance']), 0.0

    combined = pd.concat(data_frames, ignore_index=True)

    # Get initial balance from first DataFrame
    initial_balance = combined['Initial_Balance'].iloc[0] if 'Initial_Balance' in combined.columns else 0.0

    # Remove temporary column
    combined = combined.drop('Initial_Balance', axis=1, errors='ignore')

    # Ensure Date column is in datetime format for sorting
    # Las fechas ya están validadas y en formato consistente, pero necesitamos convertir para ordenar
    combined['Date'] = pd.to_datetime(combined['Date'], format='%m/%d/%y', errors='coerce')
    combined = combined.sort_values('Date').reset_index(drop=True)

    # Convert Date back to string format
    combined['Date'] = combined['Date'].dt.strftime('%m/%d/%y')

    # Mark rows for formatting
    combined['Highlight_Yellow'] = False
    combined['Is_Monthly_Total'] = False

    # Group by month and add totals
    if not combined.empty:
        combined['Month'] = pd.to_datetime(combined['Date'], format='%m/%d/%y', errors='coerce').dt.to_period('M')

        # Create new DataFrame with monthly totals
        final_rows = []

        for month in combined['Month'].unique():
            if pd.notna(month):
                month_mask = combined['Month'] == month
                month_data = combined[month_mask].copy()

                # Add month data
                for idx, row in month_data.iterrows():
                    final_rows.append(row)

                # Mark last record of month for yellow highlighting
                if not month_data.empty:
                    month_data.iloc[-1, month_data.columns.get_loc('Highlight_Yellow')] = True

                # Add monthly total row
                total_row = pd.Series({
                    'Date': '',
                    'Check': '',
                    'Description': f'Total {month.strftime("%B %Y")}',
                    'Account': '',
                    'Deposits': None,  # Will be calculated with formula
                    'Debits': None,    # Will be calculated with formula
                    'Balance': None,   # Will be calculated with formula
                    'Highlight_Yellow': False,
                    'Is_Monthly_Total': True,
                    'Month': month
                })
                final_rows.append(total_row)

        # Handle data without valid dates (add at end)
        no_date_mask = combined['Month'].isna()
        if no_date_mask.any():
            no_date_data = combined[no_date_mask].copy()
            for idx, row in no_date_data.iterrows():
                final_rows.append(row)

            # Mark last record if no monthly totals were added
            if not final_rows or not any(row.get('Is_Monthly_Total', False) for row in final_rows):
                if final_rows:
                    final_rows[-1]['Highlight_Yellow'] = True

        combined = pd.DataFrame(final_rows)

    # Drop temporary column
    combined = combined.drop('Month', axis=1, errors='ignore')

    return combined, initial_balance