#!/usr/bin/env python3
"""
Procesador simple de PDFs de Citibank a Excel
Versión funcional básica que extrae datos visibles
"""

import pdfplumber
import pandas as pd
import re
import os
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font
from openpyxl.utils import get_column_letter

def extract_data_from_pdf(pdf_path):
    """Extrae datos del PDF de Citibank usando secciones específicas exactas"""
    transactions = []

    # Definir todas las secciones específicas con sus marcadores de inicio y fin
    sections_config = {
        # DEPÓSITOS/CRÉDITOS (+)
        'deposits_and_additions': {
            'start_markers': ['deposits and additions'],
            'end_markers': ['total deposits and additions'],
            'type': 'credit'
        },
        'deposits_and_additions_continued': {
            'start_markers': ['deposits and additions continued'],
            'end_markers': ['total deposits and additions'],
            'type': 'credit'
        },
        'depositos_y_adiciones': {
            'start_markers': ['depósitos y adiciones'],
            'end_markers': ['página'],
            'type': 'credit'
        },
        'depositos_y_adiciones_resumen': {
            'start_markers': ['depósitos y adiciones', 'resumen de tarjeta de cajero automático y débito (continuación)'],
            'end_markers': ['total de depósitos y adiciones'],
            'type': 'credit'
        },

        # DÉBITOS (-)
        'atm_debit_card_withdrawals': {
            'start_markers': ['retiros de cajeros automáticos y compras con tarjeta de débito'],
            'end_markers': ['total de retiros de cajeros automáticos y compras con tarjeta de débito'],
            'type': 'debit'
        },
        'electronic_withdrawals': {
            'start_markers': ['retiros electrónicos'],
            'end_markers': ['página'],
            'type': 'debit'
        },
        'electronic_withdrawals_continued': {
            'start_markers': ['retiros electrónicos (continuación)'],
            'end_markers': ['total de retiros electrónicos', 'página'],
            'type': 'debit'
        },
        'otros_retiros': {
            'start_markers': ['otros retiros'],
            'end_markers': ['total otros retiros'],
            'type': 'debit'
        },
        'cargos': {
            'start_markers': ['cargos'],
            'end_markers': ['total comisiones'],
            'type': 'debit'
        },
        'fees': {
            'start_markers': ['fees'],
            'end_markers': ['total fees'],
            'type': 'debit'
        },
        'electronic_withdrawals_cont': {
            'start_markers': ['electronic withdrawals continued'],
            'end_markers': ['total electronic withdrawals', 'page'],
            'type': 'debit'
        },
        'electronic_withdrawals_page': {
            'start_markers': ['electronic withdrawals'],
            'end_markers': ['page'],
            'type': 'debit'
        },
        'atm_debit_withdrawals': {
            'start_markers': ['atm & debit card withdrawals'],
            'end_markers': ['total atm & debit card withdrawals'],
            'type': 'debit'
        },
        'cheques_pagados': {
            'start_markers': ['cheques pagados'],
            'end_markers': ['total de cheques pagados'],
            'type': 'debit'
        }
    }

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue

                lines = text.split('\n')
                active_sections = set()  # Secciones actualmente activas

                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    line_lower = line.lower()

                    # Verificar marcadores de inicio de sección
                    for section_name, config in sections_config.items():
                        for start_marker in config['start_markers']:
                            if start_marker in line_lower:
                                active_sections.add(section_name)
                                break

                    # Verificar marcadores de fin de sección
                    sections_to_remove = set()
                    for active_section in active_sections:
                        config = sections_config[active_section]
                        for end_marker in config['end_markers']:
                            if end_marker in line_lower:
                                sections_to_remove.add(active_section)
                                break

                    # Remover secciones finalizadas
                    active_sections -= sections_to_remove

                    # Procesar transacciones si hay secciones activas
                    if active_sections:
                        # Buscar líneas que empiecen con fecha MM/DD
                        if len(line) >= 5 and line[2] == '/' and line[5] != '/':
                            date = line[:5]  # MM/DD

                            # El resto es descripción + monto
                            remaining = line[5:].strip()

                            # Extraer montos
                            amount_matches = re.findall(r'[\d,]+\.\d{2}', remaining)
                            if amount_matches:
                                amount_str = amount_matches[-1]

                                # Limpiar descripción
                                description = remaining
                                for match in amount_matches:
                                    description = description.replace(match, '').strip()

                                description = re.sub(r'\s+', ' ', description).strip()
                                description = re.sub(r'^-+', '', description).strip()

                                # Determinar el tipo basado en las secciones activas
                                # Si alguna sección activa es de crédito, es positivo
                                is_credit = any(sections_config[section]['type'] == 'credit' for section in active_sections)

                                if is_credit:
                                    amount = float(amount_str.replace(',', ''))
                                else:
                                    amount = -float(amount_str.replace(',', ''))

                                transactions.append({
                                    'Date': date,
                                    'Description': description,
                                    'Amount': amount,
                                    'Sections': list(active_sections)
                                })

    except Exception as e:
        print(f"Error procesando PDF: {e}")

    return transactions

def create_excel_from_transactions(transactions, output_file):
    """Crea archivo Excel con las transacciones"""
    # Crear DataFrame
    df = pd.DataFrame(transactions)

    # Crear libro Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Transacciones"

    # Encabezados
    headers = ['Fecha', 'Descripción', 'Monto']
    for col_num, header in enumerate(headers, 1):
        ws.cell(row=1, column=col_num, value=header)
        ws.cell(row=1, column=col_num).font = Font(bold=True)

    # Datos
    for row_num, transaction in enumerate(transactions, 2):
        ws.cell(row=row_num, column=1, value=transaction['Date'])
        ws.cell(row=row_num, column=2, value=transaction['Description'])
        ws.cell(row=row_num, column=3, value=transaction['Amount'])

    # Ajustar ancho de columnas
    for col_num in range(1, 4):
        column_letter = get_column_letter(col_num)
        max_length = 0
        for row_num in range(1, len(transactions) + 2):
            cell_value = str(ws.cell(row=row_num, column=col_num).value or "")
            max_length = max(max_length, len(cell_value))
        ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

    # Guardar
    wb.save(output_file)
    print(f"Excel creado: {output_file}")

def main():
    """Función principal"""
    # Buscar PDFs en el directorio actual
    pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]

    if not pdf_files:
        print("No se encontraron archivos PDF en el directorio actual")
        return

    print(f"Archivos PDF encontrados: {pdf_files}")

    # Procesar cada PDF
    for pdf_file in pdf_files:
        print(f"\nProcesando: {pdf_file}")

        # Extraer datos
        transactions = extract_data_from_pdf(pdf_file)
        print(f"Transacciones extraídas: {len(transactions)}")

        if transactions:
            # Mostrar primeras transacciones
            print("Primeras 5 transacciones:")
            for i, t in enumerate(transactions[:5]):
                print(f"  {i+1}. {t['Date']} - {t['Description']} - ${t['Amount']:.2f}")

            # Crear Excel
            excel_file = pdf_file.replace('.pdf', '_procesado.xlsx')
            create_excel_from_transactions(transactions, excel_file)
            print(f"Archivo procesado exitosamente: {excel_file}")
        else:
            print("No se encontraron transacciones en este archivo")

if __name__ == "__main__":
    main()