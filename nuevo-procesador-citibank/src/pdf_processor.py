import pdfplumber
import re
import logging
from config import BANK_CONFIG, LOGGING_CONFIG

class CitibankPDFProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(
            level=getattr(logging, LOGGING_CONFIG['level']),
            format=LOGGING_CONFIG['format'],
            filename=LOGGING_CONFIG['file']
        )

    def extract_statement_year(self, pdf_path):
        """Extrae el año del statement del PDF"""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    # Buscar patrones de fecha que incluyan año
                    year_patterns = [
                        r'\b20\d{2}\b',  # Años 2000-2099
                        r'\b\d{1,2}/\d{1,2}/(\d{4})\b',  # MM/DD/YYYY
                        r'Statement\s+Date:?\s*\d{1,2}/\d{1,2}/(\d{4})',
                        r'Period:?\s*\d{1,2}/\d{1,2}/\d{2,4}\s*to\s*\d{1,2}/\d{1,2}/(\d{4})'
                    ]

                    for pattern in year_patterns:
                        matches = re.findall(pattern, text, re.IGNORECASE)
                        if matches:
                            # Tomar el año más reciente encontrado
                            years = [int(match) if isinstance(match, str) and match.isdigit() else int(match) for match in matches if match]
                            if years:
                                return max(years)

                    # Buscar en encabezados específicos de Citibank
                    lines = text.split('\n')
                    for line in lines:
                        line = line.strip()
                        if 'citibank' in line.lower() and any(str(year) in line for year in range(2020, 2030)):
                            year_match = re.search(r'\b(20\d{2})\b', line)
                            if year_match:
                                return int(year_match.group(1))

        except Exception as e:
            self.logger.error(f"Error extrayendo año del statement {pdf_path}: {e}")
            return 2025  # Año por defecto

        self.logger.warning(f"No se pudo extraer año del statement {pdf_path}, usando 2025 por defecto")
        return 2025

    def extract_initial_balance(self, pdf_path):
        """Extrae balance inicial"""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')

                    # Buscar patrones de balance inicial
                    balance_patterns = [
                        r'Beginning\s+Balance:?\s*\$?[\d,]+\.\d{2}',
                        r'Previous\s+Balance:?\s*\$?[\d,]+\.\d{2}',
                        r'Balance\s+Forward:?\s*\$?[\d,]+\.\d{2}',
                        r'Opening\s+Balance:?\s*\$?[\d,]+\.\d{2}'
                    ]

                    for line in lines:
                        line = line.strip().lower()
                        for pattern in balance_patterns:
                            if re.search(pattern, line, re.IGNORECASE):
                                # Extraer el monto
                                amount_match = re.search(r'\$?([\d,]+\.\d{2})', line)
                                if amount_match:
                                    amount_str = amount_match.group(1).replace(',', '')
                                    try:
                                        return float(amount_str)
                                    except ValueError:
                                        continue

        except Exception as e:
            self.logger.error(f"Error extrayendo balance inicial de {pdf_path}: {e}")

        self.logger.warning(f"No se pudo extraer balance inicial de {pdf_path}, usando 0.0")
        return 0.0

    def extract_transactions(self, pdf_path, pages):
        """Extrae transacciones de las páginas especificadas"""
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num in pages:
                    if page_num > len(pdf.pages) or page_num < 1:
                        continue

                    page = pdf.pages[page_num - 1]  # 0-based
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')
                    current_section = None

                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue

                        # Detectar secciones
                        if 'checking activity' in line.lower():
                            current_section = 'checking'
                            continue
                        elif 'debits' in line.lower():
                            current_section = 'debits'
                            continue
                        elif 'credits' in line.lower():
                            current_section = 'credits'
                            continue

                        # Procesar líneas de transacción
                        if current_section and self._is_transaction_line(line):
                            transaction = self._parse_transaction_line(line, current_section)
                            if transaction:
                                transactions.append(transaction)

        except Exception as e:
            self.logger.error(f"Error extrayendo transacciones de {pdf_path}: {e}")

        return transactions

    def _is_transaction_line(self, line):
        """Determina si una línea contiene una transacción"""
        # Buscar patrón de fecha MM/DD al inicio
        if re.match(r'^\d{1,2}/\d{1,2}', line):
            return True
        return False

    def _parse_transaction_line(self, line, section):
        """Parsea una línea de transacción"""
        try:
            # Extraer fecha (MM/DD)
            date_match = re.match(r'^(\d{1,2}/\d{1,2})', line)
            if not date_match:
                return None

            date = date_match.group(1)
            remaining = line[len(date):].strip()

            # Extraer montos
            amount_matches = re.findall(r'[\d,]+\.\d{2}', remaining)
            if not amount_matches:
                return None

            # El último monto es generalmente el de la transacción
            amount_str = amount_matches[-1]

            # Limpiar descripción
            description = remaining
            for match in amount_matches:
                description = description.replace(match, '').strip()

            # Limpiar descripción adicional
            description = re.sub(r'[^\w\s\-\.]', '', description).strip()
            description = re.sub(r'\s+', ' ', description).strip()

            # Determinar si es débito o crédito basado en la sección
            if section == 'debits':
                amount = f"-{amount_str}"
            else:
                amount = amount_str

            # Identificar tipo especial
            check_field = ''
            if 'check' in description.lower():
                check_match = re.search(r'check\s*#?\s*(\d+)', description, re.IGNORECASE)
                if check_match:
                    check_field = check_match.group(1)

            return {
                'Type': 'CHECK' if check_field else 'NORMAL',
                'Date': date,
                'Description': description,
                'Amount': amount,
                'Check': check_field
            }

        except Exception as e:
            self.logger.error(f"Error parseando línea de transacción '{line}': {e}")
            return None