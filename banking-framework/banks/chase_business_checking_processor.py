"""
Procesador específico para cuentas corrientes comerciales de Chase Bank.
Implementa la lógica de parsing específica para PDFs de cuentas comerciales de Chase.
"""

import pdfplumber
import re
from core.base_bank_processor import BaseBankProcessor


class ChaseBusinessCheckingProcessor(BaseBankProcessor):
    """
    Procesador específico para estados de cuenta de cuentas corrientes comerciales de Chase Bank.
    """

    def __init__(self, config=None):
        # Configuración por defecto para cuentas comerciales de Chase
        if config is None:
            config = {
                'bank_name': 'Chase Bank - Business Checking',
                'detection_indicators': ['Chase Bank', 'chase.com', 'JPMorgan Chase', 'Performance Business Checking'],
                'sections': {
                    'deposits': 'DEPÓSITOS Y ADICIONES',
                    'atm_debit': 'RETIROS DE CAJEROS AUTOMÁTICOS Y COMPRAS CON TARJETA DE DÉBITO',
                    'electronic': 'RETIROS ELECTRÓNICOS',
                    'charges': 'CARGOS'
                },
                'parsing_rules': {
                    'date_format': 'MM/DD',
                    'amount_pattern': r'[\d,]+\.\d{2}',
                    'zelle_pattern': 'Zelle payment',
                    'wire_pattern': 'transferencia electrÓnica bancaria',
                    'ach_pattern': 'DÉbito de cÁmara de compensaciÓn automatizada'
                }
            }
        super().__init__(config)

    def get_section_markers(self):
        """Retorna los marcadores de sección para cuentas comerciales de Chase."""
        return self.config['sections']

    def extract_initial_balance(self, pdf_path):
        """
        Extrae el balance inicial de PDFs de cuentas comerciales de Chase.
        Busca en la sección "RESUMEN DE CUENTA DE CHEQUES".
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')

                    for line in lines:
                        line = line.strip()

                        # Buscar "Saldo inicial" seguido de un monto
                        if 'saldo inicial' in line.lower():
                            amounts = re.findall(r'\$?[\d,]+\.\d{2}', line)
                            if amounts:
                                amount_str = amounts[0].replace('$', '').replace(',', '')
                                try:
                                    return float(amount_str)
                                except ValueError:
                                    continue

        except Exception as e:
            print(f"Error extrayendo balance inicial de cuenta comercial Chase: {e}")

        return 0.0

    def extract_deposits(self, pdf_path):
        """
        Extrae depósitos de la sección DEPÓSITOS Y ADICIONES.
        En cuentas comerciales, los depósitos aparecen como montos positivos.
        """
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                in_deposits_section = False
                current_transaction_lines = []

                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')

                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        # Detectar inicio de sección de depósitos usando marcadores
                        if '*start*deposits and additions' in line.lower():
                            in_deposits_section = True
                            continue

                        # Detectar fin de sección
                        if '*end*deposits and additions' in line.lower():
                            in_deposits_section = False
                            break

                        # Procesar líneas de transacción dentro de la sección
                        if in_deposits_section:
                            # Verificar si esta línea contiene un monto (fin de transacción)
                            if re.search(r'[\d,]+\.\d{2}', line):
                                # Agregar la línea del monto a las líneas acumuladas
                                current_transaction_lines.append(line)

                                # Procesar la transacción completa
                                transaction_text = '\n'.join(current_transaction_lines)
                                transaction = self._parse_transaction_line(transaction_text, 'DEPOSIT')
                                if transaction:
                                    transactions.append(transaction)

                                # Reiniciar para la siguiente transacción
                                current_transaction_lines = []
                            elif re.match(r'^\d{2}/\d{2}', line):
                                # Nueva transacción que comienza con fecha
                                if current_transaction_lines:
                                    # Procesar transacción anterior si existe
                                    transaction_text = '\n'.join(current_transaction_lines)
                                    transaction = self._parse_transaction_line(transaction_text, 'DEPOSIT')
                                    if transaction:
                                        transactions.append(transaction)

                                current_transaction_lines = [line]
                            else:
                                # Línea de continuación de la transacción actual
                                if current_transaction_lines:
                                    current_transaction_lines.append(line)

                # Procesar cualquier transacción pendiente al final
                if current_transaction_lines:
                    transaction_text = '\n'.join(current_transaction_lines)
                    transaction = self._parse_transaction_line(transaction_text, 'DEPOSIT')
                    if transaction:
                        transactions.append(transaction)

        except Exception as e:
            print(f"Error extrayendo depósitos: {e}")

        return transactions

    def extract_atm_debit_transactions(self, pdf_path):
        """
        Extrae transacciones ATM y débito de la sección RETIROS DE CAJEROS AUTOMÁTICOS Y COMPRAS CON TARJETA DE DÉBITO.
        En cuentas comerciales, estos aparecen como montos negativos.
        """
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                in_atm_section = False
                current_transaction_lines = []

                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')

                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        # Detectar inicio de sección ATM/débito usando marcadores
                        if '*start*atm debit withdrawal' in line.lower():
                            in_atm_section = True
                            continue

                        # Detectar fin de sección
                        if '*end*atm debit withdrawal' in line.lower():
                            in_atm_section = False
                            break

                        # Procesar líneas de transacción dentro de la sección
                        if in_atm_section:
                            # Verificar si esta línea contiene un monto (fin de transacción)
                            if re.search(r'[\d,]+\.\d{2}', line):
                                # Agregar la línea del monto a las líneas acumuladas
                                current_transaction_lines.append(line)

                                # Procesar la transacción completa
                                transaction_text = '\n'.join(current_transaction_lines)
                                transaction = self._parse_transaction_line(transaction_text, 'ATM_DEBIT')
                                if transaction:
                                    transactions.append(transaction)

                                # Reiniciar para la siguiente transacción
                                current_transaction_lines = []
                            elif re.match(r'^\d{2}/\d{2}', line):
                                # Nueva transacción que comienza con fecha
                                if current_transaction_lines:
                                    # Procesar transacción anterior si existe
                                    transaction_text = '\n'.join(current_transaction_lines)
                                    transaction = self._parse_transaction_line(transaction_text, 'ATM_DEBIT')
                                    if transaction:
                                        transactions.append(transaction)

                                current_transaction_lines = [line]
                            else:
                                # Línea de continuación de la transacción actual
                                if current_transaction_lines:
                                    current_transaction_lines.append(line)

                # Procesar cualquier transacción pendiente al final
                if current_transaction_lines:
                    transaction_text = '\n'.join(current_transaction_lines)
                    transaction = self._parse_transaction_line(transaction_text, 'ATM_DEBIT')
                    if transaction:
                        transactions.append(transaction)

        except Exception as e:
            print(f"Error extrayendo transacciones ATM/débito: {e}")

        return transactions

    def extract_electronic_withdrawals(self, pdf_path):
        """
        Extrae retiros electrónicos de la sección RETIROS ELECTRÓNICOS.
        Incluye transferencias bancarias, Zelle, ACH, etc.
        """
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                in_electronic_section = False
                current_transaction_lines = []

                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')

                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        # Detectar inicio de sección electrónica usando marcadores
                        if '*start*electronic withdrawal' in line.lower():
                            in_electronic_section = True
                            continue

                        # Detectar fin de sección
                        if '*end*electronic withdrawal' in line.lower():
                            in_electronic_section = False
                            break

                        # Procesar líneas de transacción dentro de la sección
                        if in_electronic_section:
                            # Verificar si esta línea contiene un monto (fin de transacción)
                            if re.search(r'[\d,]+\.\d{2}', line):
                                # Agregar la línea del monto a las líneas acumuladas
                                current_transaction_lines.append(line)

                                # Procesar la transacción completa
                                transaction_text = '\n'.join(current_transaction_lines)
                                transaction = self._parse_transaction_line(transaction_text, 'ELECTRONIC')
                                if transaction:
                                    transactions.append(transaction)

                                # Reiniciar para la siguiente transacción
                                current_transaction_lines = []
                            elif re.match(r'^\d{2}/\d{2}', line):
                                # Nueva transacción que comienza con fecha
                                if current_transaction_lines:
                                    # Procesar transacción anterior si existe
                                    transaction_text = '\n'.join(current_transaction_lines)
                                    transaction = self._parse_transaction_line(transaction_text, 'ELECTRONIC')
                                    if transaction:
                                        transactions.append(transaction)

                                current_transaction_lines = [line]
                            else:
                                # Línea de continuación de la transacción actual
                                if current_transaction_lines:
                                    current_transaction_lines.append(line)

                # Procesar cualquier transacción pendiente al final
                if current_transaction_lines:
                    transaction_text = '\n'.join(current_transaction_lines)
                    transaction = self._parse_transaction_line(transaction_text, 'ELECTRONIC')
                    if transaction:
                        transactions.append(transaction)

        except Exception as e:
            print(f"Error extrayendo retiros electrónicos: {e}")

        return transactions

    def extract_service_charges(self, pdf_path):
        """
        Extrae cargos de servicio de la sección CARGOS.
        """
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                in_charges_section = False
                current_transaction_lines = []

                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')

                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        # Detectar inicio de sección de cargos usando marcadores
                        if '*start*fees section' in line.lower():
                            in_charges_section = True
                            continue

                        # Detectar fin de sección
                        if '*end*fees section' in line.lower():
                            in_charges_section = False
                            break

                        # Procesar líneas de cargo dentro de la sección
                        if in_charges_section:
                            # Verificar si esta línea contiene un monto (fin de transacción)
                            if re.search(r'[\d,]+\.\d{2}', line):
                                # Agregar la línea del monto a las líneas acumuladas
                                current_transaction_lines.append(line)

                                # Procesar la transacción completa
                                transaction_text = '\n'.join(current_transaction_lines)
                                transaction = self._parse_transaction_line(transaction_text, 'CHARGE')
                                if transaction:
                                    transactions.append(transaction)

                                # Reiniciar para la siguiente transacción
                                current_transaction_lines = []
                            elif re.match(r'^\d{2}/\d{2}', line):
                                # Nueva transacción que comienza con fecha
                                if current_transaction_lines:
                                    # Procesar transacción anterior si existe
                                    transaction_text = '\n'.join(current_transaction_lines)
                                    transaction = self._parse_transaction_line(transaction_text, 'CHARGE')
                                    if transaction:
                                        transactions.append(transaction)

                                current_transaction_lines = [line]
                            else:
                                # Línea de continuación de la transacción actual
                                if current_transaction_lines:
                                    current_transaction_lines.append(line)

                # Procesar cualquier transacción pendiente al final
                if current_transaction_lines:
                    transaction_text = '\n'.join(current_transaction_lines)
                    transaction = self._parse_transaction_line(transaction_text, 'CHARGE')
                    if transaction:
                        transactions.append(transaction)

        except Exception as e:
            print(f"Error extrayendo cargos de servicio: {e}")

        return transactions

    def _parse_transaction_line(self, text, transaction_type):
        """
        Parsea una transacción multi-línea del formato de cuenta comercial de Chase.
        """
        lines = text.strip().split('\n')
        if not lines:
            return None

        # La primera línea debe contener la fecha
        first_line = lines[0].strip()
        date_match = re.match(r'^(\d{2}/\d{2})\s+(.+)', first_line)
        if not date_match:
            return None

        date = date_match.group(1)
        first_line_desc = date_match.group(2).strip()

        # Combinar todas las líneas para descripción completa
        all_lines = [first_line_desc] + [line.strip() for line in lines[1:] if line.strip()]

        # Buscar el monto en todas las líneas (usualmente al final)
        amount_str = None
        description_lines = []

        for line in all_lines:
            # Buscar montos en esta línea
            amount_matches = re.findall(r'[\d,]+\.\d{2}', line)
            if amount_matches:
                # Usar el último monto encontrado en esta línea
                amount_str = amount_matches[-1]
                # Agregar solo la parte antes del monto a la descripción
                desc_part = re.sub(r'[\d,]+\.\d{2}.*$', '', line).strip()
                if desc_part:
                    description_lines.append(desc_part)
                break
            else:
                description_lines.append(line)

        if not amount_str:
            return None

        # Unir descripción
        description = ' '.join(description_lines)
        description = re.sub(r'\s+', ' ', description).strip()
        description = re.sub(r'^-+', '', description).strip()

        # Determinar el signo del monto basado en el tipo de transacción
        if transaction_type == 'DEPOSIT':
            amount = amount_str  # Depósitos son positivos
        else:
            amount = f"-{amount_str}"  # Retiros y cargos son negativos

        # Identificar tipo especial
        check_field = ''
        if 'zelle' in description.lower():
            check_field = 'Zelle'
        elif 'transferencia electrÓnica bancaria' in description.lower():
            check_field = 'Wire Transfer'
        elif 'débito de cámara de compensación automatizada' in description.lower():
            check_field = 'ACH'

        return {
            'Type': transaction_type,
            'Date': date,
            'Description': description,
            'Amount': amount,
            'Check': check_field
        }

    def extract_transactions(self, pdf_path, pages=None):
        """
        Extrae todas las transacciones de un PDF de cuenta comercial de Chase.
        """
        all_transactions = []

        # Extraer de cada sección
        deposits = self.extract_deposits(pdf_path)
        atm_debit = self.extract_atm_debit_transactions(pdf_path)
        electronic = self.extract_electronic_withdrawals(pdf_path)
        charges = self.extract_service_charges(pdf_path)

        # Combinar todas las transacciones
        all_transactions.extend(deposits)
        all_transactions.extend(atm_debit)
        all_transactions.extend(electronic)
        all_transactions.extend(charges)

        # Consolidar transacciones (eliminar duplicados)
        consolidated_transactions = self.consolidate_transactions(all_transactions)

        return consolidated_transactions

    def consolidate_transactions(self, transactions):
        """
        Consolida transacciones para cuentas comerciales de Chase.
        Elimina duplicados y asegura cálculo correcto de balances.
        """
        if not transactions:
            return []

        # Ordenar por fecha y descripción para identificar duplicados
        sorted_transactions = sorted(transactions, key=lambda x: (x['Date'], x['Description']))

        consolidated = []
        seen = set()

        for transaction in sorted_transactions:
            # Crear una clave única para identificar duplicados
            # Usar fecha, descripción y monto (sin signo para evitar duplicados por signo)
            amount_abs = transaction['Amount'].replace('-', '').replace('+', '')
            key = (transaction['Date'], transaction['Description'].strip(), amount_abs)

            if key not in seen:
                consolidated.append(transaction)
                seen.add(key)

        # Ordenar final por fecha
        consolidated.sort(key=lambda x: x['Date'])

        return consolidated