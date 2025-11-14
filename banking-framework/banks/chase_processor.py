"""
Procesador específico para Chase Bank.
Implementa la lógica de parsing específica para PDFs de Chase Bank.
"""

import pdfplumber
import re
from core.base_bank_processor import BaseBankProcessor


class ChaseProcessor(BaseBankProcessor):
    """
    Procesador específico para estados de cuenta de Chase Bank.
    """

    def __init__(self, config=None):
        # Configuración por defecto para Chase
        if config is None:
            config = {
                'bank_name': 'Chase Bank',
                'detection_indicators': ['Chase Bank', 'chase.com', 'JPMorgan Chase', 'DUPLICATE STATEMENT'],
                'sections': {
                    'deposits': 'DEPOSITS AND ADDITIONS',
                    'atm_withdrawals': 'ATM & DEBIT CARD WITHDRAWALS',
                    'electronic_withdrawals': 'ELECTRONIC WITHDRAWALS',
                    'checks': 'Checks'
                },
                'parsing_rules': {
                    'date_format': 'MM/DD',
                    'amount_pattern': r'[\d,]+\.\d{2}',
                    'zelle_pattern': 'Zelle Payment',
                    'balance_section': 'CONSOLIDATED BALANCE SUMMARY',
                    'balance_marker': 'Ending Balance'
                }
            }
        super().__init__(config)

    def get_section_markers(self):
        """Retorna los marcadores de sección para Chase."""
        return self.config['sections']

    def extract_initial_balance(self, pdf_path):
        """
        Extrae el balance inicial de PDFs de Chase.
        Busca específicamente en la sección "CONSOLIDATED BALANCE SUMMARY".
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')
                    in_balance_section = False

                    for line in lines:
                        line = line.strip()

                        # Detectar sección "CONSOLIDATED BALANCE SUMMARY"
                        if 'consolidated balance summary' in line.lower():
                            in_balance_section = True
                            continue

                        # Solo buscar dentro de la sección de balance
                        if in_balance_section:
                            # Buscar línea con "Ending Balance"
                            if 'ending balance' in line.lower():
                                # Encontrar todos los montos monetarios en esta línea
                                amounts = re.findall(r'\$?[\d,]+\.\d{2}', line)
                                if amounts:
                                    # El último monto en esta línea debería ser el balance final
                                    amount_str = amounts[-1].replace('$', '').replace(',', '')
                                    try:
                                        return float(amount_str)
                                    except ValueError:
                                        continue

        except Exception as e:
            print(f"Error extrayendo balance inicial Chase: {e}")

        return 0.0

    def extract_transactions(self, pdf_path, pages):
        """
        Extrae transacciones de PDFs de Chase usando lógica simplificada y directa.
        Basado en el análisis de los PDFs proporcionados.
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

                    # Procesar cada línea buscando patrones de transacción
                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        # Buscar líneas que empiecen con fecha MM/DD
                        if len(line) >= 5 and line[2] == '/' and line[5] != '/':
                            date = line[:5]  # MM/DD

                            # El resto es descripción + monto
                            remaining = line[5:].strip()

                            # Extraer todos los montos de la línea
                            amount_matches = re.findall(r'[\d,]+\.\d{2}', remaining)
                            if amount_matches:
                                # Usar el último monto encontrado
                                amount_str = amount_matches[-1]

                                # Remover montos de la descripción
                                description = remaining
                                for match in amount_matches:
                                    description = description.replace(match, '').strip()

                                # Limpiar descripción
                                description = re.sub(r'\s+', ' ', description).strip()
                                description = re.sub(r'^-+', '', description).strip()

                                # Determinar si es depósito o retiro basado en el contexto de la página
                                # Si estamos en secciones de depósitos, es positivo
                                # Si estamos en secciones de retiros, es negativo
                                is_deposit = self._is_deposit_section(text, line)
                                if is_deposit:
                                    amount = amount_str
                                else:
                                    amount = f"-{amount_str}"

                                # Identificar tipo especial (Zelle, etc.)
                                check_field = ''
                                if 'zelle' in description.lower():
                                    check_field = 'Zelle'

                                transaction = {
                                    'Type': 'NORMAL',
                                    'Date': date,
                                    'Description': description,
                                    'Amount': amount,
                                    'Check': check_field
                                }
                                transactions.append(transaction)

        except Exception as e:
            print(f"Error extrayendo transacciones Chase de {pdf_path}: {e}")
            import traceback
            traceback.print_exc()

        return transactions

    def _is_deposit_section(self, page_text, transaction_line):
        """
        Determina si una línea de transacción está en una sección de depósitos.
        """
        # Convertir a minúsculas para comparación
        page_lower = page_text.lower()
        line_lower = transaction_line.lower()

        # Si la página contiene "deposits and additions" antes de esta línea, es depósito
        deposits_pos = page_lower.find('deposits and additions')
        if deposits_pos != -1:
            line_pos = page_lower.find(line_lower)
            if line_pos > deposits_pos:
                # Verificar que no haya una sección de retiros intermedia
                withdrawals_pos = page_lower.find('atm & debit card withdrawals', deposits_pos)
                electronic_pos = page_lower.find('electronic withdrawals', deposits_pos)

                # Si hay secciones de retiros después de deposits pero antes de la línea, entonces no es depósito
                if (withdrawals_pos != -1 and withdrawals_pos < line_pos) or \
                   (electronic_pos != -1 and electronic_pos < line_pos):
                    return False
                return True

        return False