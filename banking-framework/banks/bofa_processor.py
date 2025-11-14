"""
Procesador específico para Bank of America (BOFA).
Implementa la lógica de parsing específica para PDFs de BOFA.
"""

import pdfplumber
import re
from core.base_bank_processor import BaseBankProcessor


class BOFAProcessor(BaseBankProcessor):
    """
    Procesador específico para estados de cuenta de Bank of America.
    """

    def __init__(self, config=None):
        # Configuración por defecto para BOFA
        if config is None:
            config = {
                'bank_name': 'Bank of America',
                'detection_indicators': ['Bank of America', 'bankofamerica.com'],
                'sections': {
                    'deposits': 'Deposits and other credits',
                    'withdrawals': 'Withdrawals and other debits',
                    'checks': 'Checks',
                    'fees': 'Service fees'
                },
                'parsing_rules': {
                    'check_format': 'tabular_two_column',
                    'date_format': 'MM/DD/YY',
                    'balance_section': 'Account summary',
                    'balance_marker': 'Beginning balance on'
                }
            }
        super().__init__(config)

    def get_section_markers(self):
        """Retorna los marcadores de sección para BOFA."""
        return self.config['sections']

    def extract_initial_balance(self, pdf_path):
        """
        Extrae el balance inicial de PDFs de BOFA.
        Busca específicamente en la sección "Account summary" la línea "Beginning balance on".
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Buscar en todas las páginas hasta encontrar "Account summary"
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')
                    in_account_summary = False

                    for line in lines:
                        line = line.strip()

                        # Detectar sección "Account summary"
                        if 'account summary' in line.lower():
                            in_account_summary = True
                            continue

                        # Solo buscar dentro de la sección Account summary
                        if in_account_summary:
                            # Buscar la línea "Beginning balance on"
                            if 'beginning balance on' in line.lower():
                                # Encontrar todos los montos monetarios en esta línea
                                amounts = re.findall(r'\$?[\d,]+\.\d{2}', line)
                                if amounts:
                                    # El último monto en esta línea debería ser el balance
                                    amount_str = amounts[-1].replace('$', '').replace(',', '')
                                    try:
                                        return float(amount_str)
                                    except ValueError:
                                        continue

        except Exception as e:
            print(f"Error extrayendo balance inicial BOFA: {e}")

        return 0.0

    def extract_transactions(self, pdf_path, pages):
        """
        Extrae transacciones de PDFs de BOFA.
        Maneja el formato tabular específico de BOFA para checks.
        """
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num in pages:
                    if page_num > len(pdf.pages):
                        continue

                    page = pdf.pages[page_num - 1]  # 0-based
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')
                    current_section = ""
                    in_section = False

                    i = 0
                    while i < len(lines):
                        line = lines[i].strip()
                        if not line:
                            i += 1
                            continue

                        # Detectar secciones
                        sections = self.get_section_markers()
                        if line == sections['deposits']:
                            current_section = "DEPOSITS"
                            in_section = True
                            i += 1
                            continue
                        elif line == sections['withdrawals']:
                            current_section = "WITHDRAWALS"
                            in_section = True
                            i += 1
                            continue
                        elif line.startswith(sections['checks']):
                            current_section = "CHECKS"
                            in_section = True
                            i += 1
                            continue
                        elif sections['fees'] in line:
                            current_section = "FEES"
                            in_section = True
                            i += 1
                            continue
                        elif any(end_marker in line.lower() for end_marker in
                                ['total deposits', 'total withdrawals', 'total checks', 'total service fees']):
                            in_section = False
                            i += 1
                            continue

                        # Procesar líneas dentro de secciones
                        if in_section and current_section:
                            # Procesar línea de transacción
                            if current_section == "CHECKS":
                                # Para checks: formato tabular con dos columnas
                                # Ejemplo: 02/14/25 2025 -4,875.00 02/21/25 2029 -113.66
                                # Saltar la línea de encabezado "Date Check # Amount Date Check # Amount"
                                if 'Date Check # Amount' in line:
                                    i += 1
                                    continue

                                # Saltar líneas de total
                                if 'total checks' in line.lower():
                                    in_section = False
                                    i += 1
                                    continue

                                # Procesar líneas de datos con checks (uno o dos por línea)
                                # Patrón: fecha check# amount [fecha check# amount]
                                parts = line.split()
                                if len(parts) >= 3:  # Al menos fecha, check, amount
                                    try:
                                        # Primer check (siempre presente)
                                        date1 = parts[0]
                                        check_num1 = parts[1].rstrip('*')  # Remover * si existe
                                        amount1 = parts[2]

                                        transaction1 = {
                                            'Type': 'CHECK',
                                            'Date': date1,
                                            'Check_Num': check_num1,
                                            'Amount': amount1,
                                            'Description': f"Check #{check_num1}",
                                            'Section': current_section
                                        }
                                        transactions.append(transaction1)

                                        # Segundo check (si hay suficientes partes)
                                        if len(parts) >= 6:
                                            date2 = parts[3]
                                            check_num2 = parts[4].rstrip('*')
                                            amount2 = parts[5]

                                            transaction2 = {
                                                'Type': 'CHECK',
                                                'Date': date2,
                                                'Check_Num': check_num2,
                                                'Amount': amount2,
                                                'Description': f"Check #{check_num2}",
                                                'Section': current_section
                                            }
                                            transactions.append(transaction2)

                                    except (IndexError, ValueError) as e:
                                        # Si hay error en el parsing, continuar
                                        pass

                            elif current_section in ["DEPOSITS", "WITHDRAWALS", "FEES"]:
                                # Para otras secciones: líneas que empiezan con fecha MM/DD/YY
                                if len(line) >= 9 and line[2] == '/' and line[5] == '/' and line[8] != '/':
                                    date = line[:8]  # MM/DD/YY

                                    # El resto es descripción + monto
                                    remaining = line[8:].strip()

                                    # Extraer el último monto de la línea
                                    amount_matches = re.findall(r'[\d,]+\.\d{2}', remaining)
                                    if amount_matches:
                                        amount = amount_matches[-1]
                                        # Determinar si es positivo o negativo basado en la sección
                                        if current_section == "WITHDRAWALS":
                                            amount = f"-{amount}"
                                        elif current_section == "FEES":
                                            amount = f"-{amount}"

                                        # Remover montos de la descripción
                                        description = remaining
                                        for match in amount_matches:
                                            description = description.replace(match, '').strip()

                                        # Limpiar descripción
                                        description = re.sub(r'\s+', ' ', description).strip()
                                        description = re.sub(r'^-+', '', description).strip()  # Remover guiones iniciales

                                        transaction = {
                                            'Type': 'NORMAL',
                                            'Date': date,
                                            'Description': description,
                                            'Amount': amount,
                                            'Section': current_section
                                        }
                                        transactions.append(transaction)

                        i += 1

        except Exception as e:
            print(f"Error extrayendo transacciones BOFA de {pdf_path}: {e}")
            import traceback
            traceback.print_exc()

        return transactions