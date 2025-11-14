#!/usr/bin/env python3
"""
Módulo simple para extraer datos de PDFs de Chase y exportar a Excel.
Funcionalidad básica: extraer transacciones y exportar sin estilos complejos.
"""

import pandas as pd
import pdfplumber
import re
from datetime import datetime


def extract_statement_year(pdf_path):
    """
    Extrae el año del statement del PDF de Chase.

    Args:
        pdf_path (str): Ruta al archivo PDF

    Returns:
        int: Año del statement
    """
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                # Buscar patrón de fecha en el header
                date_match = re.search(r'(\w+)\s+(\d{1,2}),\s+(\d{4})', text)
                if date_match:
                    year = int(date_match.group(3))
                    return year

                # Buscar otro patrón común
                year_match = re.search(r'through\s+(\w+)\s+(\d{1,2}),\s+(\d{4})', text, re.IGNORECASE)
                if year_match:
                    year = int(year_match.group(3))
                    return year

    return datetime.now().year  # Default al año actual


def extract_deposits(pdf_path):
    """
    Extrae depósitos de la sección "DEPOSITS AND ADDITIONS".

    Args:
        pdf_path (str): Ruta al archivo PDF

    Returns:
        list: Lista de diccionarios con transacciones de depósito
    """
    transactions = []

    with pdfplumber.open(pdf_path) as pdf:
        in_deposits_section = False

        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                # Detectar inicio de sección
                if 'DEPOSITS AND ADDITIONS' in line.upper():
                    in_deposits_section = True
                    continue

                # Detectar fin de sección
                if in_deposits_section and ('TOTAL DEPOSITS' in line.upper() or
                                          'ATM &' in line.upper() or
                                          'ELECTRONIC' in line.upper()):
                    break

                # Procesar líneas de transacción
                if in_deposits_section and line:
                    # Patrón: DATE DESCRIPTION AMOUNT
                    match = re.match(r'(\d{2}/\d{2})\s+(.+?)\s+\$?([\d,]+\.\d{2})$', line)
                    if match:
                        date_str, description, amount_str = match.groups()
                        try:
                            amount = float(amount_str.replace(',', ''))
                            transactions.append({
                                'Date': date_str,
                                'Description': description.strip(),
                                'Amount': amount,
                                'Type': 'Deposit'
                            })
                        except ValueError:
                            continue

    return transactions


def extract_atm_debit_withdrawals(pdf_path):
    """
    Extrae débitos de la sección "ATM & DEBIT CARD WITHDRAWALS".

    Args:
        pdf_path (str): Ruta al archivo PDF

    Returns:
        list: Lista de diccionarios con transacciones de débito ATM/tarjeta
    """
    transactions = []

    with pdfplumber.open(pdf_path) as pdf:
        in_atm_section = False

        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                # Detectar inicio de sección
                if 'ATM & DEBIT CARD WITHDRAWALS' in line.upper():
                    in_atm_section = True
                    continue

                # Detectar fin de sección
                if in_atm_section and ('TOTAL ATM' in line.upper() or
                                     'ELECTRONIC' in line.upper()):
                    break

                # Procesar líneas de transacción
                if in_atm_section and line:
                    # Patrón: DATE DESCRIPTION AMOUNT
                    match = re.match(r'(\d{2}/\d{2})\s+(.+?)\s+\$?([\d,]+\.\d{2})$', line)
                    if match:
                        date_str, description, amount_str = match.groups()
                        try:
                            amount = float(amount_str.replace(',', ''))
                            transactions.append({
                                'Date': date_str,
                                'Description': description.strip(),
                                'Amount': amount,
                                'Type': 'Debit'
                            })
                        except ValueError:
                            continue

    return transactions


def extract_electronic_withdrawals(pdf_path):
    """
    Extrae débitos de la sección "ELECTRONIC WITHDRAWALS".

    Args:
        pdf_path (str): Ruta al archivo PDF

    Returns:
        list: Lista de diccionarios con transacciones de débito electrónico
    """
    transactions = []

    with pdfplumber.open(pdf_path) as pdf:
        in_electronic_section = False

        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue

            lines = text.split('\n')

            for line in lines:
                line = line.strip()

                # Detectar inicio de sección
                if 'ELECTRONIC WITHDRAWALS' in line.upper() and 'TOTAL' not in line.upper():
                    in_electronic_section = True
                    continue

                # Detectar fin de sección
                if in_electronic_section and 'TOTAL ELECTRONIC' in line.upper():
                    break

                # Procesar líneas de transacción
                if in_electronic_section and line:
                    # Patrón más flexible para transacciones electrónicas
                    # DATE DESCRIPTION AMOUNT al final
                    parts = line.split()
                    if len(parts) >= 3:
                        # Última parte debería ser el monto
                        last_part = parts[-1]
                        if re.match(r'\$?[\d,]+\.\d{2}', last_part):
                            try:
                                amount = float(last_part.replace('$', '').replace(',', ''))
                                # Las primeras partes son fecha y descripción
                                date_str = parts[0]
                                description = ' '.join(parts[1:-1])

                                if re.match(r'\d{2}/\d{2}', date_str):
                                    transactions.append({
                                        'Date': date_str,
                                        'Description': description.strip(),
                                        'Amount': amount,
                                        'Type': 'Debit'
                                    })
                            except (ValueError, IndexError):
                                continue

    return transactions


def extract_chase_transactions(pdf_path):
    """
    Extrae todas las transacciones de un PDF de Chase.

    Args:
        pdf_path (str): Ruta al archivo PDF

    Returns:
        tuple: (lista_de_transacciones, año_del_statement)
    """
    year = extract_statement_year(pdf_path)

    all_transactions = []

    # Extraer depósitos
    deposits = extract_deposits(pdf_path)
    all_transactions.extend(deposits)

    # Extraer débitos ATM/tarjeta
    atm_debits = extract_atm_debit_withdrawals(pdf_path)
    all_transactions.extend(atm_debits)

    # Extraer débitos electrónicos
    electronic_debits = extract_electronic_withdrawals(pdf_path)
    all_transactions.extend(electronic_debits)

    return all_transactions, year


def export_transactions_to_excel(transactions, year, output_path):
    """
    Exporta transacciones a Excel con formato básico.

    Args:
        transactions (list): Lista de diccionarios con transacciones
        year (int): Año del statement
        output_path (str): Ruta donde guardar el archivo Excel

    Returns:
        bool: True si se exportó correctamente
    """
    if not transactions:
        return False

    # Crear DataFrame
    df = pd.DataFrame(transactions)

    # Convertir fechas al formato completo
    def convert_date(date_str):
        try:
            # Agregar el año a la fecha
            date_obj = datetime.strptime(f"{date_str}/{year}", "%m/%d/%Y")
            return date_obj.strftime("%m/%d/%Y")
        except:
            return date_str

    df['Date'] = df['Date'].apply(convert_date)

    # Reordenar columnas
    df = df[['Date', 'Description', 'Amount', 'Type']]

    # Separar en depósitos y débitos
    deposits_df = df[df['Type'] == 'Deposit'].copy()
    debits_df = df[df['Type'] == 'Debit'].copy()

    # Crear columnas para Excel
    result_df = pd.DataFrame({
        'Date': pd.concat([deposits_df['Date'], debits_df['Date']], ignore_index=True),
        'Description': pd.concat([deposits_df['Description'], debits_df['Description']], ignore_index=True),
        'Deposits': pd.concat([deposits_df['Amount'], pd.Series([None] * len(debits_df))], ignore_index=True),
        'Debits': pd.concat([pd.Series([None] * len(deposits_df)), debits_df['Amount']], ignore_index=True)
    })

    # Guardar a Excel
    result_df.to_excel(output_path, index=False)
    return True


def process_chase_pdf_to_excel(pdf_path, excel_path):
    """
    Función principal: procesa PDF de Chase y exporta a Excel.

    Args:
        pdf_path (str): Ruta al archivo PDF de entrada
        excel_path (str): Ruta al archivo Excel de salida

    Returns:
        tuple: (éxito, mensaje, número_de_transacciones)
    """
    try:
        # Extraer transacciones
        transactions, year = extract_chase_transactions(pdf_path)

        if not transactions:
            return False, "No se encontraron transacciones en el PDF", 0

        # Exportar a Excel
        success = export_transactions_to_excel(transactions, year, excel_path)

        if success:
            return True, f"Procesamiento exitoso: {len(transactions)} transacciones exportadas", len(transactions)
        else:
            return False, "Error al exportar a Excel", 0

    except Exception as e:
        return False, f"Error durante el procesamiento: {str(e)}", 0


# Ejemplo de uso
if __name__ == "__main__":
    # Procesar el PDF proporcionado
    pdf_file = "1-8 Chase YDL.pdf"
    excel_file = "chase_transactions.xlsx"

    success, message, count = process_chase_pdf_to_excel(pdf_file, excel_file)

    if success:
        print(f"SUCCESS: {message}")
        print(f"Excel file saved as: {excel_file}")
    else:
        print(f"ERROR: {message}")